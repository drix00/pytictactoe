#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Startup of the application.

.. py:currentmodule:: pytictactoe.gui.app
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
import sys

# Third party modules.
from qtpy.QtCore import QByteArray, QSettings
from qtpy.QtWidgets import QApplication

# Local modules.

# Project modules.
from pytictactoe import __project_name__
from pytictactoe.gui.main_window import MainWindow

# Globals and constants variables.
GEOMETRY_KEY = "window/geometry"


def open_storage() -> QSettings:
    """
    Open the file that keeps the settings between two sessions.

    :return: the settings of the user, in an INI file on all the systems.
    """
    return QSettings(QSettings.Format.IniFormat, QSettings.Scope.UserScope, __project_name__, __project_name__)


def main() -> int:
    """
    Show the main window and run the application until it is closed.

    :return: the exit code of the application.
    """
    # Qt allows only one application in a process.
    application = QApplication.instance() or QApplication(sys.argv)
    storage = open_storage()
    window = MainWindow(storage=storage)
    geometry = storage.value(GEOMETRY_KEY)
    # The value is missing the first time, and has another type if the file is damaged.
    if isinstance(geometry, QByteArray):
        window.restoreGeometry(geometry)
    window.show()
    exit_code = application.exec()
    storage.setValue(GEOMETRY_KEY, window.saveGeometry())
    return exit_code
