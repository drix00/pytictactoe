#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the prediction of the result.

.. py:currentmodule:: tests.engine.test_solver
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from collections import Counter

# Third party modules.
import pytest

# Local modules.

# Project modules.
from pytictactoe.engine import Board, Cell, Player, Prediction, Solver, parse_cell, parse_position

# Globals and constants variables.
LINES = ("012", "345", "678", "036", "147", "258", "048", "246")


def solve_text(marks: str, known: dict[str, tuple[int, int]]) -> tuple[int, int]:
    """
    Solve a position in another way than the engine, to compare the results.

    :param marks: the nine cells, row by row, with a dot for an empty one.
    :param known: the positions already solved, which this function completes.
    :return: 1 if X wins, -1 if O wins and 0 for a draw, then the number of moves before the end.
    """
    if marks not in known:
        sign, mark = (1, "X") if marks.count("X") == marks.count("O") else (-1, "O")
        if any({marks[int(index)] for index in line} in ({"X"}, {"O"}) for line in LINES):
            known[marks] = (-sign, 0)
        elif "." not in marks:
            known[marks] = (0, 0)
        else:
            after = [solve_text(marks[:i] + mark + marks[i + 1:], known) for i in range(9) if marks[i] == "."]
            best = max(result * sign for result, _ in after) * sign
            lengths = [length for result, length in after if result == best]
            # The winner is quick, and the loser resists.
            known[marks] = (best, 1 + (min(lengths) if best == sign else max(lengths)))
    return known[marks]


def test_all_positions() -> None:
    """The prediction is right for the 5478 positions of the game."""
    known: dict[str, tuple[int, int]] = {}
    solve_text("." * 9, known)
    solver = Solver()
    winners = {1: Player.X, 0: None, -1: Player.O}

    for marks, (result, length) in known.items():
        board = Board({divmod(index, 3): Player(mark) for index, mark in enumerate(marks) if mark != "."})
        assert solver.predict(board) == Prediction(winners[result], length), marks

    assert Counter(result for result, _ in known.values()) == {1: 2936, -1: 1474, 0: 1068}


def test_perfect_play_is_a_draw() -> None:
    """The game is solved: nobody wins from the empty board, and no first move is better."""
    solver = Solver()

    assert solver.predict(Board()) == Prediction(None, 9)
    assert solver.best_moves(Board()) == Board().empty_cells()


@pytest.mark.parametrize(
    ("opening", "replies"),
    [("a0", {"b1"}), ("b1", {"a0", "c0", "a2", "c2"}), ("b0", {"a0", "c0", "b1", "b2"})],
)
def test_replies_to_each_opening(opening: str, replies: set[str]) -> None:
    """
    O only draws with some replies: the center after a corner, or the corners after the center.

    :param opening: the first move.
    :param replies: the cells that do not lose.
    """
    solver = Solver()
    board = Board().after(parse_cell(opening), Player.X)
    expected = {parse_cell(reply) for reply in replies}

    assert set(solver.best_moves(board)) == expected
    assert {cell for cell in board.empty_cells() if not solver.is_mistake(board, cell)} == expected


@pytest.mark.parametrize(
    ("position", "prediction", "best"),
    [
        ("XX1/OO1/3 X", Prediction(Player.X, 1), ["c0"]),
        # X also wins with any other move, but later.
        ("XX1/O2/O2 X", Prediction(Player.X, 1), ["c0"]),
        # All the moves lose, but only this one stops the diagonal, so that X needs another turn.
        ("XO1/1X1/3 O", Prediction(Player.X, 4), ["c2"]),
    ],
)
def test_quick_win_and_long_defence(position: str, prediction: Prediction, best: list[str]) -> None:
    """
    Among the moves with the same result, the best ones win sooner or lose later.

    :param position: the notation of the position.
    :param prediction: the expected prediction.
    :param best: the expected best moves.
    """
    solver = Solver()
    board = parse_position(position)

    assert solver.predict(board) == prediction
    assert solver.best_moves(board) == [parse_cell(cell) for cell in best]


def test_evaluate_moves() -> None:
    """Each empty cell has the prediction of the position after it."""
    evaluation = Solver().evaluate_moves(parse_position("XX1/OO1/XOX O"))

    assert evaluation == {(0, 2): Prediction(None, 1), (1, 2): Prediction(Player.O, 0)}


@pytest.mark.parametrize(
    ("position", "cell", "expected"),
    [
        # A slower win has the same result.
        ("XX1/O2/O2 X", (0, 2), False),
        ("XX1/O2/O2 X", (1, 2), False),
        # Here X can win, but this block only gives a draw, and this corner loses.
        ("XX1/OO1/3 X", (1, 2), True),
        ("XX1/OO1/3 X", (2, 0), True),
        # The position is already lost, so no move makes it worse.
        ("XX1/XO1/2O O", (1, 2), False),
    ],
)
def test_mistakes(position: str, cell: Cell, expected: bool) -> None:
    """
    A mistake is a move that gives a worse result, and not only a longer way.

    :param position: the notation of the position.
    :param cell: the move.
    :param expected: True if it is a mistake.
    """
    assert Solver().is_mistake(parse_position(position), cell) is expected


@pytest.mark.parametrize("position", ["XXX/OO1/3 O", "XOX/XOO/OXX O"])
def test_end_of_the_game(position: str) -> None:
    """
    The result of a finished game is known, and there is no move to study.

    :param position: the notation of the final position.
    """
    solver = Solver()
    board = parse_position(position)

    assert solver.predict(board) == Prediction(Player.X if board.has_line(Player.X) else None, 0)
    with pytest.raises(ValueError, match="over"):
        solver.best_moves(board)
    with pytest.raises(ValueError, match="over"):
        solver.is_mistake(board, (2, 2))


@pytest.mark.parametrize(
    ("prediction", "text"),
    [
        (Prediction(Player.X, 4), "X wins in 4 moves"),
        (Prediction(Player.O, 1), "O wins in 1 move"),
        (Prediction(Player.O, 0), "O won"),
        (Prediction(None, 3), "draw"),
        (Prediction(None, 0), "draw"),
    ],
)
def test_text_of_a_prediction(prediction: Prediction, text: str) -> None:
    """
    The window and the command describe a prediction with the same words.

    :param prediction: the prediction.
    :param text: the expected text.
    """
    assert str(prediction) == text


@pytest.mark.parametrize(
    ("move", "winner", "replies"),
    [
        ("a2", Player.O, {"b2": Player.O, "c2": None}),
        ("b2", None, {"a2": Player.X, "c2": None}),
        ("c2", Player.X, {}),
    ],
)
def test_example_of_the_documentation(move: str, winner: Player | None, replies: dict[str, Player | None]) -> None:
    """
    The example solved by hand in the page about the mathematics is right.

    :param move: a move of X.
    :param winner: the predicted winner after this move.
    :param replies: the predicted winner after each reply of O.
    """
    solver = Solver()
    board = parse_position("XOX/OOX/3 X")
    after = board.after(parse_cell(move), Player.X)

    assert solver.predict(after).winner is winner
    if replies:
        found = {cell: prediction.winner for cell, prediction in solver.evaluate_moves(after).items()}
        assert found == {parse_cell(reply): result for reply, result in replies.items()}
