#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
.. py:currentmodule:: pytictactoe
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>

Tic-Tac-Toe game for two players on the same computer.

The rules are in :py:mod:`pytictactoe.engine`, which does not depend on Qt, and the window is in
:py:mod:`pytictactoe.gui`. This module gives the project information written in ``pyproject.toml``.
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from email.utils import getaddresses
from importlib.metadata import metadata

# Third party modules.

# Local modules.

# Project modules.

# Globals and constants variables.

# Read from the installed package, so the values are written only in pyproject.toml.
_metadata = metadata("pytictactoe")

__project_name__ = _metadata["Name"]

__version__ = _metadata["Version"]

# The authors are stored together, as "Name <email>, Name <email>". Only the first is used.
__author__, __email__ = getaddresses([_metadata["Author-email"]])[0]
