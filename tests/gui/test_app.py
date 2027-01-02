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

# Third party modules.
import pytest
from pytestqt.qtbot import QtBot
from qtpy.QtWidgets import QApplication

# Local modules.

# Project modules.
from pytictactoe.gui import app
from pytictactoe.gui.main_window import MainWindow

# Globals and constants variables.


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
