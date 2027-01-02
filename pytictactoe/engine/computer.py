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
from fractions import Fraction
from random import Random

# Third party modules.

# Local modules.

# Project modules.
from pytictactoe.engine.board import Board, Cell, Player
from pytictactoe.engine.solver import Solver

# Globals and constants variables.
# Enough mistakes to be beaten now and then, but not in each round.
MISTAKE_PROBABILITY = Fraction(1, 4)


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
    chances = move_chances(board, difficulty)
    if player is not board.next_player():
        raise ValueError(f"It is not the turn of {player.value}.")
    weights = [float(chance) for chance in chances.values()]
    return (rng or Random()).choices(list(chances), weights)[0]


def move_chances(board: Board, difficulty: Difficulty, solver: Solver | None = None) -> dict[Cell, Fraction]:
    """
    Calculate the chance of each move of the computer.

    :param board: the position, which is not changed.
    :param difficulty: how the computer plays.
    :param solver: used to find the best moves, or None for a new one. Sharing it is faster for many
        positions.
    :return: the exact probability of each empty cell, row by row. Their sum is 1.
    :raises ValueError: if the round is over.
    """
    if board.is_over():
        raise ValueError("The round is over.")
    cells = board.empty_cells()
    if difficulty is Difficulty.EASY:
        return _equal_chances(cells, cells)
    if difficulty is Difficulty.MEDIUM_BLOCKS:
        player = board.next_player()
        good_cells = _winning_cells(board, player) or _winning_cells(board, player.opponent) or cells
        return _equal_chances(cells, good_cells)

    best = _equal_chances(cells, (solver or Solver()).best_moves(board))
    if difficulty is Difficulty.HARD:
        return best
    wrong = _equal_chances(cells, cells)
    return {cell: MISTAKE_PROBABILITY * wrong[cell] + (1 - MISTAKE_PROBABILITY) * best[cell] for cell in cells}


def _equal_chances(cells: list[Cell], played: list[Cell]) -> dict[Cell, Fraction]:
    """
    Give the same chance to some of the cells.

    :param cells: all the empty cells.
    :param played: the cells that can be played.
    :return: the probability of each empty cell.
    """
    return {cell: Fraction(cell in played, len(played)) for cell in cells}


def _winning_cells(board: Board, player: Player) -> list[Cell]:
    """
    Find the cells that complete a line.

    :param board: the board, without a winning line.
    :param player: the player who would play.
    :return: the cells with which this player wins at once, row by row.
    """
    return [cell for cell in board.empty_cells() if board.after(cell, player).winning_line() is not None]
