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
import runpy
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
ROOT_PATH = Path(__file__).parents[1]

PYPROJECT_PATH = ROOT_PATH / "pyproject.toml"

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

# Prints the four values while the package metadata cannot be found.
MISSING_METADATA_CODE = """
import importlib.metadata

def raise_not_found(name):
    raise importlib.metadata.PackageNotFoundError(name)

importlib.metadata.metadata = raise_not_found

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


def test_package_can_be_imported_without_metadata() -> None:
    """The game must start from a source checkout or a frozen build that has no metadata."""
    # No check=True, so a failure shows the error of the interpreter.
    result = subprocess.run(
        [sys.executable, "-c", MISSING_METADATA_CODE], capture_output=True, text=True
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "pytictactoe|unknown|unknown|unknown"


def test_documentation_uses_the_project_values() -> None:
    """The Sphinx configuration shows the values written in pyproject.toml."""
    author = PROJECT["authors"][0]["name"]

    config = runpy.run_path(str(ROOT_PATH / "docs" / "conf.py"))

    assert config["project"] == PROJECT["name"]
    assert config["release"] == PROJECT["version"]
    assert config["author"] == author
    assert config["copyright"] == f"2026, {author}"
