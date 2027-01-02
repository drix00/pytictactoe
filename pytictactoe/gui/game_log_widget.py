#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Widget to show, copy and save the log of the game.

.. py:currentmodule:: pytictactoe.gui.game_log_widget
.. moduleauthor:: Hendrix Demers <hendrix.demers@mail.mcgill.ca>
"""

# Copyright 2027 Hendrix Demers
#
# Licensed under the MIT License. See the LICENSE file in the project root.
# SPDX-License-Identifier: MIT

# Standard library modules.
from pathlib import Path

# Third party modules.
from qtpy.QtCore import QSettings, Qt
from qtpy.QtWidgets import (
    QApplication, QCheckBox, QFileDialog, QHBoxLayout, QLabel, QMessageBox, QPushButton, QVBoxLayout, QWidget,
)

# Local modules.

# Project modules.
from pytictactoe.engine import GameLog, Solver, format_log, format_moves

# Globals and constants variables.


class GameLogWidget(QWidget):
    """
    Moves and prediction of the round, which the person can show, and buttons to keep the game.

    The widget saves which information is shown.
    """

    def __init__(self, parent: QWidget | None = None, storage: QSettings | None = None) -> None:
        """
        Create the widget for a game without moves, with the saved options.

        :param parent: the parent widget, if any.
        :param storage: where the options are saved, or None to not save them.
        """
        super().__init__(parent)
        self._log = GameLog(())
        # The same solver is used for all the rounds, because it remembers the positions.
        self._solver = Solver()
        self.label = QLabel(self)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.moves_box = self._create_box("&Moves", "log/moves", storage)
        self.prediction_box = self._create_box("&Prediction", "log/prediction", storage)
        self.copy_button = QPushButton("&Copy the game", self)
        self.save_button = QPushButton("&Save the game...", self)
        # pylint does not see that the compiled Qt signals have a connect method.
        self.copy_button.clicked.connect(self._copy)  # pylint: disable=no-member
        self.save_button.clicked.connect(self._save)  # pylint: disable=no-member

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.label)
        row = QHBoxLayout()
        row.addWidget(self.moves_box)
        row.addWidget(self.prediction_box)
        row.addStretch()
        row.addWidget(self.copy_button)
        row.addWidget(self.save_button)
        layout.addLayout(row)
        self._refresh()

    def show_log(self, log: GameLog) -> None:
        """
        Show another game, or the same one after a move.

        :param log: the log of the game.
        """
        self._log = log
        self._refresh()

    def log_text(self) -> str:
        """
        Write the log to copy or save.

        :return: the log, in which the mistakes are marked only if the prediction is shown.
        """
        return format_log(self._log, self._shown_solver())

    def _create_box(self, title: str, key: str, storage: QSettings | None) -> QCheckBox:
        """
        Create an option with its saved value.

        :param title: text of the option, with its keyboard shortcut.
        :param key: name of the option in the storage.
        :param storage: where the option is saved, or None to not save it.
        :return: the check box, which is not checked by default.
        """
        box = QCheckBox(title, self)
        # A value read from the file is a text, and a damaged one must not check the box.
        box.setChecked(storage is not None and str(storage.value(key)).lower() == "true")

        def on_change(checked: bool) -> None:
            """
            Save the new value and show the information.

            :param checked: True if the information must be shown.
            """
            if storage is not None:
                storage.setValue(key, checked)
            self._refresh()

        # pylint does not see that the compiled Qt signals have a connect method.
        box.toggled.connect(on_change)  # pylint: disable=no-member
        return box

    def _shown_solver(self) -> Solver | None:
        """
        Get the solver, unless its answers would reveal a hint.

        :return: the solver if the prediction is shown, or else None.
        """
        return self._solver if self.prediction_box.isChecked() else None

    def _refresh(self) -> None:
        """Show the information that the person asks for, and enable the buttons after the first move."""
        lines: list[str] = []
        if self.moves_box.isChecked():
            lines.append(format_moves(self._log, self._shown_solver()))
        if self.prediction_box.isChecked():
            board = self._log.replay().board
            title = "Result" if board.is_over() else "With perfect play"
            lines.append(f"{title}: {self._solver.predict(board)}")
        self.label.setText("\n".join(lines))
        self.label.setVisible(bool(lines))
        for button in (self.copy_button, self.save_button):
            button.setEnabled(bool(self._log.moves))

    def _copy(self) -> None:
        """Put the log in the clipboard."""
        QApplication.clipboard().setText(self.log_text())

    def _save(self) -> None:
        """Write the log in the file that the person chooses."""
        name, _ = QFileDialog.getSaveFileName(self, "Save the game", "game.txt", "Text files (*.txt)")
        if not name:
            return
        try:
            Path(name).write_text(self.log_text(), encoding="utf-8")
        except OSError as error:
            QMessageBox.warning(self, "Save the game", f"The game could not be saved.\n\n{error}")
