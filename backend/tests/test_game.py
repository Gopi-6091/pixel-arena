from functools import cache

from app.tictactoe import LINES, computer, empty, outcome, play


def test_rules():
    for line in LINES:
        for mark in "XO":
            board = "".join(mark if i in line else "." for i in range(9))
            assert outcome(board) == (mark, line)
    assert outcome("XOXXOOOXX") == ("draw", ())
    assert computer("XX.OO.X..", "normal") == 5
    assert computer("XX..O....", "normal") == 2
    assert computer("X...O.X..", "easy") in [1, 2, 3, 5, 7, 8]
    assert play("XX.OO....", 2, "easy") == "XXXOO...."


def test_hard_never_loses():
    @cache
    def explore(board):
        result, _ = outcome(board)
        assert result != "X"
        if not result:
            for cell in empty(board):
                next_board = play(board, cell, "hard")
                assert next_board[cell] == "X"
                assert next_board.count("O") == min(4, board.count("O") + 1)
                explore(next_board)

    explore(".........")
