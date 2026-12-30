#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
.. py:currentmodule:: tests.gui.test_main_window
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>

Tests of the main window, played with mouse clicks.
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.

# Third party modules.
import pytest
from pytestqt.qtbot import QtBot
from qtpy.QtCore import Qt

# Local modules.

# Project modules.
from pytictactoe.gui.main_window import MainWindow

# Globals and constants variables.
Moves = list[tuple[int, int]]

X_WINS: Moves = [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2)]

O_WINS: Moves = [(0, 0), (1, 0), (0, 1), (1, 1), (2, 2), (1, 2)]

DRAW: Moves = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 0), (1, 2), (2, 1), (2, 0), (2, 2)]


@pytest.fixture
def window(qtbot: QtBot) -> MainWindow:
    """
    Create a visible main window.

    :param qtbot: pytest-qt fixture that closes the window after the test.
    :return: the window, with a new round.
    """
    main_window = MainWindow()
    qtbot.addWidget(main_window)
    main_window.show()
    return main_window


def click(qtbot: QtBot, window: MainWindow, moves: Moves) -> None:
    """
    Click on cells.

    :param qtbot: pytest-qt fixture that sends the clicks.
    :param window: the window to click on.
    :param moves: cells to click, in order.
    """
    for row, column in moves:
        qtbot.mouseClick(window.board.button(row, column), Qt.MouseButton.LeftButton)


def marks(window: MainWindow) -> str:
    """
    Read the marks shown on the board.

    :param window: the window to read.
    :return: nine characters, row by row, with a dot for each empty cell.
    """
    return "".join(
        window.board.button(row, column).text() or "." for row in range(3) for column in range(3)
    )


def highlighted(window: MainWindow) -> Moves:
    """
    Find the highlighted cells.

    :param window: the window to read.
    :return: the cells, row by row.
    """
    return [
        (row, column)
        for row in range(3)
        for column in range(3)
        if window.board.is_highlighted(row, column)
    ]


def test_new_window(window: MainWindow) -> None:
    """The window opens on an empty board with X to play and no score."""
    assert marks(window) == "........."
    assert window.status_label.text() == "X to play"
    assert window.score_label.text() == "X: 0   O: 0   Draws: 0"
    assert highlighted(window) == []


def test_clicks_alternate_marks(qtbot: QtBot, window: MainWindow) -> None:
    """The marks appear where the players click, and the status names the next player."""
    click(qtbot, window, [(0, 2)])
    assert marks(window) == "..X......"
    assert window.status_label.text() == "O to play"

    click(qtbot, window, [(2, 0)])
    assert marks(window) == "..X...O.."
    assert window.status_label.text() == "X to play"


def test_click_on_occupied_cell_is_ignored(qtbot: QtBot, window: MainWindow) -> None:
    """The mark and the turn do not change."""
    click(qtbot, window, [(1, 1), (1, 1)])

    assert marks(window) == "....X...."
    assert window.status_label.text() == "O to play"


@pytest.mark.parametrize(
    ("moves", "status", "score", "line"),
    [
        (X_WINS, "X wins!", "X: 1   O: 0   Draws: 0", [(0, 0), (0, 1), (0, 2)]),
        (O_WINS, "O wins!", "X: 0   O: 1   Draws: 0", [(1, 0), (1, 1), (1, 2)]),
        (DRAW, "Draw!", "X: 0   O: 0   Draws: 1", []),
    ],
)
def test_end_of_round(
    qtbot: QtBot, window: MainWindow, moves: Moves, status: str, score: str, line: Moves
) -> None:
    """
    The result, the score and the winning line are shown.

    :param qtbot: pytest-qt fixture that sends the clicks.
    :param window: the window under test.
    :param moves: cells that end the round.
    :param status: the expected status text.
    :param score: the expected score text.
    :param line: the expected highlighted cells.
    """
    click(qtbot, window, moves)

    assert window.status_label.text() == status
    assert window.score_label.text() == score
    assert highlighted(window) == line


def test_clicks_after_the_end_are_ignored(qtbot: QtBot, window: MainWindow) -> None:
    """A finished round does not change and is counted only once."""
    click(qtbot, window, X_WINS)
    before = marks(window)

    click(qtbot, window, [(2, 2), (0, 0)])

    assert marks(window) == before
    assert window.score_label.text() == "X: 1   O: 0   Draws: 0"


def test_new_game_keeps_the_score(qtbot: QtBot, window: MainWindow) -> None:
    """New Game clears the board and the highlight, and the score adds up over rounds."""
    click(qtbot, window, X_WINS)
    qtbot.mouseClick(window.new_game_button, Qt.MouseButton.LeftButton)

    assert marks(window) == "........."
    assert highlighted(window) == []
    assert window.status_label.text() == "X to play"
    assert window.score_label.text() == "X: 1   O: 0   Draws: 0"

    click(qtbot, window, DRAW)
    assert window.score_label.text() == "X: 1   O: 0   Draws: 1"


def test_new_game_during_a_round_does_not_count(qtbot: QtBot, window: MainWindow) -> None:
    """An abandoned round is not a win, a loss or a draw."""
    click(qtbot, window, [(0, 0)])
    qtbot.mouseClick(window.new_game_button, Qt.MouseButton.LeftButton)

    assert marks(window) == "........."
    assert window.status_label.text() == "X to play"
    assert window.score_label.text() == "X: 0   O: 0   Draws: 0"
