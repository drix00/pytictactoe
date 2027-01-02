#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the game rules.

.. py:currentmodule:: tests.engine.test_game
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
import subprocess
import sys

# Third party modules.
import pytest

# Local modules.

# Project modules.
from pytictactoe.engine import Game, GameStatus, InvalidMoveError, Player

# Globals and constants variables.
Moves = list[tuple[int, int]]

X_WINS: Moves = [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2)]

O_WINS: Moves = [(0, 0), (1, 0), (0, 1), (1, 1), (2, 2), (1, 2)]

DRAW: Moves = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 0), (1, 2), (2, 1), (2, 0), (2, 2)]

X_WINS_ON_NINTH_MOVE: Moves = [
    (0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 1), (2, 0), (2, 2),
]


def play(moves: Moves) -> Game:
    """
    Play moves in a new game.

    :param moves: cells to play, in order.
    :return: the game after the last move.
    """
    game = Game()
    for row, column in moves:
        game.play(row, column)
    return game


def test_new_game() -> None:
    """X starts, and the game is in progress."""
    game = Game()

    assert game.current_player is Player.X
    assert game.status is GameStatus.IN_PROGRESS
    assert game.winner is None
    assert game.winning_line is None


def test_players_alternate() -> None:
    """Each valid move places the mark of the player and gives the turn to the other."""
    game = Game()

    game.play(0, 0)
    assert game.mark_at(0, 0) is Player.X
    assert game.current_player is Player.O

    game.play(1, 1)
    assert game.mark_at(1, 1) is Player.O
    assert game.current_player is Player.X


@pytest.mark.parametrize(
    ("moves", "winner", "line"),
    [
        (X_WINS, Player.X, ((0, 0), (0, 1), (0, 2))),
        (O_WINS, Player.O, ((1, 0), (1, 1), (1, 2))),
        (X_WINS_ON_NINTH_MOVE, Player.X, ((0, 0), (1, 1), (2, 2))),
    ],
)
def test_win(moves: Moves, winner: Player, line: tuple[tuple[int, int], ...]) -> None:
    """
    A complete line wins, also when it fills the board.

    :param moves: cells to play, in order.
    :param winner: the expected winner.
    :param line: the expected winning line.
    """
    game = play(moves[:-1])
    assert game.status is GameStatus.IN_PROGRESS

    game.play(*moves[-1])

    assert game.status is GameStatus.WON
    assert game.winner is winner
    assert game.winning_line == line


def test_draw() -> None:
    """A full board without a line is a draw."""
    game = play(DRAW)

    assert game.status is GameStatus.DRAW
    assert game.winner is None
    assert game.winning_line is None


@pytest.mark.parametrize(("row", "column"), [(0, 0), (3, 0), (0, -1)])
def test_invalid_move_does_not_change_the_turn(row: int, column: int) -> None:
    """
    After an occupied or out-of-range cell, the same player must still play.

    :param row: row of the invalid move.
    :param column: column of the invalid move.
    """
    game = play([(0, 0)])

    with pytest.raises(InvalidMoveError):
        game.play(row, column)

    assert game.current_player is Player.O
    assert game.mark_at(0, 0) is Player.X
    assert game.status is GameStatus.IN_PROGRESS


@pytest.mark.parametrize("moves", [X_WINS, DRAW])
def test_no_move_after_the_end(moves: Moves) -> None:
    """
    No move is accepted after a win or a draw.

    :param moves: cells that end the game.
    """
    game = play(moves)
    status = game.status

    with pytest.raises(InvalidMoveError, match="over"):
        game.play(2, 2)

    assert game.status is status


@pytest.mark.parametrize("moves", [[(0, 0)], X_WINS, O_WINS, DRAW])
def test_reset(moves: Moves) -> None:
    """
    A reset gives an empty board with X to play, from any state.

    :param moves: cells played before the reset.
    """
    game = play(moves)

    game.reset()

    assert all(game.mark_at(row, column) is None for row in range(3) for column in range(3))
    assert game.current_player is Player.X
    assert game.status is GameStatus.IN_PROGRESS
    assert game.winning_line is None


def test_engine_does_not_load_qt() -> None:
    """The engine must stay usable without a GUI."""
    # A new interpreter is needed because pytest-qt already loaded Qt in this one.
    code = (
        "import sys, pytictactoe.engine; "
        "print([n for n in sys.modules if n.split('.')[0] in ('qtpy', 'PySide6', 'shiboken6')])"
    )

    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)

    assert result.stdout.strip() == "[]"


def test_board_is_a_copy() -> None:
    """The board shows the marks, but it cannot be used to play against the rules."""
    game = play([(0, 0)])

    game.board.place(1, 1, Player.X)

    assert game.board.get(0, 0) is Player.X
    assert game.mark_at(1, 1) is None


def test_moves_are_remembered() -> None:
    """Only the valid moves are kept, in order, until the reset."""
    game = play([(0, 0), (1, 1)])
    with pytest.raises(InvalidMoveError):
        game.play(1, 1)
    assert game.moves == ((0, 0), (1, 1))

    game.reset()
    assert game.moves == ()
