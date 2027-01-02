#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests for the :py:mod:`pytictactoe.gui` package.

.. py:currentmodule:: tests.gui.test_gui
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""


# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
import os
import subprocess
import sys

# Third party modules.
import pytest

# Local modules.

# Project modules.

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
