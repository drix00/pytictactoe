#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the game logs.

.. py:currentmodule:: tests.engine.test_game_log
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from random import Random

# Third party modules.
import pytest

# Local modules.

# Project modules.
from pytictactoe.engine import (
    Cell, Game, GameLog, GameStatus, NotationError, Player, Solver, format_log, format_moves, parse_log,
)

# Globals and constants variables.
X_WINS: tuple[Cell, ...] = ((0, 0), (0, 1), (1, 1), (2, 2), (2, 0), (1, 0), (0, 2))

X_WINS_TEXT = """\
[X "You"]
[O "Computer"]
[Result "1-0"]

1. a0 b0 2. b1 c2 3. a2 a1 4. c0# 1-0
"""

O_WINS: tuple[Cell, ...] = ((0, 0), (1, 0), (0, 1), (1, 1), (2, 2), (1, 2))

DRAW: tuple[Cell, ...] = ((0, 0), (0, 1), (0, 2), (1, 1), (1, 0), (1, 2), (2, 1), (2, 0), (2, 2))


def test_log_of_a_game() -> None:
    """The log has the players, the result, the numbered moves and the winning move."""
    log = GameLog(X_WINS, {"X": "You", "O": "Computer"})

    assert format_log(log) == X_WINS_TEXT
    assert parse_log(X_WINS_TEXT) == log


@pytest.mark.parametrize(
    ("moves", "text"),
    [
        ((), '[Result "*"]\n\n*\n'),
        (((1, 1),), '[Result "*"]\n\n1. b1 *\n'),
        (O_WINS, '[Result "0-1"]\n\n1. a0 a1 2. b0 b1 3. c2 c1# 0-1\n'),
        (DRAW, '[Result "1/2-1/2"]\n\n1. a0 b0 2. c0 b1 3. a1 c1 4. b2 a2 5. c2 1/2-1/2\n'),
    ],
)
def test_results(moves: tuple[Cell, ...], text: str) -> None:
    """
    The result comes from the moves, and a star means that the game is not finished.

    :param moves: the moves of the game.
    :param text: the expected log.
    """
    assert format_log(GameLog(moves)) == text
    assert parse_log(text) == GameLog(moves)


def test_game_gives_its_log() -> None:
    """A game remembers its moves, and the log can play it again."""
    game = Game()
    for cell in X_WINS:
        game.play(*cell)

    again = parse_log(format_log(GameLog(game.moves))).replay()

    assert again.moves == X_WINS
    assert again.status is GameStatus.WON
    assert again.winner is Player.X


def test_random_games_are_read_back() -> None:
    """Any game gives the same moves after it is written and read."""
    rng = Random(1)
    for _ in range(200):
        game = Game()
        for _ in range(rng.randrange(10)):
            if game.status is GameStatus.IN_PROGRESS:
                game.play(*rng.choice(game.board.empty_cells()))
        assert parse_log(format_log(GameLog(game.moves))).moves == game.moves


def test_tags_with_special_characters() -> None:
    """The quotes and the backslashes of a name are kept."""
    log = GameLog((), {"X": 'Ada "A" \\ Example', "O": "É. Exemple [2]"})

    assert parse_log(format_log(log)) == log


@pytest.mark.parametrize("tags", [{"Result": "1-0"}, {"two words": "a"}, {"": "a"}, {"X": "two\nlines"}])
def test_invalid_tags(tags: dict[str, str]) -> None:
    """
    A tag that could not be read back is refused. The result always comes from the moves.

    :param tags: the wrong tag.
    """
    with pytest.raises(NotationError):
        format_log(GameLog((), tags))


def test_layout_is_free() -> None:
    """The moves can be on several lines, and the result tag can be missing."""
    assert parse_log("\n1. a0 b0\n2. b1 c2 3. a2\na1 4. c0#   1-0") == GameLog(X_WINS)


@pytest.mark.parametrize(
    "text",
    [
        "",
        "1. a0",
        "1. a0 1-0",
        "1. a0 a0 *",
        "1. a0 z9 *",
        "2. a0 *",
        "a0 *",
        "1. a0 2. b0 *",
        "1. a0# *",
        "1. a0 b0 2. b1 c2 3. a2 a1 4. c0 1-0",
        "1. a0 b0 2. b1 c2 3. a2 a1 4. c0# c1 1-0",
        '[Result "0-1"]\n\n1. a0 *',
        '[X "a"]\n[X "b"]\n\n*',
        '[X a]\n\n*',
        '*\n[X "a"]',
    ],
)
def test_invalid_logs(text: str) -> None:
    """
    A log is refused if it is incomplete, or if it does not describe a real game.

    :param text: the wrong log.
    """
    with pytest.raises(NotationError):
        parse_log(text)


def test_mistakes_are_marked() -> None:
    """With a solver, a question mark follows each move that gives a worse result."""
    text = X_WINS_TEXT.replace("1. a0 b0 ", "1. a0 b0? ")

    assert format_log(GameLog(X_WINS, {"X": "You", "O": "Computer"}), Solver()) == text
    assert parse_log(text).moves == X_WINS


def test_perfect_game_has_no_mistake() -> None:
    """A draw without mistake is written in the same way with and without a solver."""
    log = GameLog(((2, 2), (1, 1), (2, 1), (2, 0), (0, 2), (1, 2), (1, 0), (0, 1), (0, 0)))

    assert format_log(log, Solver()) == format_log(log)


@pytest.mark.parametrize(
    "moves",
    ["1. a0? b0 *", "1. a0? b0? *", "1. a0 b0?? *", "1. a0 b0? 2. b1? *", "1. a0 b0? 2. c2 *"],
)
def test_wrong_mistakes_are_refused(moves: str) -> None:
    """
    If the mistakes are marked, they must be the right ones.

    :param moves: the log with wrong question marks.
    """
    with pytest.raises(NotationError):
        parse_log(moves)


def test_moves_without_tags() -> None:
    """The moves can be written alone, with or without the mistakes."""
    log = GameLog(X_WINS, {"X": "You"})

    assert format_moves(log) == "1. a0 b0 2. b1 c2 3. a2 a1 4. c0# 1-0"
    assert format_moves(log, Solver()) == "1. a0 b0? 2. b1 c2 3. a2 a1 4. c0# 1-0"
