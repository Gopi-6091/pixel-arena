from datetime import UTC, datetime

from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import delete, func, select
from sqlalchemy.orm import aliased

from . import sessions
from .dependencies import DB, Principal
from .models import PrivateResult, Replay, User

router = APIRouter(prefix="/games/tic-tac-toe", tags=["Records"])


class Playback(BaseModel):
    opponent: str
    mark: str
    moves: str
    result: str
    played: datetime


class Rival(BaseModel):
    opponent: str
    wins: int
    losses: int
    draws: int


class History(BaseModel):
    games: list[Playback]
    rivals: list[Rival]


def record(db, uid, opponent, mark, moves, result):
    if not moves:
        return  # Pre-upgrade boards have no reliable move order.
    db.add(
        Replay(
            user_id=uid,
            opponent=opponent,
            mark=mark,
            moves=moves,
            result=result,
            played=sessions.now(),
        )
    )
    db.flush()
    keep = (
        select(Replay.id)
        .where(Replay.user_id == uid)
        .order_by(Replay.id.desc())
        .limit(30)
    )
    db.execute(
        delete(Replay)
        .where(Replay.user_id == uid, Replay.id.not_in(keep))
        .execution_options(synchronize_session=False)
    )


@router.get("/history")
def history(db: DB, principal: Principal) -> History:
    uid = principal[0].user_id
    games = db.scalars(
        select(Replay).where(Replay.user_id == uid).order_by(Replay.id.desc()).limit(30)
    )
    # Pair the two participant rows; never allow client-selected account IDs.
    mine, other = aliased(PrivateResult), aliased(PrivateResult)
    pairs = db.execute(
        select(User.username, mine.outcome, func.count())
        .select_from(mine)
        .join(
            other,
            (mine.room_id == other.room_id)
            & (mine.number == other.number)
            & (mine.user_id != other.user_id),
        )
        .join(User, User.user_id == other.user_id)
        .where(mine.user_id == uid)
        .group_by(User.username, mine.outcome)
        .order_by(User.username)
    )
    rivals = {}
    for name, outcome, count in pairs:
        rivals.setdefault(name, {"wins": 0, "draws": 0, "losses": 0})[outcome] = count
    return History(
        games=[
            Playback(
                opponent=g.opponent,
                mark=g.mark,
                moves=g.moves,
                result=g.result,
                played=g.played.replace(tzinfo=UTC),
            )
            for g in games
        ],
        rivals=[Rival(opponent=name, **counts) for name, counts in rivals.items()],
    )
