"""Pure board rules. Positions use row-major indices, X always starts."""

from functools import cache
from random import choice

LINES = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
)


def outcome(board):
    for a, b, c in LINES:
        if board[a] != "." and board[a] == board[b] == board[c]:
            return board[a], (a, b, c)
    return (None if "." in board else "draw"), ()


def place(board, cell, mark):
    return board[:cell] + mark + board[cell + 1 :]


def empty(board):
    return [i for i, mark in enumerate(board) if mark == "."]


@cache
def score(board, turn):
    """Minimax from O's perspective; prefer faster wins and slower losses."""
    result, _ = outcome(board)
    if result:
        return {"O": 1, "X": -1, "draw": 0}[result] * (1 + board.count("."))
    opponent = "X" if turn == "O" else "O"
    best = max if turn == "O" else min
    return best(score(place(board, i, turn), opponent) for i in empty(board))


def computer(board, difficulty):
    cells = empty(board)
    if difficulty == "hard":
        return max(cells, key=lambda i: score(place(board, i, "O"), "X"))
    if difficulty == "normal":
        for mark in ("O", "X"):
            for i in cells:
                if outcome(place(board, i, mark))[0] == mark:
                    return i
    return choice(cells)


def play(board, cell, difficulty):
    mark = "X" if board.count("X") == board.count("O") else "O"
    board = place(board, cell, mark)
    if difficulty and not outcome(board)[0]:
        board = place(board, computer(board, difficulty), "O")
    return board
