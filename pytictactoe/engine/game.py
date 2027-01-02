#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Turns, move validation and result of a round.

.. py:currentmodule:: pytictactoe.engine.game
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from enum import Enum, auto

# Third party modules.

# Local modules.

# Project modules.
from pytictactoe.engine.board import Board, Cell, Line, Player

# Globals and constants variables.


class GameStatus(Enum):
    """State of a round."""

    IN_PROGRESS = auto()
    WON = auto()
    DRAW = auto()


class InvalidMoveError(ValueError):
    """A move that the rules do not allow."""


class Game:
    """One round of Tic-Tac-Toe, in which X plays first."""

    def __init__(self) -> None:
        """Start a round with an empty board."""
        self.reset()

    def reset(self) -> None:
        """Start a new round: empty the board and give the turn to X."""
        self._board = Board()
        self._current_player = Player.X
        self._moves: list[Cell] = []

    @property
    def current_player(self) -> Player:
        """
        The player whose turn it is.

        :return: the next player, or the player of the last move if the round is over.
        """
        return self._current_player

    @property
    def moves(self) -> tuple[Cell, ...]:
        """
        The moves of the round.

        :return: the cells played since the empty board, in order.
        """
        return tuple(self._moves)

    @property
    def status(self) -> GameStatus:
        """
        The state of the round.

        :return: whether the round is in progress, won or a draw.
        """
        # The line is checked first because the ninth mark can also win.
        if self.winning_line is not None:
            return GameStatus.WON
        if self._board.is_full():
            return GameStatus.DRAW
        return GameStatus.IN_PROGRESS

    @property
    def winning_line(self) -> Line | None:
        """
        The line that won the round.

        :return: the three cells of the line, or None if nobody has won.
        """
        return self._board.winning_line()

    @property
    def winner(self) -> Player | None:
        """
        The player who won the round.

        :return: the winner, or None if nobody has won.
        """
        line = self.winning_line
        return None if line is None else self._board.get(*line[0])

    @property
    def board(self) -> Board:
        """
        The current board.

        :return: a copy, so that marks can only be placed with :py:meth:`play`.
        """
        return self._board.copy()

    def mark_at(self, row: int, column: int) -> Player | None:
        """
        Get the mark in a cell.

        :param row: row of the cell, from 0 to 2.
        :param column: column of the cell, from 0 to 2.
        :return: the player who marked the cell, or None if it is empty.
        :raises ValueError: if the cell is outside the board.
        """
        return self._board.get(row, column)

    def play(self, row: int, column: int) -> None:
        """
        Place the mark of the current player, then give the turn to the opponent.

        :param row: row of the cell, from 0 to 2.
        :param column: column of the cell, from 0 to 2.
        :raises InvalidMoveError: if the round is over, or the cell is occupied or
            outside the board. The round is then unchanged.
        """
        if self.status is not GameStatus.IN_PROGRESS:
            raise InvalidMoveError("The round is over.")
        try:
            self._board.place(row, column, self._current_player)
        except ValueError as error:
            raise InvalidMoveError(str(error)) from error
        self._moves.append((row, column))
        if self.status is GameStatus.IN_PROGRESS:
            self._current_player = self._current_player.opponent
