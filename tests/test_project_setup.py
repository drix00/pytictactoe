#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
.. py:currentmodule:: tests.test_project_setup
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>

Tests of the project environment.
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.

# Third party modules.
import qtpy
from pytestqt.qtbot import QtBot
from qtpy.QtWidgets import QLabel

# Local modules.

# Project modules.

# Globals and constants variables.


def test_qtpy_uses_pyside6_by_default() -> None:
    """The tests must run on the default Qt binding, not on another installed one."""
    assert qtpy.API_NAME == "PySide6"


def test_qt_widget_can_be_created(qtbot: QtBot) -> None:
    """
    A widget can be created, so Qt and its platform plugin are working.

    :param qtbot: pytest-qt fixture that owns the Qt application.
    """
    label = QLabel("X")
    qtbot.addWidget(label)

    assert label.text() == "X"
