#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the list of all the games and positions.

.. py:currentmodule:: tests.engine.test_enumeration
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from collections import Counter
from fractions import Fraction
from math import comb, factorial

# Third party modules.
import pytest

# Local modules.

# Project modules.
from pytictactoe.engine import (
    Board, GameCounter, GameLog, Player, all_games, all_positions, canonical, count_games, format_position,
    parse_position, symmetries,
)

# Globals and constants variables.


def test_count_of_all_games() -> None:
    """The numbers are the known ones of the game."""
    counts = count_games()

    winners: Counter[Player | None] = Counter()
    lengths: Counter[int] = Counter()
    for (winner, length), count in counts.items():
        winners[winner] += count
        lengths[length] += count
    assert counts.total() == 255168
    assert winners == {Player.X: 131184, Player.O: 77904, None: 46080}
    assert lengths == {5: 1440, 6: 5328, 7: 47952, 8: 72576, 9: 127872}


def test_all_positions() -> None:
    """Each position is listed once, and the symmetries divide their number by about 7."""
    positions = all_positions()
    final = [board for board in positions if board.is_over()]

    assert len(positions) == 5478
    assert len({format_position(board) for board in positions}) == 5478
    assert len({format_position(canonical(board)) for board in positions}) == 765
    assert len(final) == 958
    assert len({format_position(canonical(board)) for board in final}) == 138


def test_games_from_a_position() -> None:
    """All the ways to finish a game are listed, and only them."""
    # O wins at once in c1. Otherwise X plays there, and the board is full.
    board = parse_position("XX1/OO1/XOX O")

    assert list(all_games(board)) == [((0, 2), (1, 2)), ((1, 2),)]
    assert count_games(board) == {(None, 2): 1, (Player.O, 1): 1}


def test_listed_games_are_the_counted_ones() -> None:
    """The games listed one by one have the same results as the faster count."""
    start = ((1, 1), (0, 0))
    board = Board().after(start[0], Player.X).after(start[1], Player.O)
    found: Counter[tuple[Player | None, int]] = Counter()
    games = list(all_games(board))

    for moves in games:
        game = GameLog(start + moves).replay()
        assert game.board.is_over()
        found[game.winner, len(moves)] += 1

    assert len(set(games)) == len(games)
    assert found == count_games(board)


@pytest.mark.parametrize(("position", "winner"), [("XXX/OO1/3 O", Player.X), ("XOX/XOO/OXX O", None)])
def test_finished_game(position: str, winner: Player | None) -> None:
    """
    There is one way to finish a finished game: without any move.

    :param position: the notation of the final position.
    :param winner: the winner, or None for a draw.
    """
    board = parse_position(position)

    assert list(all_games(board)) == [()]
    assert count_games(board) == {(winner, 0): 1}
    assert len(all_positions(board)) == 1


def test_symmetries() -> None:
    """The four rotations and their reflections are the same position seen from another side."""
    board = parse_position("XO1/3/3 X")

    found = {format_position(other) for other in symmetries(board)}

    assert found == {
        "XO1/3/3 X", "1OX/3/3 X", "3/3/XO1 X", "3/3/1OX X", "X2/O2/3 X", "2X/2O/3 X", "3/O2/X2 X", "3/2O/2X X",
    }
    assert len({format_position(canonical(other)) for other in symmetries(board)}) == 1


def test_symmetric_position() -> None:
    """The eight positions are always given, even if they are the same."""
    board = parse_position("3/1X1/3 O")

    assert [format_position(other) for other in symmetries(board)] == ["3/1X1/3 O"] * 8


def test_games_counted_by_hand() -> None:
    """The calculations of the page about the mathematics give the same numbers as the program."""
    counts = count_games()
    full_boards_without_line = sum(board.is_full() and board.winner() is None for board in all_positions())

    assert counts == {
        (Player.X, 5): 8 * factorial(3) * 30,
        (Player.O, 6): (6 * 18 + 2 * 20) * factorial(3) * factorial(3),
        (Player.X, 7): 47952,
        (Player.O, 8): 72576,
        (Player.X, 9): 81792,
        (None, 9): 16 * factorial(5) * factorial(4),
    }
    assert full_boards_without_line == 16


def test_positions_by_number_of_marks() -> None:
    """Until five marks, all the ways to place them are reached. Then some games are already over."""
    reached = Counter(9 - len(board.empty_cells()) for board in all_positions())
    limits = [comb(9, count) * comb(count, count // 2) for count in range(10)]

    assert limits == [1, 9, 72, 252, 756, 1260, 1680, 1260, 630, 126]
    assert [reached[count] for count in range(10)] == [1, 9, 72, 252, 756, 1260, 1520, 1140, 390, 78]


def test_burnside_lemma() -> None:
    """The average number of positions that a symmetry leaves unchanged is the number of different ones."""
    unchanged = [0] * 8
    for board in all_positions():
        for index, other in enumerate(symmetries(board)):
            unchanged[index] += format_position(other) == format_position(board)

    # Each rotation, by 0, 1, 2 and 3 quarters of a turn, is followed by its reflection.
    assert unchanged == [5478, 136, 6, 158, 42, 136, 6, 158]
    assert sum(unchanged) == 8 * 765


def test_counter_remembers_the_positions() -> None:
    """The same counter gives the right numbers for several positions, and their shares."""
    counter = GameCounter()
    first = Board().after((1, 1), Player.X)

    assert counter.count(Board()) == count_games()
    assert counter.count(first) == count_games(first)
    # The numbers of games that start in the center.
    assert counter.shares(first) == {
        Player.X: Fraction(15648, 25872), Player.O: Fraction(5616, 25872), None: Fraction(4608, 25872),
    }


def test_returned_count_can_be_changed() -> None:
    """A change of the answer does not change what the counter remembers."""
    counter = GameCounter()

    counter.count(Board()).clear()

    assert counter.count(Board()).total() == 255168
