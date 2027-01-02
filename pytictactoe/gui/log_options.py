#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Options of the game log, which choose the information to show.

.. py:currentmodule:: pytictactoe.gui.log_options
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.

# Third party modules.
from qtpy.QtCore import QSettings, Signal
from qtpy.QtWidgets import QCheckBox, QHBoxLayout, QWidget

# Local modules.

# Project modules.

# Globals and constants variables.


class LogOptions(QWidget):
    """
    Check boxes for the moves, the prediction and the statistics.

    The widget emits ``changed`` after each change of an option, and saves the new value.
    """

    changed = Signal()

    def __init__(self, parent: QWidget | None = None, storage: QSettings | None = None) -> None:
        """
        Create the options with their saved values.

        :param parent: the parent widget, if any.
        :param storage: where the options are saved, or None to not save them.
        """
        super().__init__(parent)
        self.moves_box = self._create_box("&Moves", "log/moves", storage)
        self.prediction_box = self._create_box("&Prediction", "log/prediction", storage)
        self.statistics_box = self._create_box("S&tatistics", "log/statistics", storage)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        for box in (self.moves_box, self.prediction_box, self.statistics_box):
            layout.addWidget(box)

    def _create_box(self, title: str, key: str, storage: QSettings | None) -> QCheckBox:
        """
        Create an option with its saved value.

        :param title: text of the option, with its keyboard shortcut.
        :param key: name of the option in the storage.
        :param storage: where the option is saved, or None to not save it.
        :return: the check box, which is not checked by default.
        """
        box = QCheckBox(title, self)
        # A value read from the file is a text, and a damaged one must not check the box.
        box.setChecked(storage is not None and str(storage.value(key)).lower() == "true")

        def on_change(checked: bool) -> None:
            """
            Save the new value and report the change.

            :param checked: True if the information must be shown.
            """
            if storage is not None:
                storage.setValue(key, checked)
            self.changed.emit()

        # pylint does not see that the compiled Qt signals have a connect method.
        box.toggled.connect(on_change)  # pylint: disable=no-member
        return box
