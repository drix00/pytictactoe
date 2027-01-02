#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests for the :py:mod:`pytictactoe.__main__` module.

.. py:currentmodule:: tests.test___main__
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""


# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
import runpy

# Third party modules.
import pytest

# Local modules.

# Project modules.
from pytictactoe.gui import app

# Globals and constants variables.


def test_python_m_runs_main(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    ``python -m pytictactoe`` exits with the code of the application.

    :param monkeypatch: pytest fixture that replaces the application.
    """
    monkeypatch.setattr(app, "main", lambda: 5)

    with pytest.raises(SystemExit) as error:
        runpy.run_module("pytictactoe", run_name="__main__")

    assert error.value.code == 5
