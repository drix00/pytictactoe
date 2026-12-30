#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
.. py:currentmodule:: docs.conf
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>

Sphinx configuration.
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from importlib.metadata import version as package_version

# Third party modules.

# Local modules.

# Project modules.

# Globals and constants variables.
project = "PyTicTacToe"

author = "Hendrix Demers"

copyright = "2026, Hendrix Demers"

release = package_version("pytictactoe")

version = release

extensions = ["myst_parser", "sphinx.ext.autodoc", "sphinx.ext.viewcode"]

# Without this, MyST prints definition lists as plain text and gives no warning.
myst_enable_extensions = ["deflist"]

exclude_patterns = ["_build"]

autodoc_member_order = "bysource"

autodoc_typehints = "description"

html_theme = "pydata_sphinx_theme"

html_title = "PyTicTacToe"

html_theme_options = {"github_url": "https://github.com/drix00/pytictactoe"}

# No page has subpages, so the section navigation would always be empty.
html_sidebars = {"**": []}
