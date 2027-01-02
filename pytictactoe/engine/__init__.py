#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
.. py:currentmodule:: pytictactoe.engine
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>

Game engine: the rules of Tic-Tac-Toe, without any GUI code.
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.

# Third party modules.

# Local modules.

# Project modules.
from pytictactoe.engine.board import BOARD_SIZE, Board, Cell, Line, Player
from pytictactoe.engine.computer import Difficulty, best_moves, choose_move
from pytictactoe.engine.game import Game, GameStatus, InvalidMoveError

# Globals and constants variables.
__all__ = [
    "BOARD_SIZE",
    "Board",
    "Cell",
    "Difficulty",
    "Game",
    "GameStatus",
    "InvalidMoveError",
    "Line",
    "Player",
    "best_moves",
    "choose_move",
]
