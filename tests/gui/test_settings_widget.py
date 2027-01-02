#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the game settings.

.. py:currentmodule:: tests.gui.test_settings_widget
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from pathlib import Path

# Third party modules.
import pytest
from pytestqt.qtbot import QtBot
from qtpy.QtCore import QSettings

# Local modules.

# Project modules.
from pytictactoe.engine import Difficulty, Player
from pytictactoe.gui.settings_widget import SettingsWidget

# Globals and constants variables.


@pytest.fixture
def settings(qtbot: QtBot) -> SettingsWidget:
    """
    Create the widget.

    :param qtbot: pytest-qt fixture that closes the widget after the test.
    :return: the widget, with the default settings.
    """
    widget = SettingsWidget()
    qtbot.addWidget(widget)
    return widget


def test_two_players_by_default(settings: SettingsWidget) -> None:
    """There is no computer, so its settings cannot be changed."""
    assert settings.computer is None
    assert not settings.difficulty_box.isEnabled()
    assert not settings.mark_box.isEnabled()


def test_computer_takes_the_other_mark(settings: SettingsWidget) -> None:
    """The person plays X by default, and the computer has the mark that they do not use."""
    settings.opponent_box.setCurrentText("Computer")
    assert settings.difficulty_box.isEnabled()
    assert settings.mark_box.isEnabled()
    assert settings.computer is Player.O

    settings.mark_box.setCurrentText("O")
    assert settings.computer is Player.X

    settings.opponent_box.setCurrentText("Another player")
    assert settings.computer is None


def test_difficulty(settings: SettingsWidget) -> None:
    """All the difficulties of the engine can be chosen, and the first is the default."""
    assert settings.difficulty is Difficulty.EASY

    for difficulty in Difficulty:
        settings.difficulty_box.setCurrentText(difficulty.value)
        assert settings.difficulty is difficulty


def test_each_change_is_reported_once(qtbot: QtBot, settings: SettingsWidget) -> None:
    """
    The signal is emitted when a setting changes, not when the same value is chosen again.

    :param qtbot: pytest-qt fixture that waits for the signals.
    :param settings: the widget under test.
    """
    for box, text in [
        (settings.opponent_box, "Computer"),
        (settings.difficulty_box, "Hard"),
        (settings.mark_box, "O"),
    ]:
        with qtbot.waitSignal(settings.changed, timeout=1000):
            box.setCurrentText(text)
        with qtbot.assertNotEmitted(settings.changed):
            box.setCurrentText(text)


def test_choices_are_saved(qtbot: QtBot, tmp_path: Path) -> None:
    """
    A new widget starts with the choices of the previous one.

    :param qtbot: pytest-qt fixture that closes the widgets after the test.
    :param tmp_path: pytest fixture with a temporary folder, to not change the real settings.
    """
    path = str(tmp_path / "settings.ini")
    storage = QSettings(path, QSettings.Format.IniFormat)
    first = SettingsWidget(storage=storage)
    qtbot.addWidget(first)
    first.opponent_box.setCurrentText("Computer")
    first.difficulty_box.setCurrentText(Difficulty.MEDIUM_BLOCKS.value)
    first.mark_box.setCurrentText("O")
    storage.sync()

    saved = QSettings(path, QSettings.Format.IniFormat)
    second = SettingsWidget(storage=saved)
    qtbot.addWidget(second)

    assert second.computer is Player.X
    assert second.difficulty is Difficulty.MEDIUM_BLOCKS
    assert second.difficulty_box.isEnabled()
    # The name does not change if the text of the list is improved later.
    assert saved.value("game/difficulty") == "MEDIUM_BLOCKS"


def test_unknown_saved_values_are_ignored(qtbot: QtBot, tmp_path: Path) -> None:
    """
    A damaged file, or the one of another version, gives the default settings.

    :param qtbot: pytest-qt fixture that closes the widget after the test.
    :param tmp_path: pytest fixture with a temporary folder, to not change the real settings.
    """
    storage = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    for key in ("opponent", "difficulty", "mark"):
        storage.setValue(f"game/{key}", "unknown")

    widget = SettingsWidget(storage=storage)
    qtbot.addWidget(widget)

    assert widget.computer is None
    assert widget.difficulty is Difficulty.EASY
    assert widget.mark_box.currentText() == "X"
