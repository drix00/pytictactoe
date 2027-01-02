#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the board.

.. py:currentmodule:: tests.engine.test_board
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.

# Third party modules.
import pytest

# Local modules.

# Project modules.
from pytictactoe.engine import Board, Player

# Globals and constants variables.
WINNING_LINES = [
    ((0, 0), (0, 1), (0, 2)),
    ((1, 0), (1, 1), (1, 2)),
    ((2, 0), (2, 1), (2, 2)),
    ((0, 0), (1, 0), (2, 0)),
    ((0, 1), (1, 1), (2, 1)),
    ((0, 2), (1, 2), (2, 2)),
    ((0, 0), (1, 1), (2, 2)),
    ((0, 2), (1, 1), (2, 0)),
]

OUT_OF_RANGE_CELLS = [(-1, 0), (0, -1), (3, 0), (0, 3)]


def test_opponents() -> None:
    """Each player is the opponent of the other."""
    assert Player.X.opponent is Player.O
    assert Player.O.opponent is Player.X


def test_new_board_is_empty() -> None:
    """A new board has nine empty cells and no winning line."""
    board = Board()

    assert all(board.get(row, column) is None for row in range(3) for column in range(3))
    assert not board.is_full()
    assert board.winning_line() is None


def test_place_changes_only_one_cell() -> None:
    """A mark is stored at its row and column, and nowhere else."""
    board = Board()

    board.place(0, 2, Player.X)

    marked = [(row, column) for row in range(3) for column in range(3) if board.get(row, column)]
    assert marked == [(0, 2)]
    assert board.get(0, 2) is Player.X


def test_place_on_occupied_cell_keeps_the_mark() -> None:
    """An occupied cell is refused and its mark is unchanged."""
    board = Board()
    board.place(1, 1, Player.X)

    with pytest.raises(ValueError, match="occupied"):
        board.place(1, 1, Player.O)

    assert board.get(1, 1) is Player.X


@pytest.mark.parametrize(("row", "column"), OUT_OF_RANGE_CELLS)
def test_out_of_range_cells_are_refused(row: int, column: int) -> None:
    """
    Cells outside the board are refused, including negative Python indexes.

    :param row: row outside the board, or valid if the column is not.
    :param column: column outside the board, or valid if the row is not.
    """
    board = Board()

    with pytest.raises(ValueError, match="outside"):
        board.get(row, column)
    with pytest.raises(ValueError, match="outside"):
        board.place(row, column, Player.X)


@pytest.mark.parametrize("player", list(Player))
@pytest.mark.parametrize("line", WINNING_LINES)
def test_winning_lines(line: tuple[tuple[int, int], ...], player: Player) -> None:
    """
    Each of the 8 lines wins for both players, but only once it is complete.

    :param line: the three cells to fill.
    :param player: the player who fills them.
    """
    board = Board()
    for row, column in line[:2]:
        board.place(row, column, player)
    assert board.winning_line() is None

    board.place(*line[2], player)

    assert board.winning_line() == line


def test_mixed_line_does_not_win() -> None:
    """A full line with marks of both players is not a winning line."""
    board = Board()
    board.place(0, 0, Player.X)
    board.place(0, 1, Player.O)
    board.place(0, 2, Player.X)

    assert board.winning_line() is None


def test_board_is_full_after_nine_marks() -> None:
    """The board is full with the ninth mark, not before."""
    board = Board()
    for index in range(9):
        assert not board.is_full()
        board.place(*divmod(index, 3), Player.X)

    assert board.is_full()


def test_empty_cells() -> None:
    """The empty cells are listed row by row."""
    board = Board()
    assert board.empty_cells() == [(row, column) for row in range(3) for column in range(3)]

    board.place(0, 0, Player.X)
    board.place(1, 2, Player.O)

    assert board.empty_cells() == [(0, 1), (0, 2), (1, 0), (1, 1), (2, 0), (2, 1), (2, 2)]


def test_copy_is_independent() -> None:
    """A copy has the same marks, and the two boards then change separately."""
    board = Board()
    board.place(0, 0, Player.X)

    copy = board.copy()
    copy.place(1, 1, Player.O)
    board.place(2, 2, Player.O)

    assert copy.get(0, 0) is Player.X
    assert copy.get(2, 2) is None
    assert board.get(1, 1) is None


def test_next_player() -> None:
    """The number of marks gives whose turn it is, because X starts and the players alternate."""
    board = Board()
    assert board.next_player() is Player.X

    board.place(0, 0, Player.X)
    assert board.next_player() is Player.O

    board.place(1, 1, Player.O)
    assert board.next_player() is Player.X


def test_after_gives_a_new_board() -> None:
    """A move can be studied without changing the board."""
    board = Board()

    after = board.after((1, 2), Player.X)

    assert after.get(1, 2) is Player.X
    assert board.get(1, 2) is None
    with pytest.raises(ValueError, match="occupied"):
        after.after((1, 2), Player.O)


def test_is_over() -> None:
    """A round ends with a line or a full board."""
    line = {(0, 0): Player.X, (0, 1): Player.X, (0, 2): Player.X}
    full = {(row, column): Player.X for row in range(3) for column in range(3)}

    assert not Board().is_over()
    assert Board(line).is_over()
    assert Board(full).is_over()


def test_winner() -> None:
    """The winner is the player whose marks fill a line."""
    assert Board().winner() is None
    assert Board({(row, 1): Player.O for row in range(3)}).winner() is Player.O
