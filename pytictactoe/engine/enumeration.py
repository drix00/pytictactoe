#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
List and count of all the games and positions.

.. py:currentmodule:: pytictactoe.engine.enumeration
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from collections import Counter
from collections.abc import Iterator
from fractions import Fraction

# Third party modules.

# Local modules.

# Project modules.
from pytictactoe.engine.board import BOARD_SIZE, Board, Cell, Player
from pytictactoe.engine.notation import format_position

# Globals and constants variables.
# The winner, or None for a draw, and the number of moves played.
type Outcome = tuple[Player | None, int]


class GameCounter:
    """
    Count the ways to finish a game.

    The counted positions are remembered, so it is faster to use the same counter several times.
    """

    def __init__(self) -> None:
        """Create a counter that has not counted any position."""
        self._counts: dict[str, Counter[Outcome]] = {}

    def count(self, board: Board) -> Counter[Outcome]:
        """
        Count all the ways to finish a game, without listing them.

        :param board: the position to start from, which is not changed.
        :return: the number of games for each winner and number of moves played from this position.
        """
        return self._count(board).copy()

    def shares(self, board: Board) -> dict[Player | None, Fraction]:
        """
        Compare the number of games for each result.

        :param board: the position to start from, which is not changed.
        :return: the part of the games that each player wins, and of the draws with the key None. It is
            not a probability, because the players do not choose all the games equally often.
        """
        counts = self._count(board)
        wins: Counter[Player | None] = Counter()
        for (winner, _), count in counts.items():
            wins[winner] += count
        return {result: Fraction(wins[result], counts.total()) for result in (Player.X, Player.O, None)}

    def _count(self, board: Board) -> Counter[Outcome]:
        """
        Count the ways to finish a game.

        :param board: the position to start from.
        :return: the remembered number of games, which must not be changed.
        """
        key = format_position(board)
        if key not in self._counts:
            counts: Counter[Outcome] = Counter()
            if board.is_over():
                counts[board.winner(), 0] = 1
            else:
                player = board.next_player()
                for cell in board.empty_cells():
                    for (winner, length), count in self._count(board.after(cell, player)).items():
                        counts[winner, length + 1] += count
            self._counts[key] = counts
        return self._counts[key]


def all_games(board: Board | None = None) -> Iterator[tuple[Cell, ...]]:
    """
    List all the ways to finish a game, one at a time.

    :param board: the position to start from, which is not changed, or None for the empty board.
    :return: the moves played from this position until the end of each game.
    """
    board = board or Board()
    if board.is_over():
        yield ()
        return
    player = board.next_player()
    for cell in board.empty_cells():
        for moves in all_games(board.after(cell, player)):
            yield (cell, *moves)


def count_games(board: Board | None = None) -> Counter[Outcome]:
    """
    Count all the ways to finish a game, without listing them.

    :param board: the position to start from, which is not changed, or None for the empty board.
    :return: the number of games for each winner and number of moves played from this position.
    """
    return GameCounter().count(board or Board())


def all_positions(board: Board | None = None) -> list[Board]:
    """
    List all the positions that a game can reach.

    :param board: the position to start from, which is not changed, or None for the empty board.
    :return: the positions, once each, with the starting one first and then by number of marks.
    """
    positions: list[Board] = []
    current = [board or Board()]
    while current:
        positions += current
        # Different orders of the same moves give the same position.
        following: dict[str, Board] = {}
        for before in current:
            if not before.is_over():
                player = before.next_player()
                for after in (before.after(cell, player) for cell in before.empty_cells()):
                    following[format_position(after)] = after
        current = list(following.values())
    return positions


def symmetries(board: Board) -> list[Board]:
    """
    Turn and reflect a position.

    :param board: the position, which is not changed.
    :return: the four rotations, each followed by its reflection. Some are equal if the position is
        symmetric.
    """
    boards: list[Board] = []
    for _ in range(4):
        boards += [board, _reflect(board)]
        board = _rotate(board)
    return boards


def canonical(board: Board) -> Board:
    """
    Choose the same position for all the symmetric ones, to count them as one.

    :param board: the position, which is not changed.
    :return: the symmetric position whose notation is the first in alphabetical order.
    """
    return min(symmetries(board), key=format_position)


def _rotate(board: Board) -> Board:
    """
    Turn a position by a quarter of a turn, clockwise.

    :param board: the position.
    :return: a new board.
    """
    return _transform(board, {(row, column): (column, BOARD_SIZE - 1 - row) for row, column in Board().empty_cells()})


def _reflect(board: Board) -> Board:
    """
    Exchange the left and the right of a position.

    :param board: the position.
    :return: a new board.
    """
    return _transform(board, {(row, column): (row, BOARD_SIZE - 1 - column) for row, column in Board().empty_cells()})


def _transform(board: Board, new_cells: dict[Cell, Cell]) -> Board:
    """
    Move the marks to other cells.

    :param board: the position.
    :param new_cells: the new place of each cell.
    :return: a new board.
    """
    marks = {new_cell: board.get(*cell) for cell, new_cell in new_cells.items()}
    return Board({cell: player for cell, player in marks.items() if player is not None})
