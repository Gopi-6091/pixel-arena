from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import delete, func, select, update

from . import sessions, tictactoe
from .dependencies import DB, Principal
from .history import record
from .models import GameRound, LoginSession
from .schemas import Input

router = APIRouter(prefix="/games/tic-tac-toe", tags=["Tic-Tac-Toe"])


class Solo(Input):
    mode: Literal["solo"]
    difficulty: Literal["easy", "normal", "hard"]


class Local(Input):
    mode: Literal["local"]


class Move(Input):
    cell: int = Field(strict=True, ge=0, le=8)
    ply: int = Field(strict=True, ge=0, le=8)


class Totals(BaseModel):
    wins: int
    draws: int
    losses: int


class Position(BaseModel):
    round_id: str
    board: str
    result: Literal["X", "O", "draw"] | None
    line: tuple[int, ...]
    stats: Totals


def totals(db, user_id):
    counts = dict(
        db.execute(
            select(GameRound.result, func.count())
            .join(LoginSession)
            .where(
                LoginSession.user_id == user_id,
                GameRound.difficulty.is_not(None),
                GameRound.result.is_not(None),
            )
            .group_by(GameRound.result)
        ).all()
    )
    return Totals(
        wins=counts.get("X", 0), draws=counts.get("draw", 0), losses=counts.get("O", 0)
    )


def position(db, user_id, game, line=()):
    return Position(
        round_id=game.round_id,
        board=game.board,
        result=game.result,
        line=line,
        stats=totals(db, user_id),
    )


@router.get("/stats")
def statistics(db: DB, principal: Principal) -> Totals:
    """Combined completed solo results for the signed-in account."""
    return totals(db, principal[0].user_id)


@router.post("/rounds", status_code=201)
def start_round(data: Solo | Local, db: DB, principal: Principal) -> Position:
    """Start or rematch. Only a successful start ends older active sessions."""
    user, current = principal
    prepare_start(db, current)
    game = GameRound(
        round_id=uuid4().hex,
        session_id=current.session_id,
        board=".........",
        moves="",
        difficulty=data.difficulty if isinstance(data, Solo) else None,
    )
    db.add(game)
    return position(db, user.user_id, game)


def prepare_start(db, current):
    stamp = sessions.now()
    own = LoginSession.user_id == current.user_id
    active = (own, LoginSession.ended_at.is_(None), LoginSession.expires_at > stamp)
    # The shared immediate transaction serializes logins, starts and moves.
    newest = db.scalar(
        select(LoginSession.session_id)
        .where(*active)
        .order_by(LoginSession.login_at.desc(), LoginSession.login_order.desc())
        .limit(1)
    )
    if newest != current.session_id:
        raise HTTPException(409, "Start on your most recently signed-in device.")
    db.execute(
        update(LoginSession)
        .where(*active, LoginSession.session_id != current.session_id)
        .values(ended_at=stamp, end_reason="game_start")
    )
    db.execute(
        delete(GameRound).where(
            GameRound.result.is_(None),
            GameRound.session_id.in_(select(LoginSession.session_id).where(own)),
        )
    )


@router.post("/rounds/{round_id}/moves")
def make_move(round_id: str, data: Move, db: DB, principal: Principal) -> Position:
    """Place one mark, including the server's reply in solo mode."""
    user, current = principal
    game = db.get(GameRound, round_id)
    if not game or game.session_id != current.session_id:
        raise HTTPException(404, "Round no longer available. Start a new game.")
    if (
        game.result
        or game.board[data.cell] != "."
        or data.ply != 9 - game.board.count(".")
    ):
        raise HTTPException(409, "This move is no longer valid.")
    before = game.board
    game.board = tictactoe.play(game.board, data.cell, game.difficulty)
    if game.difficulty and game.moves is not None:
        game.moves += str(data.cell)
        game.moves += "".join(
            str(i) for i in range(9) if i != data.cell and before[i] != game.board[i]
        )
    game.result, line = tictactoe.outcome(game.board)
    if game.result and game.difficulty:
        record(
            db,
            user.user_id,
            "Computer · " + game.difficulty,
            "X",
            game.moves,
            game.result,
        )
        game.moves = None
    if game.result and game.difficulty is None:
        db.delete(game)
    return position(db, user.user_id, game, line)
