#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
.. py:currentmodule:: tests.test_project_setup
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>

Tests of the project environment.
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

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
