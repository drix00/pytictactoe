#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Label that counts the results of the rounds, and shows them.

.. py:currentmodule:: pytictactoe.gui.score_label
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
from pytictactoe.engine import Player

# Globals and constants variables.


class ScoreLabel(QLabel):
    """Score of the two players, which is empty until the first call of ``reset``."""

    def __init__(self, parent: QWidget | None = None) -> None:
        """
        Create a label without players.

        :param parent: the parent widget, if any.
        """
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._names: dict[Player, str] = {}
        self._wins: dict[Player, int] = {}
        self._draws = 0

    def reset(self, names: dict[Player, str]) -> None:
        """
        Forget the results, and show a score of zero.

        :param names: the name of each player, in the order to show them.
        """
        self._names = names
        self._wins = dict.fromkeys(names, 0)
        self._draws = 0
        self._refresh()

    def add_result(self, winner: Player | None) -> None:
        """
        Count a finished round.

        :param winner: the player who won, or None for a draw.
        """
        if winner is None:
            self._draws += 1
        else:
            self._wins[winner] += 1
        self._refresh()

    def _refresh(self) -> None:
        """Show the current score."""
        wins = "   ".join(f"{name}: {self._wins[player]}" for player, name in self._names.items())
        self.setText(f"{wins}   Draws: {self._draws}")
