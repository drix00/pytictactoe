#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Notation of the cells and the positions, similar to the one of chess.

.. py:currentmodule:: pytictactoe.engine.notation
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
import re
from itertools import groupby
from string import ascii_lowercase

# Third party modules.

# Local modules.

# Project modules.
from pytictactoe.engine.board import BOARD_SIZE, Board, Cell, Player

# Globals and constants variables.
CELL_PATTERN = re.compile(r"([a-z])(0|[1-9][0-9]*)")

POSITION_PATTERN = re.compile(r"((?:[XO/]|[1-9][0-9]?)+) ([XO])")


class NotationError(ValueError):
    """A text that is not a valid cell, position or game log."""


def format_cell(cell: Cell) -> str:
    """
    Write a cell, such as ``a0`` for the top left one.

    :param cell: the row and the column, from 0 at the top left, as in NumPy.
    :return: the letter of the column, then the number of the row.
    :raises ValueError: if the cell is outside the board.
    """
    row, column = cell
    if not (0 <= row < BOARD_SIZE and 0 <= column < BOARD_SIZE):
        raise ValueError(f"Cell ({row}, {column}) is outside the board.")
    return f"{ascii_lowercase[column]}{row}"


def parse_cell(text: str) -> Cell:
    """
    Read a cell.

    :param text: the letter of the column, then the number of the row.
    :return: the row and the column.
    :raises NotationError: if the text is not a cell of the board.
    """
    match = CELL_PATTERN.fullmatch(text)
    if match is not None:
        # The names are compared, because a very long number cannot be converted.
        for cell in Board().empty_cells():
            if format_cell(cell) == text:
                return cell
    raise NotationError(f"{text!r} is not a cell of the board.")


def format_position(board: Board) -> str:
    """
    Write a position, such as ``X1O/1X1/3 O``.

    :param board: the board.
    :return: the rows from the top, separated by a slash, in which a number is a count of empty
        cells, then the player whose turn it is.
    """
    rows = (_format_row([board.get(row, column) for column in range(BOARD_SIZE)]) for row in range(BOARD_SIZE))
    return f"{'/'.join(rows)} {board.next_player().value}"


def parse_position(text: str) -> Board:
    """
    Read a position.

    :param text: the position, as written by :py:func:`format_position`.
    :return: the board.
    :raises NotationError: if the text is wrong, or if no game can give this position.
    """
    match = POSITION_PATTERN.fullmatch(text)
    if match is None:
        raise NotationError(f"{text!r} does not have the form of a position, such as 'X1O/1X1/3 O'.")
    rows = match[1].split("/")
    if len(rows) != BOARD_SIZE:
        raise NotationError(f"{text!r} does not have {BOARD_SIZE} rows.")
    board = Board({
        (row, column): player
        for row, row_text in enumerate(rows)
        for column, player in enumerate(_parse_row(row_text))
        if player is not None
    })
    _check_reachable(board)
    if board.next_player() is not Player(match[2]):
        raise NotationError(f"It is not the turn of {match[2]} in {text!r}.")
    return board


def _format_row(marks: list[Player | None]) -> str:
    """
    Write a row.

    :param marks: the content of each cell of the row.
    :return: the marks, and the number of empty cells between them.
    """
    parts: list[str] = []
    for player, group in groupby(marks):
        count = len(list(group))
        parts.append(str(count) if player is None else player.value * count)
    return "".join(parts)


def _parse_row(text: str) -> list[Player | None]:
    """
    Read a row.

    :param text: the row, as written in a position.
    :return: the content of each cell.
    :raises NotationError: if the row does not have the size of the board.
    """
    marks: list[Player | None] = []
    for part in re.findall(r"[XO]|[0-9]+", text):
        marks += [Player(part)] if part in "XO" else [None] * int(part)
    if len(marks) != BOARD_SIZE:
        raise NotationError(f"The row {text!r} does not have {BOARD_SIZE} cells.")
    return marks


def _check_reachable(board: Board) -> None:
    """
    Refuse a position that no game can give.

    :param board: the position.
    :raises NotationError: if a player has too many marks, or played after the end of the game.
    """
    marks = [board.get(row, column) for row in range(BOARD_SIZE) for column in range(BOARD_SIZE)]
    if marks.count(Player.X) - marks.count(Player.O) not in (0, 1):
        raise NotationError("The number of marks is wrong: X starts, and the players alternate.")
    last_player = board.next_player().opponent
    # The winning line of a game contains its last move, so only the last player can have one.
    if any(board.has_line(player) for player in Player if player is not last_player):
        raise NotationError("A player played after the end of the game.")
