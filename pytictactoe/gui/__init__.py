#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Qt GUI of the game.

.. py:currentmodule:: pytictactoe.gui
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
import os

# Third party modules.

# Local modules.

# Project modules.

# Globals and constants variables.

# QtPy tries PyQt5 first, so the default binding must be chosen before it is imported.
os.environ.setdefault("QT_API", "pyside6")
