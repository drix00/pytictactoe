#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the label with the statistics of a cell.

.. py:currentmodule:: tests.gui.test_statistics_label
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.

# Third party modules.
import pytest
from pytestqt.qtbot import QtBot

# Local modules.

# Project modules.
from pytictactoe.engine import Solver, parse_cell, parse_position
from pytictactoe.gui.statistics_label import StatisticsLabel

# Globals and constants variables.
HELP = "Point at an empty cell to see its statistics.\n"


@pytest.mark.parametrize(
    ("position", "cell", "text"),
    [
        (
            "3/3/3 X", "b1",
            "b1: draw with perfect play\nPossible games: X wins 60.5%   O wins 21.7%   draw 17.8%",
        ),
        (
            "XX1/OO1/XOX O", "c0",
            "c0: draw with perfect play\nPossible games: X wins 0.0%   O wins 0.0%   draw 100.0%",
        ),
        (
            "XO1/3/3 X", "b1",
            "b1: X wins in 4 moves with perfect play\nPossible games: X wins 67.0%   O wins 10.1%   draw 22.8%",
        ),
        ("XX1/OO1/3 X", "c0", "c0: X wins with this move\nPossible games: X wins 100.0%   O wins 0.0%   draw 0.0%"),
        # There is nothing to say about an occupied cell, or when no cell is pointed at.
        ("XO1/3/3 X", "a0", HELP),
        ("XO1/3/3 X", None, HELP),
        # After the end, the second line is kept empty so that the board does not move.
        ("XXX/OO1/3 O", "c2", "\n"),
    ],
)
def test_text(qtbot: QtBot, position: str, cell: str | None, text: str) -> None:
    """
    The label gives the result with perfect play, and the share of the possible games.

    :param qtbot: pytest-qt fixture that closes the label after the test.
    :param position: the notation of the position before the move.
    :param cell: the cell that the person points at, if any.
    :param text: the expected text.
    """
    label = StatisticsLabel(Solver())
    qtbot.addWidget(label)

    label.show_cell(parse_position(position), None if cell is None else parse_cell(cell))

    assert label.text() == text
