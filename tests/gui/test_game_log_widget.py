#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the widget that shows and saves the log of the game.

.. py:currentmodule:: tests.gui.test_game_log_widget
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
from qtpy.QtCore import QSettings, Qt
from qtpy.QtWidgets import QApplication, QFileDialog, QMessageBox

# Local modules.

# Project modules.
from pytictactoe.engine import GameLog, parse_log
from pytictactoe.gui.game_log_widget import GameLogWidget

# Globals and constants variables.
LOG = parse_log('[X "You"]\n[O "Computer, Easy"]\n\n1. a0 b0 2. b1 *')


class FakeClipboard:
    """Replacement of the clipboard, to not erase the one of the person who runs the tests."""

    def __init__(self) -> None:
        """Create an empty clipboard."""
        self.text = ""

    def setText(self, text: str) -> None:  # noqa: N802  # pylint: disable=invalid-name
        """
        Keep a text. The name is the one of Qt.

        :param text: the copied text.
        """
        self.text = text


@pytest.fixture(name="widget")
def fixture_widget(qtbot: QtBot) -> GameLogWidget:
    """
    Create a visible widget with a game in progress.

    :param qtbot: pytest-qt fixture that closes the widget after the test.
    :return: the widget.
    """
    widget = GameLogWidget()
    qtbot.addWidget(widget)
    widget.show()
    widget.show_log(LOG)
    return widget


def test_hidden_by_default(widget: GameLogWidget) -> None:
    """The prediction gives hints, so nothing is shown before the person asks for it."""
    assert not widget.moves_box.isChecked()
    assert not widget.prediction_box.isChecked()
    assert not widget.label.isVisible()


def test_moves(widget: GameLogWidget) -> None:
    """The moves alone do not reveal the mistakes."""
    widget.moves_box.setChecked(True)
    assert widget.label.isVisible()
    assert widget.label.text() == "1. a0 b0 2. b1 *"

    widget.show_log(parse_log("1. c2 *"))
    assert widget.label.text() == "1. c2 *"

    widget.moves_box.setChecked(False)
    assert not widget.label.isVisible()


def test_prediction(widget: GameLogWidget) -> None:
    """The prediction is the result with perfect play, and the mistakes are marked with it."""
    widget.prediction_box.setChecked(True)
    assert widget.label.text() == "With perfect play: X wins in 4 moves"

    widget.moves_box.setChecked(True)
    assert widget.label.text() == "1. a0 b0? 2. b1 *\nWith perfect play: X wins in 4 moves"


def test_prediction_at_the_end(widget: GameLogWidget) -> None:
    """Nothing is left to predict after the last move."""
    widget.prediction_box.setChecked(True)

    widget.show_log(parse_log("1. a0 b0 2. b1 c2 3. a2 a1 4. c0# 1-0"))

    assert widget.label.text() == "Result: X won"


def test_buttons_need_a_move(widget: GameLogWidget) -> None:
    """There is nothing to copy or save before the first move."""
    assert widget.copy_button.isEnabled()
    assert widget.save_button.isEnabled()

    widget.show_log(GameLog(()))

    assert not widget.copy_button.isEnabled()
    assert not widget.save_button.isEnabled()


@pytest.mark.parametrize(("prediction", "reply"), [(False, "b0"), (True, "b0?")])
def test_copy(
    qtbot: QtBot, monkeypatch: pytest.MonkeyPatch, widget: GameLogWidget, prediction: bool, reply: str
) -> None:
    """
    The copied log has the players, and the mistakes only if the prediction is shown.

    :param qtbot: pytest-qt fixture that sends the click.
    :param monkeypatch: pytest fixture that replaces the clipboard.
    :param widget: the widget under test.
    :param prediction: True if the prediction is shown.
    :param reply: the expected notation of the second move, which is a mistake.
    """
    clipboard = FakeClipboard()
    monkeypatch.setattr(QApplication, "clipboard", lambda: clipboard)
    widget.prediction_box.setChecked(prediction)

    qtbot.mouseClick(widget.copy_button, Qt.MouseButton.LeftButton)

    assert clipboard.text == f'[X "You"]\n[O "Computer, Easy"]\n[Result "*"]\n\n1. a0 {reply} 2. b1 *\n'


def test_save(qtbot: QtBot, monkeypatch: pytest.MonkeyPatch, widget: GameLogWidget, tmp_path: Path) -> None:
    """
    The saved file gives the same game when it is read.

    :param qtbot: pytest-qt fixture that sends the click.
    :param monkeypatch: pytest fixture that replaces the dialog, which would wait for an answer.
    :param widget: the widget under test.
    :param tmp_path: pytest fixture with a temporary folder.
    """
    path = tmp_path / "game.txt"
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *_args: (str(path), ""))

    qtbot.mouseClick(widget.save_button, Qt.MouseButton.LeftButton)

    assert parse_log(path.read_text(encoding="utf-8")) == LOG


def test_cancelled_save(
    qtbot: QtBot, monkeypatch: pytest.MonkeyPatch, widget: GameLogWidget, tmp_path: Path
) -> None:
    """
    No file is created if the person closes the dialog.

    :param qtbot: pytest-qt fixture that sends the click.
    :param monkeypatch: pytest fixture that replaces the dialog and the current folder.
    :param widget: the widget under test.
    :param tmp_path: pytest fixture with a temporary folder.
    """
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *_args: ("", ""))

    qtbot.mouseClick(widget.save_button, Qt.MouseButton.LeftButton)

    assert not list(tmp_path.iterdir())


def test_failed_save(
    qtbot: QtBot, monkeypatch: pytest.MonkeyPatch, widget: GameLogWidget, tmp_path: Path
) -> None:
    """
    The person is told that the file could not be written.

    :param qtbot: pytest-qt fixture that sends the click.
    :param monkeypatch: pytest fixture that replaces the dialogs.
    :param widget: the widget under test.
    :param tmp_path: pytest fixture with a temporary folder, which cannot be written as a file.
    """
    messages: list[str] = []
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *_args: (str(tmp_path), ""))
    monkeypatch.setattr(QMessageBox, "warning", lambda _parent, _title, text: messages.append(text))

    qtbot.mouseClick(widget.save_button, Qt.MouseButton.LeftButton)

    assert len(messages) == 1
    assert "could not be saved" in messages[0]


def test_choices_are_saved(qtbot: QtBot, tmp_path: Path) -> None:
    """
    A new widget shows the same information as the previous one.

    :param qtbot: pytest-qt fixture that closes the widgets after the test.
    :param tmp_path: pytest fixture with a temporary folder, to not change the real settings.
    """
    path = str(tmp_path / "settings.ini")
    storage = QSettings(path, QSettings.Format.IniFormat)
    first = GameLogWidget(storage=storage)
    qtbot.addWidget(first)
    first.moves_box.setChecked(True)
    first.prediction_box.setChecked(True)
    first.prediction_box.setChecked(False)
    storage.sync()

    second = GameLogWidget(storage=QSettings(path, QSettings.Format.IniFormat))
    qtbot.addWidget(second)

    assert second.moves_box.isChecked()
    assert not second.prediction_box.isChecked()


def test_unknown_saved_values_are_ignored(qtbot: QtBot, tmp_path: Path) -> None:
    """
    A damaged file hides the information, as by default.

    :param qtbot: pytest-qt fixture that closes the widget after the test.
    :param tmp_path: pytest fixture with a temporary folder, to not change the real settings.
    """
    storage = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    for key in ("moves", "prediction"):
        storage.setValue(f"log/{key}", "unknown")

    widget = GameLogWidget(storage=storage)
    qtbot.addWidget(widget)

    assert not widget.moves_box.isChecked()
    assert not widget.prediction_box.isChecked()
