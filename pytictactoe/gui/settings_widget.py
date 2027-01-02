#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Widget to choose the opponent.

.. py:currentmodule:: pytictactoe.gui.settings_widget
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.

# Third party modules.
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QComboBox, QHBoxLayout, QLabel, QWidget

# Local modules.

# Project modules.
from pytictactoe.engine import Difficulty, Player

# Globals and constants variables.


class SettingsWidget(QWidget):
    """
    Choice of the opponent, and of the difficulty and the mark of the person against the computer.

    The widget emits ``changed`` after each change of a setting.
    """

    changed = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        """
        Create the settings for two players.

        :param parent: the parent widget, if any.
        """
        super().__init__(parent)
        layout = QHBoxLayout(self)
        self.opponent_box = self._add_box(layout, "&Opponent:", {"Another player": False, "Computer": True})
        self.difficulty_box = self._add_box(layout, "&Difficulty:", {item.value: item for item in Difficulty})
        self.mark_box = self._add_box(layout, "&You play:", {player.value: player for player in Player})
        self._enable_boxes()

    @property
    def computer(self) -> Player | None:
        """
        The player controlled by the computer.

        :return: the mark of the computer, or None if there are two persons.
        """
        return self.mark_box.currentData().opponent if self.opponent_box.currentData() else None

    @property
    def difficulty(self) -> Difficulty:
        """
        The difficulty of the computer.

        :return: the chosen difficulty, which has no effect with two persons.
        """
        # Qt does not know the type of the data of a box.
        difficulty: Difficulty = self.difficulty_box.currentData()
        return difficulty

    def _add_box(self, layout: QHBoxLayout, title: str, items: dict[str, object]) -> QComboBox:
        """
        Add a setting to the widget.

        :param layout: the layout that receives the setting.
        :param title: text of the label, with its keyboard shortcut.
        :param items: the text and the value of each choice. The first is the default.
        :return: the box that contains the choices.
        """
        box = QComboBox(self)
        for text, value in items.items():
            box.addItem(text, value)
        # Connected after the items are added, because the first one changes the index.
        # pylint does not see that the compiled Qt signals have a connect method.
        box.currentIndexChanged.connect(self._on_change)  # pylint: disable=no-member
        label = QLabel(title, self)
        label.setBuddy(box)
        layout.addWidget(label)
        layout.addWidget(box, stretch=1)
        return box

    def _on_change(self) -> None:
        """Update the boxes, then report the change."""
        self._enable_boxes()
        self.changed.emit()

    def _enable_boxes(self) -> None:
        """Disable the settings that have no effect with two persons."""
        for box in (self.difficulty_box, self.mark_box):
            box.setEnabled(self.computer is not None)
