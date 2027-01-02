#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the chances of each result.

.. py:currentmodule:: tests.engine.test_chances
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from fractions import Fraction
from itertools import product

# Third party modules.
import pytest

# Local modules.

# Project modules.
from pytictactoe.engine import Board, Difficulty, Player, Solver, move_chances, parse_position, result_chances

# Globals and constants variables.


def test_random_players() -> None:
    """The exact chances of two players who play at random are known."""
    assert result_chances(Difficulty.EASY, Difficulty.EASY) == {
        Player.X: Fraction(737, 1260), Player.O: Fraction(121, 420), None: Fraction(8, 63),
    }


def test_perfect_players() -> None:
    """Two perfect players always draw."""
    assert result_chances(Difficulty.HARD, Difficulty.HARD) == {Player.X: 0, Player.O: 0, None: 1}


@pytest.mark.parametrize(("player_x", "player_o"), list(product(Difficulty, repeat=2)))
def test_all_levels(player_x: Difficulty, player_o: Difficulty) -> None:
    """
    One of the results always happens, and the Hard level never loses.

    :param player_x: the level of X.
    :param player_o: the level of O.
    """
    chances = result_chances(player_x, player_o)

    assert sum(chances.values()) == 1
    assert min(chances.values()) >= 0
    if player_x is Difficulty.HARD:
        assert chances[Player.O] == 0
    if player_o is Difficulty.HARD:
        assert chances[Player.X] == 0


@pytest.mark.parametrize(
    ("player_o", "o_wins"),
    [
        (Difficulty.EASY, Fraction(1, 2)),
        (Difficulty.MEDIUM_BLOCKS, Fraction(1)),
        # It plays at random one time in four, and is then right one time in two.
        (Difficulty.MEDIUM_MISTAKES, Fraction(7, 8)),
        (Difficulty.HARD, Fraction(1)),
    ],
)
def test_from_a_position(player_o: Difficulty, o_wins: Fraction) -> None:
    """
    O wins in one of the two empty cells, and the other one gives a draw.

    :param player_o: the level of O.
    :param o_wins: the expected chances of O.
    """
    chances = result_chances(Difficulty.EASY, player_o, parse_position("XX1/OO1/XOX O"))

    assert chances == {Player.X: 0, Player.O: o_wins, None: 1 - o_wins}


def test_finished_game() -> None:
    """The result of a finished game is certain."""
    chances = result_chances(Difficulty.EASY, Difficulty.EASY, parse_position("XXX/OO1/3 O"))

    assert chances == {Player.X: 1, Player.O: 0, None: 0}


@pytest.mark.parametrize(
    ("player_o", "mistake", "x_wins"),
    [
        (Difficulty.MEDIUM_BLOCKS, Fraction(2, 3), 0.775),
        (Difficulty.MEDIUM_MISTAKES, Fraction(1, 6), 0.449),
    ],
)
def test_first_reply_to_the_hard_level(player_o: Difficulty, mistake: Fraction, x_wins: float) -> None:
    """
    Hard wins more often against the level whose first reply is more often a mistake.

    :param player_o: the level of O.
    :param mistake: the expected chance that the first reply is a mistake.
    :param x_wins: the expected chance that Hard wins.
    """
    solver = Solver()
    total = Fraction(0)
    for opening, opening_chance in move_chances(Board(), Difficulty.HARD, solver).items():
        board = Board().after(opening, Player.X)
        for reply, chance in move_chances(board, player_o, solver).items():
            if solver.is_mistake(board, reply):
                total += opening_chance * chance
                lost = board.after(reply, Player.O)
                assert result_chances(Difficulty.HARD, player_o, lost, solver)[Player.X] == 1

    assert total == mistake
    assert float(result_chances(Difficulty.HARD, player_o, solver=solver)[Player.X]) == pytest.approx(x_wins, abs=5e-4)
