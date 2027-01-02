#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Prediction of the result of a position, when both players play their best.

.. py:currentmodule:: pytictactoe.engine.solver
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from dataclasses import dataclass

# Third party modules.

# Local modules.

# Project modules.
from pytictactoe.engine.board import BOARD_SIZE, Board, Cell, Player

# Globals and constants variables.
type Marks = tuple[Player | None, ...]


@dataclass(frozen=True)
class Prediction:
    """
    End of a game in which both players play their best from a position.

    :param winner: the player who wins, or None for a draw.
    :param moves_left: the number of moves before the end, counting both players.
    """

    winner: Player | None
    moves_left: int

    def __str__(self) -> str:
        """
        Describe the end of the game.

        :return: a short text, such as ``X wins in 4 moves``.
        """
        if self.winner is None:
            return "draw"
        if self.moves_left == 0:
            return f"{self.winner.value} won"
        plural = "" if self.moves_left == 1 else "s"
        return f"{self.winner.value} wins in {self.moves_left} move{plural}"


class Solver:
    """
    Solve positions by playing all their possible continuations.

    The solved positions are remembered, so it is faster to use the same solver several times.
    """

    def __init__(self) -> None:
        """Create a solver that has not solved any position."""
        self._scores: dict[Marks, int] = {}

    def predict(self, board: Board) -> Prediction:
        """
        Predict the end of the game.

        :param board: the position, which is not changed. It can be the end of a game.
        :return: the winner and the number of moves left with perfect play.
        """
        score = self._score(board)
        empty_count = len(board.empty_cells())
        if score == 0:
            # A draw is only known when the board is full.
            return Prediction(None, empty_count)
        player = board.next_player()
        empty_count_at_end = abs(score) - 1
        return Prediction(player if score > 0 else player.opponent, empty_count - empty_count_at_end)

    def evaluate_moves(self, board: Board) -> dict[Cell, Prediction]:
        """
        Predict the end of the game after each possible move.

        :param board: the position, which is not changed.
        :return: the prediction after a move in each empty cell, row by row.
        :raises ValueError: if the game is over.
        """
        _check_in_progress(board)
        player = board.next_player()
        return {cell: self.predict(board.after(cell, player)) for cell in board.empty_cells()}

    def best_moves(self, board: Board) -> list[Cell]:
        """
        Find the best moves: the quickest wins, or else the draws, or else the latest losses.

        :param board: the position, which is not changed.
        :return: all the cells that are equally good, row by row.
        :raises ValueError: if the game is over.
        """
        _check_in_progress(board)
        player = board.next_player()
        score = self._score(board)
        return [cell for cell in board.empty_cells() if -self._score(board.after(cell, player)) == score]

    def is_mistake(self, board: Board, cell: Cell) -> bool:
        """
        Check if a move gives a worse result than the best one.

        :param board: the position before the move, which is not changed.
        :param cell: the cell of the move.
        :return: True if the predicted winner changes. A longer way to the same result is not a mistake.
        :raises ValueError: if the game is over, or if the cell is outside the board or occupied.
        """
        _check_in_progress(board)
        after = board.after(cell, board.next_player())
        return self.predict(after).winner is not self.predict(board).winner

    def _score(self, board: Board) -> int:
        """
        Score a position with the minimax algorithm.

        :param board: the position.
        :return: positive if the next player wins, negative if they lose and 0 for a draw. The value is
            larger when the game ends earlier, so that wins are quick and losses are late.
        """
        # The marks are enough for the key, because their number gives whose turn it is.
        marks = tuple(board.get(row, column) for row in range(BOARD_SIZE) for column in range(BOARD_SIZE))
        if marks not in self._scores:
            empty_cells = board.empty_cells()
            if board.winning_line() is not None:
                # Only the opponent can have completed a line, with the previous move.
                self._scores[marks] = -(len(empty_cells) + 1)
            else:
                player = board.next_player()
                self._scores[marks] = max(
                    (-self._score(board.after(cell, player)) for cell in empty_cells), default=0
                )
        return self._scores[marks]


def _check_in_progress(board: Board) -> None:
    """
    Refuse a position without possible move.

    :param board: the position.
    :raises ValueError: if the game is over.
    """
    if board.is_over():
        raise ValueError("The game is over.")
