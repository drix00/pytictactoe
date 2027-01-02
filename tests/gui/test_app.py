#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the application startup.

.. py:currentmodule:: tests.gui.test_app
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from collections.abc import Callable
from pathlib import Path

# Third party modules.
import pytest
from qtpy.QtCore import QSettings
from qtpy.QtWidgets import QApplication

# Local modules.

# Project modules.
from pytictactoe.gui import app
from pytictactoe.gui.main_window import MainWindow

# Globals and constants variables.


@pytest.fixture(name="storage_path")
def fixture_storage_path(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> str:
    """
    Use a temporary file, to not change the real settings of the person who runs the tests.

    :param monkeypatch: pytest fixture that replaces the storage of the application.
    :param tmp_path: pytest fixture with a temporary folder.
    :return: the path of the file.
    """
    path = str(tmp_path / "settings.ini")
    monkeypatch.setattr(app, "open_storage", lambda: QSettings(path, QSettings.Format.IniFormat))
    return path


def run_main(monkeypatch: pytest.MonkeyPatch, action: Callable[[MainWindow], object]) -> int:
    """
    Run the application, with an action instead of the event loop, which would block.

    :param monkeypatch: pytest fixture that replaces the event loop.
    :param action: what the person does with the visible window.
    :return: the exit code of the application.
    """
    def fake_exec(*_args: object) -> int:
        """
        Find the window and do the action.

        :return: an exit code to recognize.
        """
        windows = [w for w in QApplication.topLevelWidgets() if isinstance(w, MainWindow) and w.isVisible()]
        assert len(windows) == 1
        action(windows[0])
        windows[0].close()
        return 7

    monkeypatch.setattr(QApplication, "exec", fake_exec)
    return app.main()


@pytest.mark.usefixtures("qtbot", "storage_path")
def test_main_shows_the_window(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    The window is visible while the event loop runs, and the exit code is returned.

    :param monkeypatch: pytest fixture that replaces the event loop.
    """
    assert run_main(monkeypatch, lambda window: None) == 7


@pytest.mark.usefixtures("qtbot", "storage_path")
def test_window_and_settings_are_kept(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    The next session has the same size of the window and the same opponent.

    :param monkeypatch: pytest fixture that replaces the event loop.
    """
    found: list[tuple[int, int, str]] = []

    def read(window: MainWindow) -> None:
        found.append((window.width(), window.height(), window.settings.opponent_box.currentText()))

    def change(window: MainWindow) -> None:
        # Only the height, because the smallest width depends on the fonts of the system.
        window.resize(window.width(), window.height() + 50)
        window.settings.opponent_box.setCurrentText("Computer")
        read(window)

    run_main(monkeypatch, read)
    run_main(monkeypatch, change)
    run_main(monkeypatch, read)

    default, changed, restored = found
    assert changed != default
    assert restored == changed


@pytest.mark.usefixtures("qtbot")
@pytest.mark.parametrize("value", ["damaged", b"damaged"])
def test_damaged_geometry_is_ignored(monkeypatch: pytest.MonkeyPatch, storage_path: str, value: str | bytes) -> None:
    """
    The game must start even if the saved geometry cannot be used.

    :param monkeypatch: pytest fixture that replaces the event loop.
    :param storage_path: the path of the settings.
    :param value: the saved value, with a wrong type or a wrong content.
    """
    storage = QSettings(storage_path, QSettings.Format.IniFormat)
    storage.setValue("window/geometry", value)
    storage.sync()

    assert run_main(monkeypatch, lambda window: None) == 7


def test_storage_is_an_ini_file_of_the_user() -> None:
    """The location is the one given in the user guide. Opening it does not create the file."""
    storage = app.open_storage()

    assert storage.format() == QSettings.Format.IniFormat
    assert storage.scope() == QSettings.Scope.UserScope
    assert Path(storage.fileName()).parts[-2:] == ("pytictactoe", "pytictactoe.ini")
