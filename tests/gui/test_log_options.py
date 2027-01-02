#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the options of the game log.

.. py:currentmodule:: tests.gui.test_log_options
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from pathlib import Path

# Third party modules.
from pytestqt.qtbot import QtBot
from qtpy.QtCore import QSettings

# Local modules.

# Project modules.
from pytictactoe.gui.log_options import LogOptions

# Globals and constants variables.


def test_change_is_reported(qtbot: QtBot) -> None:
    """
    Each change of an option is reported once.

    :param qtbot: pytest-qt fixture that waits for the signal.
    """
    options = LogOptions()
    qtbot.addWidget(options)

    for box in (options.moves_box, options.prediction_box, options.statistics_box):
        assert not box.isChecked()
        with qtbot.waitSignal(options.changed, timeout=1000):
            box.setChecked(True)


def test_choices_are_saved(qtbot: QtBot, tmp_path: Path) -> None:
    """
    A new window shows the same information as the previous one.

    :param qtbot: pytest-qt fixture that closes the options after the test.
    :param tmp_path: pytest fixture with a temporary folder, to not change the real settings.
    """
    path = str(tmp_path / "settings.ini")
    storage = QSettings(path, QSettings.Format.IniFormat)
    first = LogOptions(storage=storage)
    qtbot.addWidget(first)
    first.moves_box.setChecked(True)
    first.statistics_box.setChecked(True)
    first.prediction_box.setChecked(True)
    first.prediction_box.setChecked(False)
    storage.sync()

    second = LogOptions(storage=QSettings(path, QSettings.Format.IniFormat))
    qtbot.addWidget(second)

    assert second.moves_box.isChecked()
    assert second.statistics_box.isChecked()
    assert not second.prediction_box.isChecked()


def test_unknown_saved_values_are_ignored(qtbot: QtBot, tmp_path: Path) -> None:
    """
    A damaged file hides the information, as by default.

    :param qtbot: pytest-qt fixture that closes the options after the test.
    :param tmp_path: pytest fixture with a temporary folder, to not change the real settings.
    """
    storage = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    for key in ("moves", "prediction", "statistics"):
        storage.setValue(f"log/{key}", "unknown")

    options = LogOptions(storage=storage)
    qtbot.addWidget(options)

    assert not options.moves_box.isChecked()
    assert not options.prediction_box.isChecked()
    assert not options.statistics_box.isChecked()
