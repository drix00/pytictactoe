#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Label with the statistics of the cell that the person points at.

.. py:currentmodule:: pytictactoe.gui.statistics_label
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.

# Third party modules.
from qtpy.QtCore import Qt
from qtpy.QtWidgets import QLabel, QWidget

# Local modules.

# Project modules.
from pytictactoe.engine import Board, Cell, GameCounter, Player, Solver, format_cell

# Globals and constants variables.
# All the texts have two lines, so that the board does not move when the text changes.
HELP_TEXT = "Point at an empty cell to see its statistics.\n"

EMPTY_TEXT = "\n"


class StatisticsLabel(QLabel):
    """Result of a move with perfect play, and share of the possible games that each player wins after it."""

    def __init__(self, solver: Solver, parent: QWidget | None = None) -> None:
        """
        Create a label without cell.

        :param solver: used to predict the result.
        :param parent: the parent widget, if any.
        """
        super().__init__(HELP_TEXT, parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._solver = solver
        # The same counter is used for all the rounds, because it remembers the positions.
        self._counter = GameCounter()

    def show_cell(self, board: Board, cell: Cell | None) -> None:
        """
        Show the statistics of the next move.

        :param board: the position before the move.
        :param cell: the cell of the move, or None if the person does not point at a cell.
        """
        if board.is_over():
            self.setText(EMPTY_TEXT)
        elif cell is None or board.get(*cell) is not None:
            self.setText(HELP_TEXT)
        else:
            self.setText(self._describe(board, cell))

    def _describe(self, board: Board, cell: Cell) -> str:
        """
        Describe a move.

        :param board: the position before the move.
        :param cell: the empty cell of the move.
        :return: the result with perfect play, then the share of the games for each result.
        """
        player = board.next_player()
        after = board.after(cell, player)
        if after.winner() is None:
            result = f"{self._solver.predict(after)} with perfect play"
        else:
            result = f"{player.value} wins with this move"
        shares = self._counter.shares(after)
        games = "   ".join((
            f"X wins {float(shares[Player.X]):.1%}",
            f"O wins {float(shares[Player.O]):.1%}",
            f"draw {float(shares[None]):.1%}",
        ))
        return f"{format_cell(cell)}: {result}\nPossible games: {games}"
