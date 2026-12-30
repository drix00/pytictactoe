# Architecture

The game has two packages, and the dependency goes only one way: the GUI uses the engine, and the
engine does not know that the GUI exists.

`pytictactoe.engine`
: The rules, in pure Python. `Board` stores the marks and finds the winning line. `Game` manages the
  turns, refuses invalid moves and gives the result. A test checks that the engine does not load Qt.

`pytictactoe.gui`
: The Qt window. `BoardWidget` shows the cells and reports the clicks. `MainWindow` connects it to
  the engine, and keeps the score.

## What happens on a click

1. `BoardWidget` emits `cell_clicked` with the row and the column.
2. `MainWindow` calls `Game.play`.
3. If the move is against the rules, `Game` raises `InvalidMoveError` and the window ignores the
   click.
4. Otherwise, the window updates the score if the round is over, and shows the new state of the
   game.

The GUI never decides if a move is valid or who won. Another interface, or a computer opponent, can
use the engine as it is.

## Qt binding

The code imports Qt only through QtPy. QtPy tries PyQt5 first, so `pytictactoe.gui` sets `QT_API` to
`pyside6` before the first Qt import, unless it is already set.
