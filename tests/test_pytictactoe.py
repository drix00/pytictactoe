#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests for the :py:mod:`test_pytictactoe` module.

.. py:currentmodule:: test_pytictactoe
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""


# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
import re
import tomllib
from pathlib import Path
import runpy
import subprocess
import sys
from functools import partial

# Third party modules.
import pytest
import qtpy
from pytestqt.qtbot import QtBot
from qtpy.QtWidgets import QLabel

# Project modules.
from pytictactoe import __project_name__ as project_name
from pytictactoe import __version__, get_current_module_path, time_function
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


def test_tests_layout_matches_source():
    # verify that this file is - itself - in tests/
    this_files_path = Path(__file__)
    tests_dir = this_files_path.parent
    assert tests_dir.name == "tests"

    # get a path to the source directory
    project_path = Path(tests_dir.parent, f"{project_name}")

    source_name = this_files_path.name.split("test_", maxsplit=1)[1]
    assert source_name[:-3] == f"{project_name}"

    # loop through all test_*.py files in tests/
    # (and its subdirectories)
    for test_file_path in tests_dir.glob("**/test_*.py"):
        # skip this file: we don't expect there to be a
        # corresponding source file for this layout enforcer
        if test_file_path == this_files_path:
            continue

        # construct the expected source_file_path
        source_rel_dir = test_file_path.relative_to(tests_dir).parent
        source_name = test_file_path.name.split("test_", maxsplit=1)[1]
        source_file_path = Path(project_path, source_rel_dir, source_name)
        source_path = source_rel_dir.stem

        error_msg = f"{test_file_path} found, but {source_file_path} missing."
        assert source_file_path.is_file() or source_path == Path(source_name).stem, error_msg


def test_source_layout_matches_tests():
    # verify that this file is - itself - in tests/
    this_files_path = Path(__file__)
    source_path = this_files_path.parent.parent / f"{project_name}"
    assert source_path.name == f"{project_name}"

    # get a path to the tests directory
    tests_path = Path(source_path.parent, "tests")

    # loop through all test_*.py files in tests/
    # (and its subdirectories)
    for file_path in source_path.glob("**/*.py"):
        # construct the expected source_file_path
        tests_rel_dir = file_path.relative_to(source_path).parent
        if file_path.name == '__init__.py':
            tests_name = "test_" + file_path.parent.name + ".py"
        else:
            tests_name = "test_" + file_path.name
        tests_file_path = Path(tests_path, tests_rel_dir, tests_name)

        error_msg = f"{file_path} found, but {tests_file_path} missing."
        assert tests_file_path.is_file(), error_msg


def test_required_project_files():
    required_files = [".gitignore", "CHANGELOG.md", "LICENSE", "pyproject.toml", "README.md", "uv.lock"]

    project_path = get_current_module_path(__file__, "../")

    for required_file in required_files:
        file_path = project_path / required_file
        assert file_path.is_file()


def test_required_tests_files():
    required_files = ["__init__.py"]

    project_path = get_current_module_path(__file__, "../")

    for required_file in required_files:
        file_path = project_path / "tests" / required_file
        assert file_path.is_file()


def test_required_docs_files():
    project_doc_path = get_current_module_path(__file__, "../") / "docs"
    assert project_doc_path.is_dir()

    required_files = ["changelog.rst", "readme.rst", "conf.py"]

    for required_file in required_files:
        file_path = project_doc_path / required_file
        assert file_path.is_file()


def test_changelog_describes_the_current_version() -> None:
    """A release must not be forgotten in the changelog, where each version has its date and its link."""
    changelog = (ROOT_PATH / "CHANGELOG.md").read_text(encoding="utf-8")
    version = re.escape(PROJECT["version"])

    assert re.search(rf"^## \[{version}\] - \d{{4}}-\d{{2}}-\d{{2}}$", changelog, re.MULTILINE)
    assert re.search(rf"^\[{version}\]: https://\S+$", changelog, re.MULTILINE)


def test_conformance():
    """The code follows PEP 8 and the other rules of flake8, which are set in setup.cfg."""
    result = subprocess.run(
        [sys.executable, "-m", "flake8", project_name, "tests"],
        cwd=ROOT_PATH, capture_output=True, text=True, check=False,
    )

    assert result.returncode == 0, result.stdout + result.stderr


def test_time_function(capsys: pytest.CaptureFixture[str]) -> None:
    """
    The decorated function gives the same result, keeps its name, and prints its time.

    :param capsys: pytest fixture that captures the printed text.
    """
    @time_function
    def subtract(left: int, right: int) -> int:
        return left - right

    assert subtract(5, right=3) == 2
    assert subtract.__name__ == "subtract"
    assert re.fullmatch(r"@time_function: subtract took \d+\.\d{3} s\n", capsys.readouterr().out)


def test_time_function_accepts_a_callable_without_name(capsys: pytest.CaptureFixture[str]) -> None:
    """
    A callable such as a partial function has no name, so its description is printed.

    :param capsys: pytest fixture that captures the printed text.
    """
    assert time_function(partial(max, 3))(5) == 5
    assert "partial" in capsys.readouterr().out


def test_version_matches_project_file():
    project_file_path = get_current_module_path(__file__, "../pyproject.toml")

    with open(project_file_path, "rb") as file:
        project = tomllib.load(file)["project"]

    assert project["version"] == __version__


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
        [sys.executable, "-c", MISSING_METADATA_CODE], capture_output=True, text=True, check=False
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


def test_qtpy_uses_pyside6_by_default() -> None:
    """The tests must run on the default Qt binding, not on another installed one."""
    assert qtpy.API_NAME == "PySide6"


def test_qt_widget_can_be_created(qtbot: QtBot) -> None:
    """
    A widget can be created, so Qt and its platform plugin are working.

    :param qtbot: pytest-qt fixture that owns the Qt application.
    """
    label = QLabel("X")
    qtbot.addWidget(label)

    assert label.text() == "X"
