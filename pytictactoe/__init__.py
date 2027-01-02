#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tic-Tac-Toe game for two players on the same computer, or for one player against the computer.

The rules are in :py:mod:`pytictactoe.engine`, which does not depend on Qt, and the window is in
:py:mod:`pytictactoe.gui`. This module gives the project information written in ``pyproject.toml``.

.. py:currentmodule:: pytictactoe
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from email.utils import getaddresses
from importlib.metadata import PackageNotFoundError, metadata
import time
from collections.abc import Callable
from functools import wraps
from pathlib import Path

# Third party modules.

# Local modules.

# Project modules.

# Globals and constants variables.

# Read from the installed package, so the values are written only in pyproject.toml.
try:
    _metadata = metadata("pytictactoe")
except PackageNotFoundError:
    # These values are only informative, so the game must start without them. This happens in a
    # source checkout that is not installed, or in a frozen build made without the metadata.
    __project_name__ = "pytictactoe"

    __version__ = "unknown"

    __author__ = "unknown"

    __email__ = "unknown"
else:
    __project_name__ = _metadata["Name"]

    __version__ = _metadata["Version"]

    # The authors are stored together, as "Name <email>, Name <email>". Only the first is used.
    __author__, __email__ = getaddresses([_metadata["Author-email"]])[0]


def get_current_module_path(module_path: str, relative_path: str = "") -> Path:
    """
    Extract the current module path and combine it with the relative path and return it.

    :param str module_path: Pass the `__file__` python keyword for this parameter.
    :param str relative_path: The relative path to combine with the module path.
    :return: The path obtained when combine the module path and relative path.
    :rtype: Path
    """
    base_path = Path(module_path).parent
    file_path = base_path.joinpath(relative_path)
    file_path = file_path.resolve()

    return file_path


# pydocstyle does not understand the type parameters, and misses the docstring.
def time_function[**P, R](function: Callable[P, R]) -> Callable[P, R]:  # noqa: D103
    """
    Print the time taken by each call of the decorated function.

    :param function: the function to measure.
    :return: a function that does the same, and prints its time after each call.
    """
    @wraps(function)
    def measure_elapse_time(*args: P.args, **kwargs: P.kwargs) -> R:  # noqa: D103
        time_start_s = time.perf_counter()
        results = function(*args, **kwargs)
        time_end_s = time.perf_counter()
        elapse_time_s = time_end_s - time_start_s
        # Some callables have no name, such as the partial functions.
        name = getattr(function, "__name__", repr(function))
        print(f"@time_function: {name} took {elapse_time_s:.3f} s")
        return results
    return measure_elapse_time
