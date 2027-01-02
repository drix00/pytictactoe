# Architecture

The game has two packages, and the dependency goes only one way: the GUI uses the engine, and the
engine does not know that the GUI exists. The module `pytictactoe.analysis`, which is the command
`pytictactoe-analyze`, also uses only the engine, so it does not load Qt.

`pytictactoe.engine`
: The rules, in pure Python. `Board` stores the marks and finds the winning line. `Game` manages the
  turns, refuses invalid moves and gives the result. `Solver` predicts the
  result of any position. `choose_move` chooses a cell for the computer, but does not play it. A test
  checks that the engine does not load Qt.

`pytictactoe.gui`
: The Qt window. `BoardWidget` shows the cells and reports the clicks. `SettingsWidget` gives the
  opponent, and `ScoreLabel` keeps the score. `GameLogWidget` shows the
  moves, the prediction and the statistics, and copies or saves the game. `MainWindow` connects them to the engine.

## What happens on a click

1. `BoardWidget` emits `cell_clicked` with the row and the column.
2. `MainWindow` calls `Game.play`.
3. If the move is against the rules, `Game` raises `InvalidMoveError` and the window ignores the
   click.
4. Otherwise, the window adds the result to the score if the round is over, and shows the new state of the
   game.

## When the computer plays

After each move and each new round, `MainWindow` checks if it is the turn of the computer. If so, it
starts a timer, and ignores the clicks until the computer has played. At the end of the pause, it
gives a copy of the board to `choose_move`, and plays the answer with `Game.play`, like a click. A new
round or a changed setting stops the timer, so that a late move is never played in the wrong round.

The GUI never decides if a move is valid or who won, so another interface can use the engine as it is.

## How a position is solved

`Solver` uses the minimax algorithm: it plays all the possible moves until the end, and supposes that
each player chooses the best one for them. A quick win is better than a late one, and a late loss is
better than a quick one. It remembers the positions already solved, because many games share them: the
empty board needs 5478 positions instead of about 550 000. The Hard level plays the moves it finds.

This works because the board is small. A larger one will need a limit on the number of moves to look at.

## How the games are counted

`all_games` lists the games one by one, which is slow because there are 255 168 of them. `count_games`
gives the same totals much faster: it counts the ways to finish from each position only once.

`result_chances` works in the same way, with the exact probability of each move. These probabilities come
from `move_chances`, which `choose_move` also uses, so the chances are always those of the real levels.

Nothing is saved on the disk. `Solver` and `GameCounter` remember the positions that they have already
studied while the window is open, so the statistics of a cell are ready when the mouse reaches it.

## Saved settings

`open_storage` opens an INI file with `QSettings`. `SettingsWidget` reads its values from it, and saves
each change by the name of the choice, such as `MEDIUM_BLOCKS`, so that its text can change in another
version. Unknown values are ignored. `main` saves the geometry of the window when the game is closed.
The tests use a temporary file, and a `MainWindow` created without storage saves nothing.

## Qt binding

The code imports Qt only through QtPy. QtPy tries PyQt5 first, so `pytictactoe.gui` sets `QT_API` to
`pyside6` before the first Qt import, unless it is already set.
