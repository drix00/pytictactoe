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
from pytictactoe.engine.board import BOARD_SIZE, Board, Cell, Player

# Globals and constants variables.
type Marks = tuple[Player | None, ...]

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
    :raises ValueError: if the round is over.
    """
    _check_in_progress(board)
    rng = rng or Random()
    if difficulty is Difficulty.MEDIUM_BLOCKS:
        cells = _winning_cells(board, player) or _winning_cells(board, player.opponent) or board.empty_cells()
    elif difficulty is Difficulty.EASY or (
        difficulty is Difficulty.MEDIUM_MISTAKES and rng.random() < MISTAKE_PROBABILITY
    ):
        cells = board.empty_cells()
    else:
        cells = best_moves(board, player)
    return rng.choice(cells)


def best_moves(board: Board, player: Player) -> list[Cell]:
    """
    Find the best cells, supposing that the opponent also plays their best.

    :param board: the current board, which is not changed.
    :param player: the player whose turn it is.
    :return: all the cells that are equally good, row by row.
    :raises ValueError: if the round is over.
    """
    _check_in_progress(board)
    # Without sharing the scores, the first move would look at about 550 000 positions, not 5 500.
    known_scores: dict[Marks, int] = {}
    scores = {
        cell: -_score(_after(board, cell, player), player.opponent, known_scores)
        for cell in board.empty_cells()
    }
    best_score = max(scores.values())
    return [cell for cell, score in scores.items() if score == best_score]


def _score(board: Board, player: Player, known_scores: dict[Marks, int]) -> int:
    """
    Score a position with the minimax algorithm.

    :param board: the position.
    :param player: the player whose turn it is.
    :param known_scores: scores already calculated, which this function completes.
    :return: positive if the player wins, negative if they lose and 0 for a draw. The value is
        larger when the round ends earlier, so that wins are quick and losses are late.
    """
    empty_cells = board.empty_cells()
    # The marks are enough for the key, because their number gives whose turn it is.
    marks = _marks(board)
    if marks not in known_scores:
        if board.winning_line() is not None:
            # Only the opponent can have completed a line, with the previous move.
            known_scores[marks] = -(len(empty_cells) + 1)
        else:
            known_scores[marks] = max(
                (-_score(_after(board, cell, player), player.opponent, known_scores) for cell in empty_cells),
                default=0,
            )
    return known_scores[marks]


def _winning_cells(board: Board, player: Player) -> list[Cell]:
    """
    Find the cells that complete a line.

    :param board: the board, without a winning line.
    :param player: the player who would play.
    :return: the cells with which this player wins at once, row by row.
    """
    return [cell for cell in board.empty_cells() if _after(board, cell, player).winning_line() is not None]


def _after(board: Board, cell: Cell, player: Player) -> Board:
    """
    Get the board after a move.

    :param board: the board before the move, which is not changed.
    :param cell: the empty cell to play.
    :param player: the player who plays.
    :return: a new board with the move.
    """
    after = board.copy()
    after.place(*cell, player)
    return after


def _marks(board: Board) -> Marks:
    """
    Get the content of a board in a form that can be a dictionary key.

    :param board: the board.
    :return: the content of each cell, row by row.
    """
    return tuple(board.get(row, column) for row in range(BOARD_SIZE) for column in range(BOARD_SIZE))


def _check_in_progress(board: Board) -> None:
    """
    Refuse a board on which nobody can play.

    :param board: the board.
    :raises ValueError: if there is a winning line or no empty cell.
    """
    if board.winning_line() is not None or board.is_full():
        raise ValueError("The round is over.")
