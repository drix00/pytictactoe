#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
.. py:currentmodule:: tests.gui.test_app
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>

Tests of the application startup.
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
import os
import runpy
import subprocess
import sys

# Third party modules.
import pytest
from pytestqt.qtbot import QtBot
from qtpy.QtWidgets import QApplication

# Local modules.

# Project modules.
from pytictactoe.gui import app
from pytictactoe.gui.main_window import MainWindow

# Globals and constants variables.


@pytest.mark.parametrize(("chosen", "expected"), [(None, "pyside6"), ("pyqt6", "pyqt6")])
def test_default_qt_binding(chosen: str | None, expected: str) -> None:
    """
    PySide6 is the default, but the choice of the user is kept.

    :param chosen: value of QT_API set by the user, or None if it is not set.
    :param expected: value of QT_API after importing the GUI package.
    """
    env = {name: value for name, value in os.environ.items() if name != "QT_API"}
    if chosen is not None:
        env["QT_API"] = chosen
    code = "import os, pytictactoe.gui; print(os.environ['QT_API'])"

    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True, env=env
    )

    assert result.stdout.strip() == expected


def test_main_shows_the_window(qtbot: QtBot, monkeypatch: pytest.MonkeyPatch) -> None:
    """
    The window is visible while the event loop runs, and the exit code is returned.

    :param qtbot: pytest-qt fixture that owns the Qt application.
    :param monkeypatch: pytest fixture that replaces the event loop, which would block.
    """
    visible = []

    def fake_exec(*_args: object) -> int:
        """
        Record the visible main windows instead of running the event loop.

        :return: an exit code to recognize.
        """
        visible.extend(
            w for w in QApplication.topLevelWidgets() if isinstance(w, MainWindow) and w.isVisible()
        )
        return 7

    monkeypatch.setattr(QApplication, "exec", fake_exec)

    assert app.main() == 7
    assert len(visible) == 1


def test_python_m_runs_main(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    ``python -m pytictactoe`` exits with the code of the application.

    :param monkeypatch: pytest fixture that replaces the application.
    """
    monkeypatch.setattr(app, "main", lambda: 5)

    with pytest.raises(SystemExit) as error:
        runpy.run_module("pytictactoe", run_name="__main__")

    assert error.value.code == 5
