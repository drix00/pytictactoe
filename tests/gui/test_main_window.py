#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests of the main window, played with mouse clicks.

.. py:currentmodule:: tests.gui.test_main_window
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from pathlib import Path

# Third party modules.
import pytest
from pytestqt.qtbot import QtBot
from qtpy.QtCore import QEvent, QPointF, QSettings, Qt
from qtpy.QtGui import QEnterEvent
from qtpy.QtWidgets import QApplication

# Local modules.

# Project modules.
from pytictactoe.engine import Difficulty
from pytictactoe.gui.main_window import MainWindow

# Globals and constants variables.
Moves = list[tuple[int, int]]

X_WINS: Moves = [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2)]

O_WINS: Moves = [(0, 0), (1, 0), (0, 1), (1, 1), (2, 2), (1, 2)]

# The computer plays only when a test asks for it, so the tests do not depend on timing.
LONG_DELAY_MS = 60_000

DRAW: Moves = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 0), (1, 2), (2, 1), (2, 0), (2, 2)]


@pytest.fixture
def window(qtbot: QtBot) -> MainWindow:
    """
    Create a visible main window.

    :param qtbot: pytest-qt fixture that closes the window after the test.
    :return: the window, with a new round.
    """
    main_window = MainWindow()
    qtbot.addWidget(main_window)
    main_window.show()
    return main_window


def click(qtbot: QtBot, window: MainWindow, moves: Moves) -> None:
    """
    Click on cells.

    :param qtbot: pytest-qt fixture that sends the clicks.
    :param window: the window to click on.
    :param moves: cells to click, in order.
    """
    for row, column in moves:
        qtbot.mouseClick(window.board.button(row, column), Qt.MouseButton.LeftButton)


def marks(window: MainWindow) -> str:
    """
    Read the marks shown on the board.

    :param window: the window to read.
    :return: nine characters, row by row, with a dot for each empty cell.
    """
    return "".join(
        window.board.button(row, column).text() or "." for row in range(3) for column in range(3)
    )


def highlighted(window: MainWindow) -> Moves:
    """
    Find the highlighted cells.

    :param window: the window to read.
    :return: the cells, row by row.
    """
    return [
        (row, column)
        for row in range(3)
        for column in range(3)
        if window.board.is_highlighted(row, column)
    ]


def test_new_window(window: MainWindow) -> None:
    """The window opens on an empty board with X to play and no score."""
    assert marks(window) == "........."
    assert window.status_label.text() == "X to play"
    assert window.score_label.text() == "X: 0   O: 0   Draws: 0"
    assert highlighted(window) == []


def test_clicks_alternate_marks(qtbot: QtBot, window: MainWindow) -> None:
    """The marks appear where the players click, and the status names the next player."""
    click(qtbot, window, [(0, 2)])
    assert marks(window) == "..X......"
    assert window.status_label.text() == "O to play"

    click(qtbot, window, [(2, 0)])
    assert marks(window) == "..X...O.."
    assert window.status_label.text() == "X to play"


def test_click_on_occupied_cell_is_ignored(qtbot: QtBot, window: MainWindow) -> None:
    """The mark and the turn do not change."""
    click(qtbot, window, [(1, 1), (1, 1)])

    assert marks(window) == "....X...."
    assert window.status_label.text() == "O to play"


@pytest.mark.parametrize(
    ("moves", "status", "score", "line"),
    [
        (X_WINS, "X wins!", "X: 1   O: 0   Draws: 0", [(0, 0), (0, 1), (0, 2)]),
        (O_WINS, "O wins!", "X: 0   O: 1   Draws: 0", [(1, 0), (1, 1), (1, 2)]),
        (DRAW, "Draw!", "X: 0   O: 0   Draws: 1", []),
    ],
)
def test_end_of_round(
    qtbot: QtBot, window: MainWindow, moves: Moves, status: str, score: str, line: Moves
) -> None:
    """
    The result, the score and the winning line are shown.

    :param qtbot: pytest-qt fixture that sends the clicks.
    :param window: the window under test.
    :param moves: cells that end the round.
    :param status: the expected status text.
    :param score: the expected score text.
    :param line: the expected highlighted cells.
    """
    click(qtbot, window, moves)

    assert window.status_label.text() == status
    assert window.score_label.text() == score
    assert highlighted(window) == line


def test_clicks_after_the_end_are_ignored(qtbot: QtBot, window: MainWindow) -> None:
    """A finished round does not change and is counted only once."""
    click(qtbot, window, X_WINS)
    before = marks(window)

    click(qtbot, window, [(2, 2), (0, 0)])

    assert marks(window) == before
    assert window.score_label.text() == "X: 1   O: 0   Draws: 0"


def test_new_game_keeps_the_score(qtbot: QtBot, window: MainWindow) -> None:
    """New Game clears the board and the highlight, and the score adds up over rounds."""
    click(qtbot, window, X_WINS)
    qtbot.mouseClick(window.new_game_button, Qt.MouseButton.LeftButton)

    assert marks(window) == "........."
    assert highlighted(window) == []
    assert window.status_label.text() == "X to play"
    assert window.score_label.text() == "X: 1   O: 0   Draws: 0"

    click(qtbot, window, DRAW)
    assert window.score_label.text() == "X: 1   O: 0   Draws: 1"


def test_new_game_during_a_round_does_not_count(qtbot: QtBot, window: MainWindow) -> None:
    """An abandoned round is not a win, a loss or a draw."""
    click(qtbot, window, [(0, 0)])
    qtbot.mouseClick(window.new_game_button, Qt.MouseButton.LeftButton)

    assert marks(window) == "........."
    assert window.status_label.text() == "X to play"
    assert window.score_label.text() == "X: 0   O: 0   Draws: 0"


def choose_computer(window: MainWindow, mark: str, difficulty: str = "Hard") -> None:
    """
    Start a round against the computer.

    :param window: the window to change.
    :param mark: the mark of the person.
    :param difficulty: the difficulty to choose.
    """
    window.computer_timer.setInterval(LONG_DELAY_MS)
    window.settings.difficulty_box.setCurrentText(difficulty)
    window.settings.mark_box.setCurrentText(mark)
    window.settings.opponent_box.setCurrentText("Computer")


def wait_for_computer(qtbot: QtBot, window: MainWindow) -> None:
    """
    Let the computer play now, if it is its turn.

    :param qtbot: pytest-qt fixture that runs the event loop.
    :param window: the window under test.
    """
    if window.computer_timer.isActive():
        window.computer_timer.start(0)
        qtbot.waitUntil(lambda: not window.computer_timer.isActive(), timeout=5000)
        window.computer_timer.setInterval(LONG_DELAY_MS)


def test_computer_answers(qtbot: QtBot, window: MainWindow) -> None:
    """The person starts with X, then the computer places one O."""
    choose_computer(window, "X")
    assert marks(window) == "........."
    assert window.status_label.text() == "Your turn"
    assert window.score_label.text() == "You: 0   Computer: 0   Draws: 0"

    click(qtbot, window, [(1, 1)])
    assert marks(window) == "....X...."
    assert window.status_label.text() == "Computer to play"

    wait_for_computer(qtbot, window)
    assert sorted(marks(window)) == sorted("....X...O")
    assert window.status_label.text() == "Your turn"


def test_computer_starts_when_the_person_plays_o(qtbot: QtBot, window: MainWindow) -> None:
    """X always starts, also in the next round."""
    choose_computer(window, "O")
    wait_for_computer(qtbot, window)
    assert sorted(marks(window)) == sorted("X........")
    assert window.status_label.text() == "Your turn"

    qtbot.mouseClick(window.new_game_button, Qt.MouseButton.LeftButton)
    assert marks(window) == "........."
    wait_for_computer(qtbot, window)
    assert sorted(marks(window)) == sorted("X........")


def test_clicks_are_ignored_during_the_turn_of_the_computer(qtbot: QtBot, window: MainWindow) -> None:
    """The person cannot play for the computer."""
    choose_computer(window, "X")
    click(qtbot, window, [(0, 0), (2, 2)])

    assert marks(window) == "X........"
    assert window.computer_timer.isActive()


@pytest.mark.parametrize("action", ["new game", "two players"])
def test_waiting_move_is_cancelled(qtbot: QtBot, window: MainWindow, action: str) -> None:
    """
    The computer must not play in a round that started after its turn.

    :param qtbot: pytest-qt fixture that sends the clicks.
    :param window: the window under test.
    :param action: what the person does while the computer waits.
    """
    choose_computer(window, "X")
    click(qtbot, window, [(0, 0)])
    assert window.computer_timer.isActive()

    if action == "new game":
        qtbot.mouseClick(window.new_game_button, Qt.MouseButton.LeftButton)
    else:
        window.settings.opponent_box.setCurrentText("Another player")

    assert not window.computer_timer.isActive()
    assert marks(window) == "........."


@pytest.mark.parametrize(("winner", "status", "score"), [
    ("X", "You win!", "You: 1   Computer: 0   Draws: 0"),
    ("O", "Computer wins!", "You: 0   Computer: 1   Draws: 0"),
])
def test_result_against_the_computer(
    qtbot: QtBot, window: MainWindow, monkeypatch: pytest.MonkeyPatch, winner: str, status: str, score: str
) -> None:
    """
    The result names the person or the computer, which does not play after the end.

    :param qtbot: pytest-qt fixture that sends the clicks.
    :param window: the window under test.
    :param monkeypatch: pytest fixture that replaces the choices of the computer.
    :param winner: the mark that wins.
    :param status: the expected status text.
    :param score: the expected score text.
    """
    moves = X_WINS if winner == "X" else O_WINS
    answers = iter(moves[1::2])
    monkeypatch.setattr("pytictactoe.gui.main_window.choose_move", lambda *_args: next(answers))
    choose_computer(window, "X")

    for move in moves[::2]:
        click(qtbot, window, [move])
        wait_for_computer(qtbot, window)

    assert window.status_label.text() == status
    assert window.score_label.text() == score
    assert not window.computer_timer.isActive()


@pytest.mark.parametrize(("box", "text"), [("opponent_box", "Another player"), ("difficulty_box", "Easy"),
                                           ("mark_box", "O")])
def test_changed_setting_resets_the_score(qtbot: QtBot, window: MainWindow, box: str, text: str) -> None:
    """
    Results against different opponents are not mixed.

    :param qtbot: pytest-qt fixture that sends the clicks.
    :param window: the window under test.
    :param box: the setting to change.
    :param text: the new value.
    """
    click(qtbot, window, X_WINS)
    assert window.score_label.text() == "X: 1   O: 0   Draws: 0"
    choose_computer(window, "X")
    assert window.score_label.text() == "You: 0   Computer: 0   Draws: 0"

    click(qtbot, window, [(0, 0)])
    getattr(window.settings, box).setCurrentText(text)

    assert marks(window) == "........."
    assert window.score_label.text().count("0") == 3


@pytest.mark.parametrize("mark", ["X", "O"])
@pytest.mark.parametrize("difficulty", [difficulty.value for difficulty in Difficulty])
def test_whole_round_against_the_computer(qtbot: QtBot, window: MainWindow, mark: str, difficulty: str) -> None:
    """
    A round always ends, and Hard does not lose.

    :param qtbot: pytest-qt fixture that sends the clicks.
    :param window: the window under test.
    :param mark: the mark of the person, who plays the first empty cell.
    :param difficulty: the difficulty under test.
    """
    choose_computer(window, mark, difficulty)
    wait_for_computer(qtbot, window)

    while window.status_label.text() == "Your turn":
        click(qtbot, window, [divmod(marks(window).index("."), 3)])
        wait_for_computer(qtbot, window)

    results = {"Computer wins!", "Draw!"} | (set() if difficulty == "Hard" else {"You win!"})
    assert window.status_label.text() in results


def test_computer_starts_with_the_saved_settings(qtbot: QtBot, tmp_path: Path) -> None:
    """
    If the person chose O in the last session, the computer plays first without any click.

    :param qtbot: pytest-qt fixture that closes the window after the test.
    :param tmp_path: pytest fixture with a temporary folder, to not change the real settings.
    """
    storage = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    storage.setValue("game/opponent", "COMPUTER")
    storage.setValue("game/mark", "O")

    window = MainWindow(storage=storage)
    qtbot.addWidget(window)

    assert window.score_label.text() == "You: 0   Computer: 0   Draws: 0"
    assert window.status_label.text() == "Computer to play"
    wait_for_computer(qtbot, window)
    assert sorted(marks(window)) == sorted("X........")


def test_moves_are_shown(qtbot: QtBot, window: MainWindow) -> None:
    """
    The log follows the round, and a new game empties it without changing the options.

    :param qtbot: pytest-qt fixture that sends the clicks.
    :param window: the window under test.
    """
    click(qtbot, window, X_WINS)
    score = window.score_label.text()

    window.game_log.options.moves_box.setChecked(True)
    assert window.game_log.label.text() == "1. a0 a1 2. b0 b1 3. c0# 1-0"
    assert window.score_label.text() == score

    qtbot.mouseClick(window.new_game_button, Qt.MouseButton.LeftButton)
    assert window.game_log.label.text() == "*"


@pytest.mark.parametrize(
    ("mark", "names"), [("X", '[X "You"]\n[O "Computer, Hard"]\n'), ("O", '[X "Computer, Hard"]\n[O "You"]\n')]
)
def test_log_names_the_players(qtbot: QtBot, window: MainWindow, mark: str, names: str) -> None:
    """
    The log of a game against the computer says who played, and at which level.

    :param qtbot: pytest-qt fixture that sends the clicks.
    :param window: the window under test.
    :param mark: the mark of the person.
    :param names: the expected start of the log.
    """
    click(qtbot, window, [(0, 0)])
    assert window.game_log.log_text().startswith('[Result "*"]\n')

    choose_computer(window, mark)

    assert window.game_log.log_text().startswith(names)


def test_statistics_follow_the_mouse(qtbot: QtBot) -> None:
    """
    The statistics change with the cell under the mouse, and after each move.

    :param qtbot: pytest-qt fixture that sends the clicks.
    """
    # The window is not shown, so that the real mouse has no effect.
    window = MainWindow()
    qtbot.addWidget(window)
    window.game_log.options.statistics_box.setChecked(True)
    statistics = window.game_log.statistics
    center = window.board.button(1, 1)

    QApplication.sendEvent(center, QEnterEvent(QPointF(), QPointF(), QPointF()))
    assert statistics.text().startswith("b1: draw with perfect play")

    # The cell is still under the mouse, but is not empty anymore.
    click(qtbot, window, [(1, 1)])
    assert statistics.text().startswith("Point at an empty cell")

    QApplication.sendEvent(center, QEvent(QEvent.Type.Leave))
    QApplication.sendEvent(window.board.button(0, 1), QEnterEvent(QPointF(), QPointF(), QPointF()))
    assert statistics.text().startswith("b0: X wins in 5 moves with perfect play")


def test_no_statistics_during_the_turn_of_the_computer(qtbot: QtBot) -> None:
    """
    The person cannot play now, so there is no cell to study until the computer has played.

    :param qtbot: pytest-qt fixture that waits for the computer.
    """
    window = MainWindow()
    qtbot.addWidget(window)
    window.game_log.options.statistics_box.setChecked(True)
    corner = window.board.button(0, 0)
    QApplication.sendEvent(corner, QEnterEvent(QPointF(), QPointF(), QPointF()))

    choose_computer(window, "O")
    assert window.game_log.statistics.text().startswith("Point at an empty cell")

    wait_for_computer(qtbot, window)
    expected = "Point at" if corner.text() else "a0: "
    assert window.game_log.statistics.text().startswith(expected)
