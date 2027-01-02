#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the score.

.. py:currentmodule:: tests.gui.test_score_label
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.

# Third party modules.
from pytestqt.qtbot import QtBot

# Local modules.

# Project modules.
from pytictactoe.engine import Player
from pytictactoe.gui.score_label import ScoreLabel

# Globals and constants variables.


def test_results_are_counted(qtbot: QtBot) -> None:
    """
    Each win and each draw is added to the score, in the order of the names.

    :param qtbot: pytest-qt fixture that closes the widget after the test.
    """
    label = ScoreLabel()
    qtbot.addWidget(label)
    label.reset({Player.O: "You", Player.X: "Computer"})
    assert label.text() == "You: 0   Computer: 0   Draws: 0"

    for winner in (Player.X, None, Player.O, Player.X):
        label.add_result(winner)

    assert label.text() == "You: 1   Computer: 2   Draws: 1"


def test_reset_forgets_the_results(qtbot: QtBot) -> None:
    """
    The score starts again from zero, with the new names.

    :param qtbot: pytest-qt fixture that closes the widget after the test.
    """
    label = ScoreLabel()
    qtbot.addWidget(label)
    label.reset({Player.O: "You", Player.X: "Computer"})
    label.add_result(Player.O)
    label.add_result(None)

    label.reset({Player.X: "X", Player.O: "O"})

    assert label.text() == "X: 0   O: 0   Draws: 0"
