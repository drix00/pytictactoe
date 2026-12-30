#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
.. py:currentmodule:: tests.test_metadata
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>

Tests of the project information available in the code.
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
import subprocess
import sys
import tomllib
from pathlib import Path

# Third party modules.
import pytest

# Local modules.

# Project modules.
import pytictactoe

# Globals and constants variables.
PYPROJECT_PATH = Path(__file__).parents[1] / "pyproject.toml"

PROJECT = tomllib.loads(PYPROJECT_PATH.read_text(encoding="utf-8"))["project"]

# Prints the four values while the package metadata is replaced by a fake one.
FAKE_METADATA_CODE = """
import importlib.metadata
from email.message import Message

fake = Message()
fake["Name"] = "other-name"
fake["Version"] = "9.8.7"
fake["Author-email"] = "Ada Example <ada@example.com>, Bob Example <bob@example.com>"
importlib.metadata.metadata = lambda name: fake

import pytictactoe as p
print(p.__project_name__, p.__version__, p.__author__, p.__email__, sep="|")
"""


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("__project_name__", PROJECT["name"]),
        ("__version__", PROJECT["version"]),
        ("__author__", PROJECT["authors"][0]["name"]),
        ("__email__", PROJECT["authors"][0]["email"]),
    ],
)
def test_value_is_the_one_of_the_project(name: str, expected: str) -> None:
    """
    The value in the code is the one written in pyproject.toml.

    :param name: name of the value in the package.
    :param expected: value in pyproject.toml.
    """
    assert getattr(pytictactoe, name) == expected


def test_values_are_not_hardcoded() -> None:
    """The values follow the metadata, and the author is the first one if there are several."""
    # A new interpreter is needed because the package is already imported in this one.
    result = subprocess.run(
        [sys.executable, "-c", FAKE_METADATA_CODE], capture_output=True, text=True, check=True
    )

    assert result.stdout.strip() == "other-name|9.8.7|Ada Example|ada@example.com"
