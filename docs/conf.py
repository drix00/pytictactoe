#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Sphinx configuration.

.. py:currentmodule:: docs.conf
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.

# Third party modules.

# Local modules.

# Project modules.
from pytictactoe import __author__, __project_name__, __version__

# Globals and constants variables.
project = __project_name__

author = __author__

# The year of the first version, as in LICENSE. It is not in pyproject.toml.
copyright = f"2026, {__author__}"

release = __version__

version = release

extensions = ["myst_parser", "sphinx.ext.autodoc", "sphinx.ext.todo", "sphinx.ext.viewcode"]

# Without these, MyST prints definition lists and formulas as plain text and gives no warning.
myst_enable_extensions = ["deflist", "dollarmath"]

# readme.rst is shown in the first page, so it must not also be a page of its own.
exclude_patterns = ["_build", "readme.rst"]

# Without this, the todo directives are not shown.
todo_include_todos = True

autodoc_member_order = "bysource"

autodoc_typehints = "description"

html_theme = "pydata_sphinx_theme"

html_title = "PyTicTacToe"

html_theme_options = {"github_url": "https://github.com/drix00/pytictactoe"}

# No page has subpages, so the section navigation would always be empty.
html_sidebars = {"**": []}
