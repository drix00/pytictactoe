#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
.. py:currentmodule:: tests.test_version
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>

Tests of the version of the package.
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
import tomllib
from pathlib import Path

# Third party modules.

# Local modules.

# Project modules.
import pytictactoe

# Globals and constants variables.
PYPROJECT_PATH = Path(__file__).parents[1] / "pyproject.toml"


def test_version_is_the_one_of_the_project() -> None:
    """The version in the code is the one written in pyproject.toml."""
    project = tomllib.loads(PYPROJECT_PATH.read_text(encoding="utf-8"))["project"]

    assert pytictactoe.__version__ == project["version"]
