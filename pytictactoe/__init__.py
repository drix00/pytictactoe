#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
.. py:currentmodule:: __init__.py
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>

Description
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from importlib.metadata import version

# Third party modules.

# Local modules.

# Project modules.

# Globals and constants variables.
__author__ = """Hendrix Demers"""

__email__ = 'hendrix.demers@mail.mcgill.ca'

# Read from the installed package, so the number is written only in pyproject.toml.
__version__ = version("pytictactoe")

__project_name__ = "pytictactoe"
