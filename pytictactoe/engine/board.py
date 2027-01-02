#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Players and the board on which they place their marks.

.. py:currentmodule:: pytictactoe.engine.board
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from enum import Enum

# Third party modules.

# Local modules.

# Project modules.

# Globals and constants variables.
type Cell = tuple[int, int]

type Line = tuple[Cell, Cell, Cell]

BOARD_SIZE = 3

WINNING_LINES: tuple[Line, ...] = (
    ((0, 0), (0, 1), (0, 2)),
    ((1, 0), (1, 1), (1, 2)),
    ((2, 0), (2, 1), (2, 2)),
    ((0, 0), (1, 0), (2, 0)),
    ((0, 1), (1, 1), (2, 1)),
    ((0, 2), (1, 2), (2, 2)),
    ((0, 0), (1, 1), (2, 2)),
    ((0, 2), (1, 1), (2, 0)),
)


class Player(Enum):
    """A player, whose value is the mark they place."""

    X = "X"
    # It cannot be mistaken for a zero here, as it is the mark of the player.
    O = "O"  # noqa: E741

    @property
    def opponent(self) -> "Player":
        """
        The other player.

        :return: O for X, and X for O.
        """
        return Player.O if self is Player.X else Player.X


class Board:
    """A grid of 3 rows and 3 columns, numbered from 0 at the top left."""

    def __init__(self, marks: dict[Cell, Player] | None = None) -> None:
        """
        Create a board.

        :param marks: the marks already placed, which are copied, or None for an empty board.
        """
        self._marks: dict[Cell, Player] = dict(marks or {})

    def get(self, row: int, column: int) -> Player | None:
        """
        Get the mark in a cell.

        :param row: row of the cell, from 0 to 2.
        :param column: column of the cell, from 0 to 2.
        :return: the player who marked the cell, or None if it is empty.
        :raises ValueError: if the cell is outside the board.
        """
        self._check_cell(row, column)
        return self._marks.get((row, column))

    def place(self, row: int, column: int, player: Player) -> None:
        """
        Place a mark in an empty cell.

        :param row: row of the cell, from 0 to 2.
        :param column: column of the cell, from 0 to 2.
        :param player: the player whose mark is placed.
        :raises ValueError: if the cell is outside the board or occupied.
        """
        if self.get(row, column) is not None:
            raise ValueError(f"Cell ({row}, {column}) is already occupied.")
        self._marks[row, column] = player

    def empty_cells(self) -> list[Cell]:
        """
        List the cells without a mark.

        :return: the cells, row by row.
        """
        return [
            (row, column)
            for row in range(BOARD_SIZE)
            for column in range(BOARD_SIZE)
            if (row, column) not in self._marks
        ]

    def next_player(self) -> Player:
        """
        Find whose turn it is from the number of marks.

        :return: the next player, supposing that X started and that the players alternated.
        """
        players = list(self._marks.values())
        return Player.X if players.count(Player.X) == players.count(Player.O) else Player.O

    def has_line(self, player: Player) -> bool:
        """
        Check if a player filled a line.

        :param player: the player.
        :return: True if at least one line has only marks of this player.
        """
        return any(all(self._marks.get(cell) is player for cell in line) for line in WINNING_LINES)

    def copy(self) -> "Board":
        """
        Copy the board.

        :return: a board with the same marks, which can change without changing this one.
        """
        return Board(self._marks)

    def winner(self) -> Player | None:
        """
        Find the player who filled a line.

        :return: the winner, or None if there is no winning line.
        """
        line = self.winning_line()
        return None if line is None else self._marks[line[0]]

    def after(self, cell: Cell, player: Player) -> "Board":
        """
        Get the board after a move, without changing this one.

        :param cell: the empty cell to play.
        :param player: the player who plays.
        :return: a new board with the move.
        :raises ValueError: if the cell is outside the board or occupied.
        """
        board = self.copy()
        board.place(*cell, player)
        return board

    def is_over(self) -> bool:
        """
        Check if nobody can play anymore.

        :return: True if there is a winning line or no empty cell.
        """
        return self.is_full() or self.winning_line() is not None

    def is_full(self) -> bool:
        """
        Check if all the cells are marked.

        :return: True if there is no empty cell.
        """
        return len(self._marks) == BOARD_SIZE**2

    def winning_line(self) -> Line | None:
        """
        Find a line filled by one player.

        :return: the three cells of the line, or None if there is no such line.
        """
        for line in WINNING_LINES:
            marks = {self._marks.get(cell) for cell in line}
            if len(marks) == 1 and None not in marks:
                return line
        return None

    @staticmethod
    def _check_cell(row: int, column: int) -> None:
        """
        Refuse a cell that is not on the board.

        :param row: row of the cell.
        :param column: column of the cell.
        :raises ValueError: if the cell is outside the board.
        """
        if not (0 <= row < BOARD_SIZE and 0 <= column < BOARD_SIZE):
            raise ValueError(f"Cell ({row}, {column}) is outside the board.")
