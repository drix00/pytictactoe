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

# Third party modules.
import pytest

# Local modules.

# Project modules.
from pytictactoe.engine import (
    Board, GameLog, Player, all_games, all_positions, canonical, count_games, format_position, parse_position,
    symmetries,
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
