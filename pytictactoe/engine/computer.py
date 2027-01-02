#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Computer player, which chooses a cell but does not play it.

.. py:currentmodule:: pytictactoe.engine.computer
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from enum import Enum
from random import Random

# Third party modules.

# Local modules.

# Project modules.
from pytictactoe.engine.board import Board, Cell, Player
from pytictactoe.engine.solver import Solver

# Globals and constants variables.
# Enough mistakes to be beaten now and then, but not in each round.
MISTAKE_PROBABILITY = 0.25


class Difficulty(Enum):
    """How well the computer plays, whose value is the name to show."""

    EASY = "Easy"
    MEDIUM_BLOCKS = "Medium (wins and blocks)"
    MEDIUM_MISTAKES = "Medium (sometimes wrong)"
    HARD = "Hard"


def choose_move(board: Board, player: Player, difficulty: Difficulty, rng: Random | None = None) -> Cell:
    """
    Choose a cell for the computer.

    :param board: the current board, which is not changed.
    :param player: the player whose turn it is.
    :param difficulty: how to choose the cell. Easy plays at random, and Hard never loses from an
        empty board. Between them, one level only sees the wins and the blocks of the next move, and
        the other plays like Hard, but sometimes at random.
    :param rng: source of the random choices, or None for a new one.
    :return: the row and the column of the chosen cell.
    :raises ValueError: if the round is over, or if it is not the turn of this player.
    """
    if board.is_over():
        raise ValueError("The round is over.")
    if player is not board.next_player():
        raise ValueError(f"It is not the turn of {player.value}.")
    rng = rng or Random()
    if difficulty is Difficulty.MEDIUM_BLOCKS:
        cells = _winning_cells(board, player) or _winning_cells(board, player.opponent) or board.empty_cells()
    elif difficulty is Difficulty.EASY or (
        difficulty is Difficulty.MEDIUM_MISTAKES and rng.random() < MISTAKE_PROBABILITY
    ):
        cells = board.empty_cells()
    else:
        cells = Solver().best_moves(board)
    return rng.choice(cells)


def _winning_cells(board: Board, player: Player) -> list[Cell]:
    """
    Find the cells that complete a line.

    :param board: the board, without a winning line.
    :param player: the player who would play.
    :return: the cells with which this player wins at once, row by row.
    """
    return [cell for cell in board.empty_cells() if board.after(cell, player).winning_line() is not None]
