#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Widget that shows the board and reports the clicks on its cells.

.. py:currentmodule:: pytictactoe.gui.board_widget
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.

# Third party modules.
from qtpy.QtCore import QEvent, QObject, Qt, Signal
from qtpy.QtGui import QFocusEvent
from qtpy.QtWidgets import QGridLayout, QPushButton, QSizePolicy, QWidget

# Local modules.

# Project modules.
from pytictactoe.engine import BOARD_SIZE, Cell, Line, Player

# Globals and constants variables.
CELL_SIZE = 100

CELL_STYLE = "font-size: 48px; font-weight: bold;"

# Both colors are set to stay readable with light and dark system themes.
HIGHLIGHT_STYLE = CELL_STYLE + " background-color: #2e7d32; color: white;"

# The focus comes back to the same cell after these, so the person has not pointed elsewhere.
TEMPORARY_FOCUS_REASONS = (Qt.FocusReason.ActiveWindowFocusReason, Qt.FocusReason.PopupFocusReason)


class BoardWidget(QWidget):
    """
    Grid of buttons, one for each cell.

    The widget does not know the rules: it emits ``cell_clicked`` with the row and the
    column of any clicked cell, and shows what it is told to show. It also emits
    ``pointed_cell_changed`` when the mouse or the keyboard reaches or leaves a cell.
    """

    cell_clicked = Signal(int, int)

    pointed_cell_changed = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        """
        Create an empty board.

        :param parent: the parent widget, if any.
        """
        super().__init__(parent)
        self._buttons: dict[Cell, QPushButton] = {}
        self._highlighted: frozenset[Cell] = frozenset()
        self._cell_under_mouse: Cell | None = None
        self._cell_from_keyboard: Cell | None = None
        self._keyboard_is_last = False
        layout = QGridLayout(self)
        for row in range(BOARD_SIZE):
            for column in range(BOARD_SIZE):
                button = self._create_button(row, column)
                self._buttons[row, column] = button
                layout.addWidget(button, row, column)
                self.set_mark(row, column, None)
        self.highlight(None)

    @property
    def pointed_cell(self) -> Cell | None:
        """
        The cell that the person points at.

        :return: the cell under the mouse or the one reached with the keyboard. If there are both, the
            one that was reached last. None if there is neither.
        """
        if self._keyboard_is_last:
            return self._cell_from_keyboard or self._cell_under_mouse
        return self._cell_under_mouse or self._cell_from_keyboard

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802  # pylint: disable=invalid-name
        """
        Follow the mouse and the keyboard over the buttons. The name of the method is the one of Qt.

        :param watched: the button that receives the event.
        :param event: the event.
        :return: False, because the button also has to process the event.
        """
        before = self.pointed_cell
        cell = next((cell for cell, button in self._buttons.items() if button is watched), None)
        match event.type():
            case QEvent.Type.Enter:
                self._cell_under_mouse = cell
                self._keyboard_is_last = False
            case QEvent.Type.Leave:
                self._cell_under_mouse = None
            case QEvent.Type.MouseButtonPress:
                # A click on the cell that already has the focus sends no focus event.
                self._cell_from_keyboard = None
            case _:
                if isinstance(event, QFocusEvent):
                    self._follow_focus(cell, event)
        if self.pointed_cell != before:
            self.pointed_cell_changed.emit()
        return False

    def button(self, row: int, column: int) -> QPushButton:
        """
        Get the button of a cell.

        :param row: row of the cell, from 0 to 2.
        :param column: column of the cell, from 0 to 2.
        :return: the button.
        """
        return self._buttons[row, column]

    def set_mark(self, row: int, column: int, player: Player | None) -> None:
        """
        Show the content of a cell.

        :param row: row of the cell, from 0 to 2.
        :param column: column of the cell, from 0 to 2.
        :param player: the player who marked the cell, or None if it is empty.
        """
        mark = "" if player is None else player.value
        button = self._buttons[row, column]
        button.setText(mark)
        # Screen readers have nothing to read on an empty button.
        button.setAccessibleName(f"Row {row + 1}, column {column + 1}: {mark or 'empty'}")

    def highlight(self, line: Line | None) -> None:
        """
        Highlight a line, and only this line.

        :param line: the cells to highlight, or None to remove the highlight.
        """
        self._highlighted = frozenset(line or ())
        for cell, button in self._buttons.items():
            button.setStyleSheet(HIGHLIGHT_STYLE if cell in self._highlighted else CELL_STYLE)

    def is_highlighted(self, row: int, column: int) -> bool:
        """
        Check if a cell is highlighted.

        :param row: row of the cell, from 0 to 2.
        :param column: column of the cell, from 0 to 2.
        :return: True if the cell is highlighted.
        """
        return (row, column) in self._highlighted

    def _follow_focus(self, cell: Cell | None, event: QFocusEvent) -> None:
        """
        Remember the cell that the keyboard has reached.

        :param cell: the cell that receives or loses the focus.
        :param event: the focus event.
        """
        reason = event.reason()
        if reason in TEMPORARY_FOCUS_REASONS:
            return
        # A click also gives the focus, which stays on the cell after the mouse has left.
        if event.gotFocus() and reason != Qt.FocusReason.MouseFocusReason:
            self._cell_from_keyboard = cell
            self._keyboard_is_last = True
        else:
            self._cell_from_keyboard = None

    def _create_button(self, row: int, column: int) -> QPushButton:
        """
        Create the button of a cell and connect its click.

        :param row: row of the cell, from 0 to 2.
        :param column: column of the cell, from 0 to 2.
        :return: the button.
        """
        button = QPushButton(self)
        button.setMinimumSize(CELL_SIZE, CELL_SIZE)
        button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        button.installEventFilter(self)
        # pylint does not see that the compiled Qt signals have a connect method.
        button.clicked.connect(lambda: self.cell_clicked.emit(row, column))  # pylint: disable=no-member
        return button
