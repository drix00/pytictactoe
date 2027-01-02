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
from enum import Enum

# Third party modules.
from qtpy.QtCore import QSettings, Signal
from qtpy.QtWidgets import QComboBox, QHBoxLayout, QLabel, QWidget

# Local modules.

# Project modules.
from pytictactoe.engine import Difficulty, Player

# Globals and constants variables.


class Opponent(Enum):
    """Who plays against the person, whose value is the text to show."""

    PERSON = "Another player"
    COMPUTER = "Computer"


class SettingsWidget(QWidget):
    """
    Choice of the opponent, and of the difficulty and the mark of the person against the computer.

    The widget emits ``changed`` after each change of a setting, and saves the new value.
    """

    changed = Signal()

    def __init__(self, parent: QWidget | None = None, storage: QSettings | None = None) -> None:
        """
        Create the settings with the saved values, or for two players if there are none.

        :param parent: the parent widget, if any.
        :param storage: where the values are saved, or None to not save them.
        """
        super().__init__(parent)
        self._storage = storage
        layout = QHBoxLayout(self)
        self.opponent_box = self._add_box(layout, "&Opponent:", "game/opponent", Opponent)
        self.difficulty_box = self._add_box(layout, "&Difficulty:", "game/difficulty", Difficulty)
        self.mark_box = self._add_box(layout, "&You play:", "game/mark", Player)
        self._enable_boxes()

    @property
    def computer(self) -> Player | None:
        """
        The player controlled by the computer.

        :return: the mark of the computer, or None if there are two persons.
        """
        # Qt does not know the type of the data of a box.
        person: Player = self.mark_box.currentData()
        return person.opponent if self.opponent_box.currentData() is Opponent.COMPUTER else None

    @property
    def difficulty(self) -> Difficulty:
        """
        The difficulty of the computer.

        :return: the chosen difficulty, which has no effect with two persons.
        """
        # Qt does not know the type of the data of a box.
        difficulty: Difficulty = self.difficulty_box.currentData()
        return difficulty

    def _add_box(self, layout: QHBoxLayout, title: str, key: str, choices: type[Enum]) -> QComboBox:
        """
        Add a setting to the widget.

        :param layout: the layout that receives the setting.
        :param title: text of the label, with its keyboard shortcut.
        :param key: name of the setting in the storage.
        :param choices: the choices, whose values are the texts to show. The first is the default.
        :return: the box that contains the choices.
        """
        box = QComboBox(self)
        saved_name = None if self._storage is None else self._storage.value(key)
        for choice in choices:
            box.addItem(choice.value, choice)
            if choice.name == saved_name:
                box.setCurrentIndex(box.count() - 1)
        # Connected at the end, because the lines above also change the index.
        # pylint does not see that the compiled Qt signals have a connect method.
        box.currentIndexChanged.connect(lambda: self._on_change(key, box))  # pylint: disable=no-member
        label = QLabel(title, self)
        label.setBuddy(box)
        layout.addWidget(label)
        layout.addWidget(box, stretch=1)
        return box

    def _on_change(self, key: str, box: QComboBox) -> None:
        """
        Save the new value, update the boxes, then report the change.

        :param key: name of the setting in the storage.
        :param box: the box that changed.
        """
        if self._storage is not None:
            # The name is saved, not the text, which can change in another version.
            self._storage.setValue(key, box.currentData().name)
        self._enable_boxes()
        self.changed.emit()

    def _enable_boxes(self) -> None:
        """Disable the settings that have no effect with two persons."""
        for box in (self.difficulty_box, self.mark_box):
            box.setEnabled(self.computer is not None)
