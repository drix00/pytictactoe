#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the command that studies the game.

.. py:currentmodule:: tests.test_analysis
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
import subprocess
import sys
from pathlib import Path

# Third party modules.
import pytest

# Local modules.

# Project modules.
from pytictactoe.analysis import main

# Globals and constants variables.
POSITION_REPORT = """\
     a   b   c
0    X | O |
    ---+---+---
1      | X |
    ---+---+---
2      |   |

O to play: X wins in 4 moves
Best moves: c2

Move  Result with perfect play
c0    X wins in 1 move
a1    X wins in 1 move
c1    X wins in 1 move
a2    X wins in 1 move
b2    X wins in 1 move
c2    X wins in 3 moves
"""

GAME_REPORT = """\
[X "You"]
[Result "1-0"]

1. a0 b0? 2. b1 c2 3. a2 a1 4. c0# 1-0

Move  Player  Cell  Result with perfect play
0                   draw
1     X       a0    draw
2     O       b0?   X wins in 5 moves
3     X       b1    X wins in 4 moves
4     O       c2    X wins in 3 moves
5     X       a2    X wins in 2 moves
6     O       a1    X wins in 1 move
7     X       c0    X won
"""


def test_position(capsys: pytest.CaptureFixture[str]) -> None:
    """
    The report has the board, the prediction and the result of each move.

    :param capsys: pytest fixture that captures the printed text.
    """
    assert main(["position", "XO1/1X1/3 O"]) == 0

    assert capsys.readouterr().out == POSITION_REPORT


def test_mistakes_of_a_position(capsys: pytest.CaptureFixture[str]) -> None:
    """
    The moves that give a worse result are marked.

    :param capsys: pytest fixture that captures the printed text.
    """
    main(["position", "XX1/OO1/3 X"])

    lines = capsys.readouterr().out.splitlines()
    assert "X to play: X wins in 1 move" in lines
    assert lines[-5:] == [
        "c0    X won", "c1?   draw", "a2?   O wins in 1 move", "b2?   O wins in 1 move", "c2?   O wins in 1 move",
    ]


@pytest.mark.parametrize(("position", "result"), [("XXX/OO1/3 O", "X won"), ("XOX/XOO/OXX O", "draw")])
def test_final_position(capsys: pytest.CaptureFixture[str], position: str, result: str) -> None:
    """
    There is no move to study after the end.

    :param capsys: pytest fixture that captures the printed text.
    :param position: the notation of the final position.
    :param result: the expected result.
    """
    assert main(["position", position]) == 0

    assert capsys.readouterr().out.splitlines()[-1] == f"The game is over: {result}"


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig"])
def test_game(capsys: pytest.CaptureFixture[str], tmp_path: Path, encoding: str) -> None:
    """
    The report has the log with the mistakes, and the prediction after each move.

    :param capsys: pytest fixture that captures the printed text.
    :param tmp_path: pytest fixture with a temporary folder.
    :param encoding: with or without the mark that some Windows editors add at the start of a file.
    """
    path = tmp_path / "game.txt"
    path.write_text('[X "You"]\n\n1. a0 b0 2. b1 c2 3. a2 a1 4. c0# 1-0\n', encoding=encoding)

    assert main(["game", str(path)]) == 0

    assert capsys.readouterr().out == GAME_REPORT


def test_statistics(capsys: pytest.CaptureFixture[str]) -> None:
    """
    The report has the known totals, and a line for each pair of levels.

    :param capsys: pytest fixture that captures the printed text.
    """
    assert main(["statistics"]) == 0

    lines = [" ".join(line.split()) for line in capsys.readouterr().out.splitlines()]
    for expected in (
        "Games 255168 131184 46080 77904",
        "Positions 5478 2936 1068 1474",
        "Positions up to symmetry 765",
        "9 127872",
        "Easy Easy 58.5% 12.7% 28.8%",
        "Hard Medium (wins and blocks) 77.5% 22.5% 0.0%",
        "Hard Hard 0.0% 100.0% 0.0%",
    ):
        assert any(line.startswith(expected) for line in lines), expected
    assert sum(line.endswith("%") for line in lines) == 16


def read_error(arguments: list[str], capsys: pytest.CaptureFixture[str]) -> str:
    """
    Run the command with wrong arguments.

    :param arguments: the arguments of the command.
    :param capsys: pytest fixture that captures the printed text.
    :return: the message, which replaces the report.
    """
    with pytest.raises(SystemExit) as error:
        main(arguments)

    captured = capsys.readouterr()
    assert error.value.code == 2
    assert captured.out == ""
    return captured.err


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        (["position", "XXX/OOO/3 X"], "after the end"),
        (["game", "missing_file.txt"], "missing_file.txt"),
        ([], "required"),
    ],
)
def test_wrong_arguments(capsys: pytest.CaptureFixture[str], arguments: list[str], message: str) -> None:
    """
    A mistake of the person gives a short reason, and not the trace of an exception.

    :param capsys: pytest fixture that captures the printed text.
    :param arguments: the arguments of the command.
    :param message: a part of the reason.
    """
    assert message in read_error(arguments, capsys)


@pytest.mark.parametrize(("content", "message"), [(b"1. a0 a0 *", "already occupied"), (b"\xff\xfe1\x00", "UTF-8")])
def test_wrong_log(capsys: pytest.CaptureFixture[str], tmp_path: Path, content: bytes, message: str) -> None:
    """
    The reason is also given for the content of the file.

    :param capsys: pytest fixture that captures the printed text.
    :param tmp_path: pytest fixture with a temporary folder.
    :param content: the content of the file.
    :param message: a part of the reason.
    """
    path = tmp_path / "game.txt"
    path.write_bytes(content)

    assert message in read_error(["game", str(path)], capsys)


def test_command_does_not_load_qt() -> None:
    """The command also works on a computer without a display."""
    code = (
        "import sys; from pytictactoe.analysis import main; main(['position', '3/3/3 X']); "
        "print([n for n in sys.modules if n.split('.')[0] in ('qtpy', 'PySide6', 'shiboken6')])"
    )

    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)

    assert result.stdout.splitlines()[-1] == "[]"
