#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the computer player.

.. py:currentmodule:: tests.engine.test_computer
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from random import Random

# Third party modules.
import pytest

# Local modules.

# Project modules.
from pytictactoe.engine import Board, Cell, Difficulty, Player, best_moves, choose_move

# Globals and constants variables.
ALL_CELLS = [(row, column) for row in range(3) for column in range(3)]


def board_from(rows: str) -> Board:
    """
    Create a board from a text.

    :param rows: three rows of X, O or a dot for an empty cell, separated by spaces.
    :return: the board.
    """
    board = Board()
    for row, marks in enumerate(rows.split()):
        for column, mark in enumerate(marks):
            if mark != ".":
                board.place(row, column, Player(mark))
    return board


def results_against_all_replies(board: Board, player: Player, computer: Player, seen: dict[str, set[str]]) -> set[str]:
    """
    Play every best move of the computer against every possible move of the opponent.

    :param board: the position to play from.
    :param player: the player whose turn it is.
    :param computer: the player who uses the best moves.
    :param seen: results of the positions already played, which many games share.
    :return: the possible results: the mark of a winner, or "draw".
    """
    line = board.winning_line()
    if line is not None:
        winner = board.get(*line[0])
        assert winner is not None
        return {winner.value}
    if board.is_full():
        return {"draw"}
    key = "".join("." if (mark := board.get(*cell)) is None else mark.value for cell in ALL_CELLS)
    if key not in seen:
        cells = best_moves(board, player) if player is computer else board.empty_cells()
        seen[key] = set()
        for cell in cells:
            after = board.copy()
            after.place(*cell, player)
            seen[key] |= results_against_all_replies(after, player.opponent, computer, seen)
    return seen[key]


@pytest.mark.parametrize("computer", list(Player))
def test_hard_never_loses(computer: Player) -> None:
    """
    No sequence of moves beats the computer, and some of them let it win.

    :param computer: the mark of the computer.
    """
    results = results_against_all_replies(Board(), Player.X, computer, {})

    assert results == {computer.value, "draw"}


@pytest.mark.parametrize(
    ("rows", "player", "expected"),
    [
        # A win now is better than blocking, or than a win later.
        ("XX. OO. ...", Player.X, (0, 2)),
        ("XX. OO. X..", Player.O, (1, 2)),
        # The opponent wins next if this cell is not blocked.
        ("XX. .O. ...", Player.O, (0, 2)),
        ("X.. .X. O..", Player.O, (2, 2)),
    ],
)
def test_hard_wins_or_blocks(rows: str, player: Player, expected: Cell) -> None:
    """
    The computer takes an immediate win, or else blocks the one of the opponent.

    :param rows: the position.
    :param player: the mark of the computer.
    :param expected: the only good cell.
    """
    board = board_from(rows)

    assert best_moves(board, player) == [expected]
    assert choose_move(board, player, Difficulty.HARD) == expected


def test_every_opening_is_equally_good() -> None:
    """Two perfect players always draw, so no first move is better than another."""
    assert best_moves(Board(), Player.X) == ALL_CELLS


def test_hard_varies_equally_good_moves() -> None:
    """All the best moves are played, and only them, so that the rounds are not always the same."""
    # X holds two opposite corners: O draws on any edge, and loses on the two free corners.
    board = board_from("X.. .O. ..X")

    moves = {choose_move(board, Player.O, Difficulty.HARD, Random(seed)) for seed in range(100)}

    assert moves == {(0, 1), (1, 0), (1, 2), (2, 1)}


def test_easy_plays_any_empty_cell() -> None:
    """Every empty cell can be chosen, even a bad one, and never an occupied one."""
    board = board_from("XX. OO. ...")

    moves = {choose_move(board, Player.X, Difficulty.EASY, Random(seed)) for seed in range(100)}

    assert moves == {(0, 2), (1, 2), (2, 0), (2, 1), (2, 2)}


@pytest.mark.parametrize(
    ("rows", "player", "expected"),
    [
        # A win is better than a block.
        ("XX. OO. ...", Player.X, {(0, 2)}),
        ("XX. OO. X..", Player.O, {(1, 2)}),
        ("XX. .O. ...", Player.O, {(0, 2)}),
        # Only one of two threats can be blocked.
        ("XX. XO. ..O", Player.O, {(0, 2), (2, 0)}),
        # Without win or block, any cell can be played, also the corners that lose here.
        ("X.. .O. ..X", Player.O, {(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)}),
    ],
)
def test_medium_wins_and_blocks(rows: str, player: Player, expected: set[Cell]) -> None:
    """
    This level only sees the next move, so it can be beaten with two threats at once.

    :param rows: the position.
    :param player: the mark of the computer.
    :param expected: all the cells that can be chosen.
    """
    board = board_from(rows)

    moves = {choose_move(board, player, Difficulty.MEDIUM_BLOCKS, Random(seed)) for seed in range(100)}

    assert moves == expected


def test_medium_is_sometimes_wrong() -> None:
    """This level plays the best move most of the time, and any cell in the other cases."""
    board = board_from("XX. OO. X.O")

    moves = [choose_move(board, Player.X, Difficulty.MEDIUM_MISTAKES, Random(seed)) for seed in range(1000)]

    assert set(moves) == set(board.empty_cells())
    # A random cell is played in a quarter of the cases, and it is the best one in a third of them.
    wrong_moves = sum(move not in best_moves(board, Player.X) for move in moves)
    assert 130 < wrong_moves < 205


@pytest.mark.parametrize("difficulty", list(Difficulty))
def test_board_is_not_changed(difficulty: Difficulty) -> None:
    """
    The computer only chooses a cell, and the game places the mark.

    :param difficulty: the difficulty under test.
    """
    board = board_from("X.. .O. ...")

    choose_move(board, Player.X, difficulty)

    assert board.empty_cells() == [cell for cell in ALL_CELLS if cell not in [(0, 0), (1, 1)]]


@pytest.mark.parametrize("difficulty", list(Difficulty))
@pytest.mark.parametrize("rows", ["XXX OO. ...", "XOX XOO OXX"])
def test_no_move_after_the_end(rows: str, difficulty: Difficulty) -> None:
    """
    There is nothing to choose after a win or a draw.

    :param rows: the final position.
    :param difficulty: the difficulty under test.
    """
    with pytest.raises(ValueError, match="over"):
        choose_move(board_from(rows), Player.O, difficulty)
