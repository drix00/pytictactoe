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
from qtpy.QtWidgets import QApplication

# Local modules.

# Project modules.
from pytictactoe.gui.main_window import MainWindow

# Globals and constants variables.


def main() -> int:
    """
    Show the main window and run the application until it is closed.

    :return: the exit code of the application.
    """
    # Qt allows only one application in a process.
    application = QApplication.instance() or QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return application.exec()
