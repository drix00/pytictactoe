#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the notation of the cells and the positions.

.. py:currentmodule:: tests.engine.test_notation
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from itertools import product

# Third party modules.
import pytest

# Local modules.

# Project modules.
from pytictactoe.engine import (
    Board, Cell, NotationError, Player, format_cell, format_position, parse_cell, parse_position,
)

# Globals and constants variables.


def reachable_positions() -> set[str]:
    """
    Play all the games, and collect their positions.

    :return: the notation of each position, from the empty board to the final ones.
    """
    found: set[str] = set()
    waiting = [Board()]
    while waiting:
        board = waiting.pop()
        text = format_position(board)
        if text in found:
            continue
        found.add(text)
        if board.winning_line() is None:
            for cell in board.empty_cells():
                after = board.copy()
                after.place(*cell, board.next_player())
                waiting.append(after)
    return found


@pytest.mark.parametrize(("cell", "text"), [((0, 0), "a0"), ((0, 2), "c0"), ((2, 0), "a2"), ((1, 2), "c1")])
def test_cells(cell: Cell, text: str) -> None:
    """
    The letter is the column, and the number is the row, from 0 at the top as in NumPy.

    :param cell: the row and the column.
    :param text: the notation.
    """
    assert format_cell(cell) == text
    assert parse_cell(text) == cell


@pytest.mark.parametrize("text", ["", "a", "0", "a3", "d0", "A0", "0a", "a00", "a-1", " a0", "a0 ", "a0b1", "a\u0661"])
def test_invalid_cells(text: str) -> None:
    """
    Only one text is accepted for each cell of the board.

    :param text: a text that is not a cell.
    """
    with pytest.raises(NotationError):
        parse_cell(text)


def test_cell_outside_the_board_has_no_notation() -> None:
    """A wrong cell is refused, and not written as another one."""
    with pytest.raises(ValueError, match="outside"):
        format_cell((0, -1))


def test_position() -> None:
    """The rows are written from the top, then the player whose turn it is."""
    board = parse_position("X1O/1X1/3 O")

    assert board.get(0, 0) is Player.X
    assert board.get(0, 2) is Player.O
    assert board.get(1, 1) is Player.X
    assert len(board.empty_cells()) == 6
    assert board.next_player() is Player.O
    assert format_position(board) == "X1O/1X1/3 O"


def test_empty_position() -> None:
    """The game starts with this position."""
    assert format_position(Board()) == "3/3/3 X"


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("", "form"),
        ("3/3/3", "form"),
        ("3/3/3 x", "form"),
        ("3/3/3  X", "form"),
        ("3/3/Z2 X", "form"),
        ("3/3/03 X", "form"),
        ("3/3 X", "3 rows"),
        ("3/3/3/3 X", "3 rows"),
        ("3/3/2 X", "3 cells"),
        ("3/3/111 X", "3 cells"),
        ("3/3/3 O", "turn"),
        ("X2/3/3 X", "turn"),
        ("XX1/3/3 O", "number of marks"),
        ("O2/3/3 X", "number of marks"),
        ("XXX/OOO/3 X", "after the end"),
        ("XXX/OO1/O2 X", "after the end"),
        ("OOO/XX1/XX1 O", "after the end"),
    ],
)
def test_invalid_positions(text: str, message: str) -> None:
    """
    A text that no game can give is refused, with the reason.

    :param text: the wrong position.
    :param message: a part of the reason.
    """
    with pytest.raises(NotationError, match=message):
        parse_position(text)


def test_accepted_positions_are_the_reachable_ones() -> None:
    """Of all the ways to fill the board, only the 5478 positions of a real game are accepted."""
    accepted = set()
    for marks in product(".XO", repeat=9):
        rows = ["".join(marks[start:start + 3]) for start in (0, 3, 6)]
        text = "/".join(rows).replace("...", "3").replace("..", "2").replace(".", "1")
        for player in Player:
            position = f"{text} {player.value}"
            try:
                board = parse_position(position)
            except NotationError:
                continue
            assert format_position(board) == position
            accepted.add(position)

    assert len(accepted) == 5478
    assert accepted == reachable_positions()
