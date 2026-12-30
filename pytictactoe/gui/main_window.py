#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
.. py:currentmodule:: pytictactoe.gui.main_window
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>

Main window: board, status, score and New Game button.
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.

# Third party modules.
from qtpy.QtCore import Qt
from qtpy.QtWidgets import QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget

# Local modules.

# Project modules.
from pytictactoe.engine import BOARD_SIZE, Game, GameStatus, InvalidMoveError, Player
from pytictactoe.gui.board_widget import BoardWidget

# Globals and constants variables.


class MainWindow(QMainWindow):
    """Window that sends the clicks to the game engine and shows its state."""

    def __init__(self, parent: QWidget | None = None) -> None:
        """
        Create the window with a new round and no score.

        :param parent: the parent widget, if any.
        """
        super().__init__(parent)
        self._game = Game()
        self._wins = dict.fromkeys(Player, 0)
        self._draws = 0

        self.status_label = QLabel()
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("font-size: 24px;")
        self.board = BoardWidget()
        self.board.cell_clicked.connect(self._play)
        self.score_label = QLabel()
        self.score_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.new_game_button = QPushButton("&New Game")
        self.new_game_button.clicked.connect(self._start_new_game)

        self.setWindowTitle("Tic-Tac-Toe")
        self._create_layout()
        self._refresh()

    def _create_layout(self) -> None:
        """Stack the widgets, and give the extra space to the board."""
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addWidget(self.status_label)
        layout.addWidget(self.board, stretch=1)
        layout.addWidget(self.score_label)
        layout.addWidget(self.new_game_button)
        self.setCentralWidget(central)

    def _play(self, row: int, column: int) -> None:
        """
        Play a move for the current player.

        :param row: row of the clicked cell, from 0 to 2.
        :param column: column of the clicked cell, from 0 to 2.
        """
        try:
            self._game.play(row, column)
        except InvalidMoveError:
            # The status already says whose turn it is or who won.
            return
        self._update_score()
        self._refresh()

    def _start_new_game(self) -> None:
        """Start a new round and keep the score."""
        self._game.reset()
        self._refresh()

    def _update_score(self) -> None:
        """Count the round if the last move ended it."""
        if self._game.winner is not None:
            self._wins[self._game.winner] += 1
        elif self._game.status is GameStatus.DRAW:
            self._draws += 1

    def _refresh(self) -> None:
        """Show the state of the game."""
        for row in range(BOARD_SIZE):
            for column in range(BOARD_SIZE):
                self.board.set_mark(row, column, self._game.mark_at(row, column))
        self.board.highlight(self._game.winning_line)
        self.status_label.setText(self._status_text())
        self.score_label.setText(
            f"X: {self._wins[Player.X]}   O: {self._wins[Player.O]}   Draws: {self._draws}"
        )

    def _status_text(self) -> str:
        """
        Describe the state of the round.

        :return: the result, or whose turn it is.
        """
        if self._game.winner is not None:
            return f"{self._game.winner.value} wins!"
        if self._game.status is GameStatus.DRAW:
            return "Draw!"
        return f"{self._game.current_player.value} to play"
