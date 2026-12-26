"""Private matches. All room checks and writes share the immediate transaction."""

from datetime import timedelta
from math import ceil
from secrets import token_hex
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, or_, select

from . import sessions, tictactoe
from .dependencies import DB, Active, Principal
from .games import Move, Totals, prepare_start
from .history import record
from .models import Cup, LoginSession, PrivateResult, PrivateRoom, Seat, User
from .schemas import Input

router = APIRouter(prefix="/games/tic-tac-toe/private", tags=["Private matches"])
GRACE = timedelta(minutes=5)


class Invite(Input):
    code: str = Field(pattern="^[A-Fa-f0-9]{10}$")


class Round(Input):
    room_id: str
    number: int


class Turn(Round, Move):
    pass


class State(BaseModel):
    stats: Totals
    opponent: str | None = None
    series: Totals | None = None
    cup: str | None = None
    room_id: str | None = None
    number: int = 0
    code: str | None = None
    joined: bool = False
    board: str = "........."
    mark: str = "X"
    result: str | None = None
    line: tuple[int, ...] = ()
    requested: bool = False
    invited: bool = False
    invite_seconds: int | None = None
    reconnect_seconds: int | None = None


def live(db, room):
    if not room:
        return False
    now = sessions.now()
    expired = (
        min(room.host_seen, room.guest_seen) + GRACE <= now
        if room.guest
        else room.expires <= now
    )
    if room.cup_id:
        cup = db.get(Cup, room.cup_id)
        expired |= cup.cancelled or (cup.champion is None and cup.expires <= now)
    for sid in (room.host, room.guest):
        if sid:
            record = db.get(LoginSession, sid)
            expired |= record.ended_at is not None or record.expires_at <= now
    if expired:
        db.delete(room)
    return not expired


def find_room(db, current):
    ids = select(LoginSession.session_id).where(LoginSession.user_id == current.user_id)
    room = db.scalar(
        select(PrivateRoom).where(
            or_(PrivateRoom.host.in_(ids), PrivateRoom.guest.in_(ids))
        )
    )
    if live(db, room):
        if current.session_id not in (room.host, room.guest):
            raise HTTPException(
                409, "Leave the private room on your other device first."
            )
        return room


def mark(room, sid):
    return "X" if (room.host == sid) == (room.number % 2 == 1) else "O"


def series(db, room, uid):
    counts = dict(
        db.execute(
            select(PrivateResult.outcome, func.count())
            .where(PrivateResult.room_id == room.room_id, PrivateResult.user_id == uid)
            .group_by(PrivateResult.outcome)
        ).all()
    )
    return Totals(**{key: counts.get(key, 0) for key in ("wins", "losses", "draws")})


def finished(db, room):
    score = series(db, room, db.get(LoginSession, room.host).user_id)
    return max(score.wins, score.losses) >= 2


def participant(db, sid):
    return db.get(User, db.get(LoginSession, sid).user_id)


def state(db, current, room=None, code=None):
    counts = dict(
        db.execute(
            select(PrivateResult.outcome, func.count())
            .where(PrivateResult.user_id == current.user_id)
            .group_by(PrivateResult.outcome)
        ).all()
    )
    stats = Totals(**{key: counts.get(key, 0) for key in ("wins", "losses", "draws")})
    if not room:
        return State(stats=stats)
    sid = current.session_id
    # Only report a delay, not the other session identifier or timestamps.
    now = sessions.now()
    opponent_seen = room.guest_seen if sid == room.host else room.host_seen
    countdown = None
    if opponent_seen and now - opponent_seen >= timedelta(seconds=15):
        countdown = max(0, ceil((opponent_seen + GRACE - now).total_seconds()))
    result, line = tictactoe.outcome(room.board)
    return State(
        stats=stats,
        room_id=room.room_id,
        number=room.number,
        joined=bool(room.guest),
        opponent=participant(db, room.guest if sid == room.host else room.host).username
        if room.guest
        else None,
        series=series(db, room, current.user_id) if room.guest else None,
        cup=("Final" if room.final else "Semifinal") if room.cup_id else None,
        invite_seconds=None
        if room.guest
        else max(0, ceil((room.expires - now).total_seconds())),
        reconnect_seconds=countdown,
        board=room.board,
        mark=mark(room, sid),
        result=result,
        line=line,
        code=code,
        requested=room.vote == sid,
        invited=bool(room.vote and room.vote != sid),
    )


def touch(room, current):
    if current.session_id == room.host:
        room.host_seen = sessions.now()
    else:
        room.guest_seen = sessions.now()


@router.post("/sync")
def sync(db: DB, active: Active) -> State:
    """Reconnect and report presence without renewing the login."""
    current = active[1]
    room = find_room(db, current)
    if room:
        touch(room, current)
    return state(db, current, room)


@router.post("/create", status_code=201)
def create(db: DB, principal: Principal) -> State:
    current = principal[1]
    if find_room(db, current):
        raise HTTPException(409, "Leave your current room first.")
    return new_invitation(db, current)


def new_invitation(db, current):
    code = token_hex(5).upper()
    now = sessions.now()
    room = PrivateRoom(
        room_id=uuid4().hex,
        invite_hash=sessions.digest(code),
        host=current.session_id,
        host_seen=now,
        number=1,
        moves="",
        expires=now + timedelta(minutes=10),
        board=".........",
    )
    db.add(room)
    return state(db, current, room, code)


def start(db, room):
    for sid in (room.host, room.guest):
        prepare_start(db, db.get(LoginSession, sid))


@router.post("/join")
def join(data: Invite, db: DB, principal: Principal) -> State:
    current = principal[1]
    if find_room(db, current):
        raise HTTPException(409, "Leave your current room first.")
    room = db.scalar(
        select(PrivateRoom).where(
            PrivateRoom.invite_hash == sessions.digest(data.code.upper())
        )
    )
    if not live(db, room):
        raise HTTPException(404, "Invitation expired or unavailable.")
    room.guest = current.session_id
    room.invite_hash = None
    room.host_seen = room.guest_seen = sessions.now()
    start(db, room)
    return state(db, current, room)


def require_room(db, current, data):
    room = find_room(db, current)
    if not room or (room.room_id, room.number) != (data.room_id, data.number):
        raise HTTPException(409, "Room or round has changed.")
    touch(room, current)
    return room


@router.post("/replace")
def replace_invite(data: Round, db: DB, principal: Principal) -> State:
    """Replace a waiting room atomically. A stale tab cannot replace its successor."""
    current = principal[1]
    room = require_room(db, current, data)
    if room.guest or room.host != current.session_id:
        raise HTTPException(409, "Only a waiting host can replace an invitation.")
    db.delete(room)
    db.flush()
    return new_invitation(db, current)


@router.post("/move")
def move(data: Turn, db: DB, principal: Principal) -> State:
    current = principal[1]
    room = require_room(db, current, data)
    if (
        not room.guest
        or tictactoe.outcome(room.board)[0]
        or room.board[data.cell] != "."
        or data.ply != 9 - room.board.count(".")
        or mark(room, current.session_id) != "XO"[data.ply % 2]
    ):
        raise HTTPException(409, "Not a legal move.")
    if room.moves is not None:
        room.moves += str(data.cell)
    room.board = tictactoe.play(room.board, data.cell, None)
    result, _ = tictactoe.outcome(room.board)
    if result:
        for sid in (room.host, room.guest):
            outcome = (
                "draws"
                if result == "draw"
                else ("wins" if mark(room, sid) == result else "losses")
            )
            rival = participant(db, room.guest if sid == room.host else room.host)
            uid = db.get(LoginSession, sid).user_id
            record(db, uid, rival.username, mark(room, sid), room.moves, result)
            db.add(
                PrivateResult(
                    room_id=room.room_id,
                    number=room.number,
                    user_id=uid,
                    outcome=outcome,
                )
            )
        room.moves = None
        if room.cup_id and result != "draw" and finished(db, room):
            winner = participant(
                db, room.host if mark(room, room.host) == result else room.guest
            )
            if room.final:
                db.get(Cup, room.cup_id).champion = winner.user_id
            else:
                db.get(Seat, (room.cup_id, winner.user_id)).finalist = True
    return state(db, current, room)


@router.post("/rematch")
def rematch(data: Round, db: DB, principal: Principal) -> State:
    current = principal[1]
    room = require_room(db, current, data)
    if finished(db, room):
        raise HTTPException(409, "Series complete.")
    if not tictactoe.outcome(room.board)[0]:
        raise HTTPException(409, "Finish this round first.")
    if room.vote and room.vote != current.session_id:
        start(db, room)
        room.vote = None
        room.number += 1
        room.board = "........."
        room.moves = ""
    else:
        room.vote = current.session_id
    return state(db, current, room)


@router.post("/leave")
def leave(data: Round, db: DB, principal: Principal) -> State:
    current = principal[1]
    db.delete(require_room(db, current, data))
    return state(db, current)
