#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Chances of each result between two levels of the computer.

.. py:currentmodule:: pytictactoe.engine.chances
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from fractions import Fraction

# Third party modules.

# Local modules.

# Project modules.
from pytictactoe.engine.board import Board, Player
from pytictactoe.engine.computer import Difficulty, move_chances
from pytictactoe.engine.notation import format_position
from pytictactoe.engine.solver import Solver

# Globals and constants variables.
# The probability that X wins, that O wins, and of a draw, which has the key None.
type Chances = dict[Player | None, Fraction]


def result_chances(
    player_x: Difficulty, player_o: Difficulty, board: Board | None = None, solver: Solver | None = None
) -> Chances:
    """
    Calculate the chances of each result, without simulating games.

    :param player_x: the level of X.
    :param player_o: the level of O.
    :param board: the position to start from, which is not changed, or None for the empty board.
    :param solver: used to find the best moves, or None for a new one. Sharing it is faster for many
        pairs of levels.
    :return: the exact probability of the victory of each player, and of a draw with the key None.
    """
    levels = {Player.X: player_x, Player.O: player_o}
    return _result_chances(board or Board(), levels, solver or Solver(), {})


def _result_chances(
    board: Board, levels: dict[Player, Difficulty], solver: Solver, known_chances: dict[str, Chances]
) -> Chances:
    """
    Calculate the chances of each result.

    :param board: the position to start from.
    :param levels: the level of each player.
    :param solver: shared by all the positions.
    :param known_chances: chances already calculated, which this function completes.
    :return: the probability of each result.
    """
    key = format_position(board)
    if key not in known_chances:
        chances: Chances = dict.fromkeys((Player.X, Player.O, None), Fraction(0))
        if board.is_over():
            chances[board.winner()] = Fraction(1)
        else:
            player = board.next_player()
            for cell, move_chance in move_chances(board, levels[player], solver).items():
                # Most moves of the good levels are never played, and would be studied for nothing.
                if move_chance:
                    after = _result_chances(board.after(cell, player), levels, solver, known_chances)
                    for winner, chance in after.items():
                        chances[winner] += move_chance * chance
        known_chances[key] = chances
    return known_chances[key]
