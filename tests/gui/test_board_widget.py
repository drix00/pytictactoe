#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests for the :py:mod:`pytictactoe.gui.board_widget` module.

.. py:currentmodule:: tests.gui.test_board_widget
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""


# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.

# Third party modules.
import pytest
from pytestqt.qtbot import QtBot
from qtpy.QtCore import QEvent, QPointF, Qt
from qtpy.QtGui import QEnterEvent, QFocusEvent
from qtpy.QtWidgets import QApplication

# Local modules.

# Project modules.
from pytictactoe.engine import Cell, Line, Player
from pytictactoe.gui.board_widget import BoardWidget

# Globals and constants variables.
ALL_CELLS = [(row, column) for row in range(3) for column in range(3)]


@pytest.fixture(name="board")
def fixture_board(qtbot: QtBot) -> BoardWidget:
    """
    Create an empty board.

    :param qtbot: pytest-qt fixture that closes the widget after the test.
    :return: the widget.
    """
    widget = BoardWidget()
    qtbot.addWidget(widget)
    return widget


def highlighted(board: BoardWidget) -> list[Cell]:
    """
    Find the highlighted cells, and check that they look different from the others.

    :param board: the widget to read.
    :return: the cells, row by row.
    """
    cells = [cell for cell in ALL_CELLS if board.is_highlighted(*cell)]
    assert cells == [cell for cell in ALL_CELLS if "background-color" in board.button(*cell).styleSheet()]
    return cells


def test_new_board_is_empty(board: BoardWidget) -> None:
    """There is no mark and no highlighted cell."""
    assert all(board.button(*cell).text() == "" for cell in ALL_CELLS)
    assert not highlighted(board)


def test_click_reports_the_cell(qtbot: QtBot, board: BoardWidget) -> None:
    """
    Each cell reports its own row and column, and the widget does not place a mark by itself.

    :param qtbot: pytest-qt fixture that sends the clicks.
    :param board: the widget under test.
    """
    clicked: list[Cell] = []
    board.cell_clicked.connect(lambda row, column: clicked.append((row, column)))

    for cell in ALL_CELLS:
        qtbot.mouseClick(board.button(*cell), Qt.MouseButton.LeftButton)

    assert clicked == ALL_CELLS
    assert all(board.button(*cell).text() == "" for cell in ALL_CELLS)


def test_mark_is_shown_in_its_cell_only(board: BoardWidget) -> None:
    """A mark can be placed and removed without changing the other cells."""
    board.set_mark(0, 2, Player.X)
    board.set_mark(1, 0, Player.O)
    assert {cell: board.button(*cell).text() for cell in ALL_CELLS if board.button(*cell).text()} == {
        (0, 2): "X", (1, 0): "O",
    }

    board.set_mark(0, 2, None)
    assert [cell for cell in ALL_CELLS if board.button(*cell).text()] == [(1, 0)]


def test_text_for_screen_readers(board: BoardWidget) -> None:
    """The rows and columns are counted from 1, and the text follows the mark."""
    assert board.button(0, 1).accessibleName() == "Row 1, column 2: empty"

    board.set_mark(0, 1, Player.X)
    board.set_mark(2, 0, Player.O)
    assert board.button(0, 1).accessibleName() == "Row 1, column 2: X"
    assert board.button(2, 0).accessibleName() == "Row 3, column 1: O"

    board.set_mark(0, 1, None)
    assert board.button(0, 1).accessibleName() == "Row 1, column 2: empty"


def test_only_the_last_line_is_highlighted(board: BoardWidget) -> None:
    """A new line replaces the previous one, and None removes the highlight."""
    row: Line = ((0, 0), (0, 1), (0, 2))
    diagonal: Line = ((0, 0), (1, 1), (2, 2))

    board.highlight(row)
    assert highlighted(board) == list(row)

    board.highlight(diagonal)
    assert highlighted(board) == list(diagonal)

    board.highlight(None)
    assert not highlighted(board)


def test_pointed_cell(qtbot: QtBot) -> None:
    """
    The cell under the mouse is reported, or else the one that the keyboard has reached.

    :param qtbot: pytest-qt fixture that closes the widget after the test.
    """
    # The widget is not shown, so that the real mouse has no effect.
    board = BoardWidget()
    qtbot.addWidget(board)
    found: list[Cell | None] = []
    board.pointed_cell_changed.connect(lambda: found.append(board.pointed_cell))
    assert board.pointed_cell is None

    QApplication.sendEvent(board.button(0, 1), QFocusEvent(QEvent.Type.FocusIn))
    QApplication.sendEvent(board.button(2, 0), QEnterEvent(QPointF(), QPointF(), QPointF()))
    QApplication.sendEvent(board.button(2, 0), QEvent(QEvent.Type.Leave))
    QApplication.sendEvent(board.button(0, 1), QFocusEvent(QEvent.Type.FocusOut))

    assert found == [(0, 1), (2, 0), (0, 1), None]
