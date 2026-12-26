"""Invite-only knockout brackets; ordinary private rooms enforce every move."""

from datetime import timedelta
from secrets import token_hex
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, StrictBool
from sqlalchemy import delete, func, select

from . import rooms, sessions
from .dependencies import DB, Active, Principal
from .models import Cup, LoginSession, PrivateRoom, RankingConsent, Seat, User
from .schemas import Input

router = APIRouter(prefix="/games/tic-tac-toe/cups", tags=["Knockout"])


class CupKey(Input):
    cup_id: int


class Readiness(CupKey):
    ready: StrictBool = True


class Consent(Input):
    visible: StrictBool


class Standing(BaseModel):
    name: str
    titles: int


class Bracket(BaseModel):
    visible: bool
    leaders: list[Standing]
    cup_id: int | None = None
    code: str | None = None
    players: list[str] = []
    finalists: list[str] = []
    champion: str | None = None
    host: bool = False
    eligible: bool = False
    ready: bool = False
    playing: bool = False


def latest(db, uid):
    cup = db.scalar(
        select(Cup)
        .join(Seat, Seat.cup_id == Cup.id)
        .where(
            Seat.user_id == uid,
            Cup.cancelled.is_(False),
            (Cup.champion.is_not(None)) | (Cup.expires > sessions.now()),
        )
        .order_by(Cup.champion.is_(None).desc(), Cup.id.desc())
        .limit(1)
    )
    return cup


def seats(db, cup):
    return list(
        db.scalars(select(Seat).where(Seat.cup_id == cup.id).order_by(Seat.position))
    )


def pairing(players, me):
    if len(players) != 4:
        return []
    if me.finalist:
        finalists = [p for p in players if p.finalist]
        return finalists if len(finalists) == 2 else []
    pair = [p for p in players if p.position // 2 == me.position // 2]
    return [] if any(p.finalist for p in pair) else pair


def view(db, current, code=None):
    uid = current.user_id
    titles = func.count(Cup.id)
    leaders = db.execute(
        select(User.username, titles)
        .select_from(User)
        .join(RankingConsent)
        .join(Cup, Cup.champion == User.user_id)
        .where(User.status == "active")
        .group_by(User.user_id)
        .order_by(titles.desc(), User.username)
        .limit(20)
    )
    result = Bracket(
        visible=bool(db.get(RankingConsent, uid)),
        code=code,
        leaders=[Standing(name=n, titles=t) for n, t in leaders],
    )
    cup = latest(db, uid)
    if not cup:
        return result
    players = seats(db, cup)
    me = next(p for p in players if p.user_id == uid)
    names = {p.user_id: db.get(User, p.user_id).username for p in players}
    result.cup_id = cup.id
    result.players = list(names.values())
    result.finalists = [names[p.user_id] for p in players if p.finalist]
    result.host = me.position == 0
    result.champion = names.get(cup.champion)
    result.eligible = bool(not cup.champion and pairing(players, me))
    result.ready = me.ready == current.session_id
    room = db.scalar(
        select(PrivateRoom).where(
            PrivateRoom.cup_id == cup.id,
            (PrivateRoom.host == current.session_id)
            | (PrivateRoom.guest == current.session_id),
        )
    )
    result.playing = rooms.live(db, room) and not rooms.finished(db, room)
    return result


@router.get("")
def status(db: DB, active: Active) -> Bracket:
    return view(db, active[1])


@router.post("/consent")
def consent(data: Consent, db: DB, principal: Principal) -> Bracket:
    uid = principal[0].user_id
    if data.visible:
        db.merge(RankingConsent(user_id=uid))
    else:
        db.execute(delete(RankingConsent).where(RankingConsent.user_id == uid))
    db.flush()
    return view(db, principal[1])


def available(db, uid):
    cup = latest(db, uid)
    if cup and not cup.champion:
        raise HTTPException(409, "Finish or close your current cup first.")


@router.post("/create")
def create(db: DB, principal: Principal) -> Bracket:
    uid = principal[0].user_id
    available(db, uid)
    code = token_hex(5).upper()
    cup = Cup(
        invite_hash=sessions.digest(code),
        expires=sessions.now() + timedelta(minutes=10),
    )
    db.add(cup)
    db.flush()
    db.add(Seat(cup_id=cup.id, user_id=uid, position=0))
    return view(db, principal[1], code)


@router.post("/join")
def join(data: rooms.Invite, db: DB, principal: Principal) -> Bracket:
    uid = principal[0].user_id
    available(db, uid)
    cup = db.scalar(
        select(Cup).where(Cup.invite_hash == sessions.digest(data.code.upper()))
    )
    if not cup or cup.cancelled or cup.expires <= sessions.now():
        raise HTTPException(404, "Cup unavailable.")
    position = len(seats(db, cup))
    if position == 3:
        cup.invite_hash = None
        cup.expires = sessions.now() + timedelta(hours=2)
    db.add(Seat(cup_id=cup.id, user_id=uid, position=position))
    return view(db, principal[1])


def membership(db, uid, key):
    cup = latest(db, uid)
    if not cup or cup.id != key.cup_id or cup.champion:
        raise HTTPException(409, "Cup unavailable.")
    return cup, db.get(Seat, (cup.id, uid))


@router.post("/cancel")
def cancel(data: CupKey, db: DB, principal: Principal) -> Bracket:
    cup, me = membership(db, principal[0].user_id, data)
    if me.position != 0:
        raise HTTPException(403, "Only the organizer can cancel this cup.")
    cup.cancelled = True
    cup.invite_hash = None
    db.execute(delete(PrivateRoom).where(PrivateRoom.cup_id == cup.id))
    return view(db, principal[1])


@router.post("/ready")
def ready(data: Readiness, db: DB, principal: Principal) -> Bracket:
    user, current = principal
    cup, me = membership(db, user.user_id, data)
    pair = pairing(seats(db, cup), me)
    if not pair:
        raise HTTPException(409, "No match available yet.")
    if not data.ready:
        if me.ready != current.session_id:
            raise HTTPException(409, "Readiness changed. Refresh the bracket.")
        me.ready = None
        return view(db, current)
    old = rooms.find_room(db, current)
    if old:
        if not rooms.finished(db, old):
            raise HTTPException(409, "Leave your other room first.")
        db.delete(old)
        db.flush()
    me.ready = current.session_id
    if all(p.ready for p in pair):
        now = sessions.now()
        for player in pair:
            login = db.get(LoginSession, player.ready)
            if login.ended_at or login.expires_at <= now:
                player.ready = None
                return view(db, current)
            if rooms.find_room(db, login):
                raise HTTPException(409, "Opponent is already playing.")
        room = PrivateRoom(
            room_id=uuid4().hex,
            host=pair[0].ready,
            guest=pair[1].ready,
            host_seen=now,
            guest_seen=now,
            expires=now,
            number=1,
            board=".........",
            moves="",
            cup_id=cup.id,
            final=me.finalist,
        )
        rooms.start(db, room)
        db.add(room)
        for player in pair:
            player.ready = None
    return view(db, current)
