#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Run the game with ``python -m pytictactoe``.

.. py:currentmodule:: pytictactoe.__main__
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
import sys

# Third party modules.

# Local modules.

# Project modules.
from pytictactoe.gui import app

# Globals and constants variables.

if __name__ == "__main__":
    sys.exit(app.main())
