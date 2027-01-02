#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Game engine: the rules of Tic-Tac-Toe, without any GUI code.

.. py:currentmodule:: pytictactoe.engine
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
from pytictactoe.engine.board import BOARD_SIZE, Board, Cell, Line, Player
from pytictactoe.engine.chances import result_chances
from pytictactoe.engine.computer import Difficulty, choose_move, move_chances
from pytictactoe.engine.enumeration import (
    GameCounter, all_games, all_positions, canonical, count_games, symmetries,
)
from pytictactoe.engine.game import Game, GameStatus, InvalidMoveError
from pytictactoe.engine.game_log import GameLog, format_log, format_moves, parse_log
from pytictactoe.engine.notation import NotationError, format_cell, format_position, parse_cell, parse_position
from pytictactoe.engine.solver import Prediction, Solver

# Globals and constants variables.
__all__ = [
    "BOARD_SIZE",
    "Board",
    "Cell",
    "Difficulty",
    "Game",
    "GameCounter",
    "GameLog",
    "GameStatus",
    "InvalidMoveError",
    "Line",
    "NotationError",
    "Player",
    "Prediction",
    "Solver",
    "all_games",
    "all_positions",
    "canonical",
    "choose_move",
    "count_games",
    "format_cell",
    "format_log",
    "format_moves",
    "format_position",
    "move_chances",
    "parse_cell",
    "parse_log",
    "parse_position",
    "result_chances",
    "symmetries",
]
