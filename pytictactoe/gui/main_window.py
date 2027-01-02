#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Main window: settings, board, status, score and New Game button.

.. py:currentmodule:: pytictactoe.gui.main_window
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2026 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.

# Third party modules.
from qtpy.QtCore import QSettings, Qt, QTimer
from qtpy.QtWidgets import QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget

# Local modules.

# Project modules.
from pytictactoe.engine import BOARD_SIZE, Game, GameLog, GameStatus, InvalidMoveError, Player, choose_move
from pytictactoe.gui.board_widget import BoardWidget
from pytictactoe.gui.game_log_widget import GameLogWidget
from pytictactoe.gui.score_label import ScoreLabel
from pytictactoe.gui.settings_widget import SettingsWidget

# Globals and constants variables.

# An immediate answer would make it hard to see what the computer played.
COMPUTER_DELAY_MS = 500


# The window needs an attribute for each of its widgets, which is not a sign of a class that does too much.
class MainWindow(QMainWindow):  # pylint: disable=too-many-instance-attributes
    """Window that sends the clicks to the game engine and shows its state."""

    def __init__(self, parent: QWidget | None = None, storage: QSettings | None = None) -> None:
        """
        Create the window with a new round and no score.

        :param parent: the parent widget, if any.
        :param storage: where the settings are saved, or None to not save them.
        """
        super().__init__(parent)
        self._game = Game()

        self.computer_timer = QTimer(self)
        self.computer_timer.setSingleShot(True)
        self.computer_timer.setInterval(COMPUTER_DELAY_MS)
        # pylint does not see that the compiled Qt signals have a connect method.
        self.computer_timer.timeout.connect(self._play_computer)  # pylint: disable=no-member

        self.settings = SettingsWidget(storage=storage)
        self.settings.changed.connect(self._change_settings)
        self.status_label = QLabel()
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("font-size: 24px;")
        self.board = BoardWidget()
        self.board.cell_clicked.connect(self._play_person)
        self.board.pointed_cell_changed.connect(self._show_statistics)
        self.score_label = ScoreLabel()
        self.game_log = GameLogWidget(storage=storage)
        self.game_log.options.changed.connect(self._show_statistics)
        self.new_game_button = QPushButton("&New Game")
        # pylint does not see that the compiled Qt signals have a connect method.
        self.new_game_button.clicked.connect(self._start_new_game)  # pylint: disable=no-member

        self.setWindowTitle("Tic-Tac-Toe")
        self._create_layout()
        self._reset_score()
        # With the saved settings, the computer may have to play first.
        self._continue_round()

    def _create_layout(self) -> None:
        """Stack the widgets, and give the extra space to the board."""
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addWidget(self.settings)
        layout.addWidget(self.status_label)
        layout.addWidget(self.board, stretch=1)
        layout.addWidget(self.score_label)
        layout.addWidget(self.game_log)
        layout.addWidget(self.new_game_button)
        self.setCentralWidget(central)

    def _play_person(self, row: int, column: int) -> None:
        """
        Play a clicked cell, unless it is the turn of the computer.

        :param row: row of the clicked cell, from 0 to 2.
        :param column: column of the clicked cell, from 0 to 2.
        """
        if not self._is_computer_turn():
            self._play(row, column)

    def _play_computer(self) -> None:
        """Play the move chosen by the computer."""
        self._play(*choose_move(self._game.board, self._game.current_player, self.settings.difficulty))

    def _play(self, row: int, column: int) -> None:
        """
        Play a move for the current player.

        :param row: row of the cell, from 0 to 2.
        :param column: column of the cell, from 0 to 2.
        """
        try:
            self._game.play(row, column)
        except InvalidMoveError:
            # The status already says whose turn it is or who won.
            return
        self._update_score()
        self._continue_round()

    def _is_computer_turn(self) -> bool:
        """
        Check who plays next.

        :return: True if the round is in progress and the computer plays next.
        """
        return self._game.status is GameStatus.IN_PROGRESS and self._game.current_player is self.settings.computer

    def _continue_round(self) -> None:
        """Show the game, and let the computer play after a pause if it is its turn."""
        self._refresh()
        if self._is_computer_turn():
            self.computer_timer.start()

    def _change_settings(self) -> None:
        """Start a new round without score, to not mix the results against different opponents."""
        self._reset_score()
        self._start_new_game()

    def _reset_score(self) -> None:
        """Forget the results of the previous rounds."""
        # The person is first against the computer, whatever their mark.
        players = sorted(Player, key=lambda player: player is self.settings.computer)
        self.score_label.reset({player: self._name(player) for player in players})

    def _start_new_game(self) -> None:
        """Start a new round and keep the score."""
        # A waiting move of the computer belongs to the previous round.
        self.computer_timer.stop()
        self._game.reset()
        self._continue_round()

    def _update_score(self) -> None:
        """Count the round if the last move ended it."""
        if self._game.status is not GameStatus.IN_PROGRESS:
            self.score_label.add_result(self._game.winner)

    def _refresh(self) -> None:
        """Show the state of the game."""
        for row in range(BOARD_SIZE):
            for column in range(BOARD_SIZE):
                self.board.set_mark(row, column, self._game.mark_at(row, column))
        self.board.highlight(self._game.winning_line)
        self.status_label.setText(self._status_text())
        self.game_log.show_log(GameLog(self._game.moves, self._log_tags()))
        self._show_statistics()

    def _show_statistics(self) -> None:
        """Show the statistics of the cell that the person points at, if they can play."""
        self.game_log.point_at(None if self._is_computer_turn() else self.board.pointed_cell)

    def _log_tags(self) -> dict[str, str]:
        """
        Name the players in the game log.

        :return: the name for each mark, with the level of the computer, or nothing with two persons.
        """
        computer = self.settings.computer
        if computer is None:
            return {}
        names = {computer: f"{self._name(computer)}, {self.settings.difficulty.value}"}
        return {player.value: names.get(player, self._name(player)) for player in Player}

    def _name(self, player: Player) -> str:
        """
        Name a player.

        :param player: the player.
        :return: the mark with two persons, otherwise "You" or "Computer".
        """
        if self._is_you(player):
            return "You"
        return "Computer" if player is self.settings.computer else player.value

    def _is_you(self, player: Player) -> bool:
        """
        Check if a player is the only person in the round.

        :param player: the player.
        :return: True for the person who plays against the computer, False with two persons.
        """
        return self.settings.computer is player.opponent

    def _status_text(self) -> str:
        """
        Describe the state of the round.

        :return: the result, or whose turn it is.
        """
        if self._game.winner is not None:
            return "You win!" if self._is_you(self._game.winner) else f"{self._name(self._game.winner)} wins!"
        if self._game.status is GameStatus.DRAW:
            return "Draw!"
        player = self._game.current_player
        return "Your turn" if self._is_you(player) else f"{self._name(player)} to play"
