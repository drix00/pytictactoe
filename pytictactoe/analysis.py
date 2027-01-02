#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Command that studies a position, a game, or the whole game of Tic-Tac-Toe.

.. py:currentmodule:: pytictactoe.analysis
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
import argparse
from collections import Counter
from collections.abc import Sequence
from itertools import product
from pathlib import Path

# Third party modules.

# Local modules.

# Project modules.
from pytictactoe.engine import (
    BOARD_SIZE, Board, Difficulty, GameLog, NotationError, Player, Prediction, Solver, all_positions, canonical,
    count_games, format_cell, format_log, format_position, parse_log, parse_position, result_chances,
)

# Globals and constants variables.
# The order of the results in the tables.
RESULTS = (Player.X, None, Player.O)


def main(arguments: Sequence[str] | None = None) -> int:
    """
    Print the report that the person asks for.

    :param arguments: the arguments of the command, or None for the ones of the terminal.
    :return: the exit code, 0 for a success. A wrong argument ends the program with the code 2.
    """
    parser = _create_parser()
    options = parser.parse_args(arguments)
    try:
        if options.report == "position":
            text = describe_position(parse_position(options.position))
        elif options.report == "game":
            # Some Windows editors add a mark at the start of the file, which this encoding removes.
            text = describe_game(parse_log(options.file.read_text(encoding="utf-8-sig")))
        else:
            text = describe_statistics()
    except UnicodeError:
        parser.error(f"{options.file} is not a text in UTF-8.")
    except (NotationError, OSError) as error:
        parser.error(str(error))
    print(text)
    return 0


def describe_position(board: Board) -> str:
    """
    Study a position.

    :param board: the position.
    :return: the board, the predicted result, the best moves, and the result after each move.
    """
    solver = Solver()
    result = _describe(solver.predict(board))
    if board.is_over():
        return f"{_draw(board)}\n\nThe game is over: {result}"
    rows = [("Move", "Result with perfect play")]
    for cell, prediction in solver.evaluate_moves(board).items():
        mark = "?" if solver.is_mistake(board, cell) else ""
        rows.append((format_cell(cell) + mark, _describe(prediction)))
    best_moves = " ".join(format_cell(cell) for cell in solver.best_moves(board))
    summary = f"{board.next_player().value} to play: {result}\nBest moves: {best_moves}"
    return "\n\n".join((_draw(board), summary, _format_table(rows)))


def describe_game(log: GameLog) -> str:
    """
    Study a game.

    :param log: the game, finished or not.
    :return: the log with its mistakes, and the predicted result after each move.
    """
    solver = Solver()
    board = Board()
    rows = [("Move", "Player", "Cell", "Result with perfect play"), ("0", "", "", _describe(solver.predict(board)))]
    for number, cell in enumerate(log.moves, start=1):
        player = board.next_player()
        mark = "?" if solver.is_mistake(board, cell) else ""
        board = board.after(cell, player)
        rows.append((str(number), player.value, format_cell(cell) + mark, _describe(solver.predict(board))))
    return f"{format_log(log, solver)}\n{_format_table(rows)}"


def describe_statistics() -> str:
    """
    Study all the games.

    :return: the number of games and positions, and the chances of each result between the levels.
    """
    solver = Solver()
    return "\n\n".join((
        _count_all(solver),
        "Chances of each result between two levels of the computer:",
        _compare_levels(solver),
    ))


def _count_all(solver: Solver) -> str:
    """
    Count the games and the positions.

    :param solver: used to predict the result of the positions.
    :return: a table with the results, and another one with the lengths of the games.
    """
    games: Counter[Player | None] = Counter()
    lengths: Counter[int] = Counter()
    for (winner, length), count in count_games().items():
        games[winner] += count
        lengths[length] += count
    positions = all_positions()
    predictions = Counter(solver.predict(board).winner for board in positions)
    unique_count = len({format_position(canonical(board)) for board in positions})

    rows: list[tuple[str, ...]] = [("", "Total", "X wins", "Draw", "O wins")]
    for name, counts in (("Games", games), ("Positions", predictions)):
        rows.append((name, str(counts.total()), *(str(counts[result]) for result in RESULTS)))
    rows.append(("Positions up to symmetry", str(unique_count), "", "", ""))
    return "\n\n".join((
        _format_table(rows),
        "The result of a position is the one with perfect play.",
        _format_table([("Moves", "Games"), *((str(length), str(lengths[length])) for length in sorted(lengths))]),
    ))


def _compare_levels(solver: Solver) -> str:
    """
    Calculate the chances of each result for all the pairs of levels.

    :param solver: used to find the best moves.
    :return: a table with a row for each pair.
    """
    rows: list[tuple[str, ...]] = [("X", "O", "X wins", "Draw", "O wins")]
    for player_x, player_o in product(Difficulty, repeat=2):
        chances = result_chances(player_x, player_o, solver=solver)
        rows.append((player_x.value, player_o.value, *(f"{float(chances[result]):.1%}" for result in RESULTS)))
    return _format_table(rows)


def _create_parser() -> argparse.ArgumentParser:
    """
    Describe the arguments of the command.

    :return: the parser of the arguments.
    """
    parser = argparse.ArgumentParser(prog="pytictactoe-analyze", description="Study the game of Tic-Tac-Toe.")
    reports = parser.add_subparsers(dest="report", required=True, metavar="report")
    position = reports.add_parser("position", help="predict the result of a position, and of each move")
    position.add_argument("position", help='the rows from the top, then the next player, such as "XO1/1X1/3 O"')
    game = reports.add_parser("game", help="find the mistakes of a game")
    game.add_argument("file", type=Path, help="a text file with the log of the game")
    reports.add_parser("statistics", help="count all the games, and compare the levels of the computer")
    return parser


def _describe(prediction: Prediction) -> str:
    """
    Describe the end of a game.

    :param prediction: the winner and the number of moves left.
    :return: a short text.
    """
    if prediction.winner is None:
        return "draw"
    if prediction.moves_left == 0:
        return f"{prediction.winner.value} won"
    plural = "" if prediction.moves_left == 1 else "s"
    return f"{prediction.winner.value} wins in {prediction.moves_left} move{plural}"


def _draw(board: Board) -> str:
    """
    Draw a position, with the names of the rows and the columns.

    :param board: the position.
    :return: the lines of the drawing.
    """
    # The first row has the letters of the columns, and the first column the numbers of the rows.
    lines = ["     " + "   ".join(format_cell((0, column))[0] for column in range(BOARD_SIZE))]
    for row in range(BOARD_SIZE):
        if row > 0:
            lines.append("    " + "+".join(["---"] * BOARD_SIZE))
        marks = (board.get(row, column) for column in range(BOARD_SIZE))
        lines.append(f"{row:<4}" + "|".join(f" {mark.value if mark else ' '} " for mark in marks))
    return "\n".join(line.rstrip() for line in lines)


def _format_table(rows: Sequence[tuple[str, ...]]) -> str:
    """
    Align the columns of a table.

    :param rows: the texts of each row, with the titles first.
    :return: the lines of the table.
    """
    widths = [max(map(len, column)) for column in zip(*rows, strict=True)]
    return "\n".join(
        "  ".join(text.ljust(width) for text, width in zip(row, widths, strict=True)).rstrip() for row in rows
    )
