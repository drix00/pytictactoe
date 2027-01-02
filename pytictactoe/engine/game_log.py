#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Log of a game, similar to the PGN format of chess.

.. py:currentmodule:: pytictactoe.engine.game_log
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
import re
from dataclasses import dataclass, field

# Third party modules.

# Local modules.

# Project modules.
from pytictactoe.engine.board import Board, Cell, Player
from pytictactoe.engine.game import Game, GameStatus, InvalidMoveError
from pytictactoe.engine.notation import NotationError, format_cell, parse_cell
from pytictactoe.engine.solver import Solver

# Globals and constants variables.
RESULT_TAG = "Result"

TAG_NAME_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9_]*")

TAG_PATTERN = re.compile(rf'\[({TAG_NAME_PATTERN.pattern}) "((?:[^"\\]|\\["\\])*)"\]')


@dataclass(frozen=True)
class GameLog:
    """
    Moves of a game, with information about it.

    :param moves: the cells played from the empty board, in order.
    :param tags: the information, such as the name of the players, without the result, which comes
        from the moves.
    """

    moves: tuple[Cell, ...]
    tags: dict[str, str] = field(default_factory=dict[str, str])

    def replay(self) -> Game:
        """
        Play the moves in a new game.

        :return: the game after the last move.
        :raises NotationError: if a move is against the rules.
        """
        game = Game()
        for number, cell in enumerate(self.moves, start=1):
            try:
                game.play(*cell)
            except InvalidMoveError as error:
                raise NotationError(f"Move {number} is not valid: {error}") from error
        return game


def format_log(log: GameLog, solver: Solver | None = None) -> str:
    """
    Write a game log.

    :param log: the log.
    :param solver: used to mark the mistakes with ``?``, or None to not mark them.
    :return: a line for each tag, then the numbered moves and the result.
    :raises NotationError: if a move is against the rules, or if a tag could not be read back.
    """
    game = log.replay()
    for name, value in log.tags.items():
        if name == RESULT_TAG or TAG_NAME_PATTERN.fullmatch(name) is None or len(value.splitlines()) > 1:
            raise NotationError(f"The tag {name!r} is not valid.")
    lines = [_format_tag(name, value) for name, value in (*log.tags.items(), (RESULT_TAG, _result(game)))]
    return "\n".join((*lines, "", _format_moves(game, solver), ""))


def format_moves(log: GameLog, solver: Solver | None = None) -> str:
    """
    Write the moves of a game log, without its tags.

    :param log: the log.
    :param solver: used to mark the mistakes with ``?``, or None to not mark them.
    :return: the numbered moves and the result, on one line.
    :raises NotationError: if a move is against the rules.
    """
    return _format_moves(log.replay(), solver)


def parse_log(text: str) -> GameLog:
    """
    Read a game log.

    :param text: the log, as written by :py:func:`format_log`. The spaces and the lines between the
        moves are free, and the tags can be missing. If some mistakes are marked, all of them must be.
    :return: the log.
    :raises NotationError: if the text is wrong, or does not describe a game that follows the rules.
    """
    tags: dict[str, str] = {}
    words: list[str] = []
    for line in filter(None, map(str.strip, text.splitlines())):
        if words or not line.startswith("["):
            words += line.split()
            continue
        match = TAG_PATTERN.fullmatch(line)
        if match is None or match[1] in tags:
            raise NotationError(f"The line {line!r} is not a valid tag, or is repeated.")
        tags[match[1]] = re.sub(r"\\(.)", r"\1", match[2])

    # The numbers, the mistakes, the winning move and the result are checked by writing the moves again.
    moves = tuple(parse_cell(word.removesuffix("#").removesuffix("?")) for word in words[:-1] if not word.endswith("."))
    saved_result = tags.pop(RESULT_TAG, None)
    log = GameLog(moves, tags)
    game = log.replay()
    written = " ".join(words)
    expected = _format_moves(game, Solver() if "?" in written else None)
    if written != expected:
        raise NotationError(f"The moves are not written as expected: {expected!r}.")
    if saved_result not in (None, _result(game)):
        raise NotationError(f"The result {saved_result!r} is not the one of the moves.")
    return log


def _result(game: Game) -> str:
    """
    Write the result of a game.

    :param game: the game.
    :return: the points of X and O, or a star if the game is not finished.
    """
    if game.winner is not None:
        return "1-0" if game.winner is Player.X else "0-1"
    return "1/2-1/2" if game.status is GameStatus.DRAW else "*"


def _format_tag(name: str, value: str) -> str:
    """
    Write a tag.

    :param name: the name.
    :param value: the value, in which the quotes and the backslashes are escaped.
    :return: the line of the tag.
    """
    escaped = re.sub(r'(["\\])', r"\\\1", value)
    return f'[{name} "{escaped}"]'


def _format_moves(game: Game, solver: Solver | None) -> str:
    """
    Write the moves and the result of a game.

    :param game: the game.
    :param solver: used to find the mistakes, or None to not mark them.
    :return: the moves, with a number before each move of X, ``?`` after a mistake and ``#`` after a
        winning move.
    """
    words: list[str] = []
    board = Board()
    for index, cell in enumerate(game.moves):
        if index % 2 == 0:
            words.append(f"{index // 2 + 1}.")
        mistake = solver is not None and solver.is_mistake(board, cell)
        words.append(format_cell(cell) + ("?" if mistake else ""))
        board = board.after(cell, board.next_player())
    if game.winner is not None:
        words[-1] += "#"
    return " ".join((*words, _result(game)))
