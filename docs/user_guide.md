# User guide

## Install and start

```{include} ../README.md
:start-after: "## Installation"
:end-before: "## Running the application"
```

Start the game with:

```shell
uv run pytictactoe
```

## Choose the opponent

The settings are at the top of the window:

- **Opponent:** another player on the same computer, which is the default, or the computer.
- **Difficulty:** how well the computer plays.
  - *Easy* plays at random.
  - *Medium (wins and blocks)* completes its line or blocks yours, and plays at random otherwise. It
    only sees the next move, so you can beat it with two threats at once.
  - *Medium (sometimes wrong)* plays like *Hard*, but one time in four it plays at random.
  - *Hard* never loses, so your best result is a draw.
- **You play:** your mark against the computer. X always starts, so the computer plays first if you
  choose O.

A change of any setting starts a new round and resets the score.

The settings, the options of the game log, and the size and the position of the window, are kept for the next time you start the
game. They are in the file `pytictactoe.ini`, which you can delete to get the default ones again:

- Windows: `%APPDATA%\pytictactoe\pytictactoe.ini`
- Linux and macOS: `~/.config/pytictactoe/pytictactoe.ini`

## Play

```{image} images/win.png
:alt: Game window in which the person has won against the computer, with a highlighted line
:width: 400px
```

- The text at the top says whose turn it is, then who won or that the round is a draw.
- Click an empty cell to place your mark. Clicks on an occupied cell, or after the end of the
  round, do nothing.
- The winning line is highlighted in green.
- The computer plays after a short pause. Clicks are ignored during its turn.
- **New Game** starts another round, in which X plays first. A round that you abandon is not
  counted.
- The score is shown under the board. It is lost when you change a setting or close the
  window.

## Follow and save the game

```{image} images/log.png
:alt: Game window with the moves of the round, the predicted result and the statistics of a cell
:width: 400px
```

Three options under the score show more about the round. They are off by default:

- **Moves:** the moves of the round, in the [notation](notation.md) of the project.
- **Prediction:** the result if both players play their best from now on. If the moves are also shown, a
  `?` marks each mistake. It gives hints, so you may prefer to use it after the round.
- **Statistics:** what happens if you play in the cell under the mouse, or in the one that you reach with the
  Tab key, whichever you did last. The first line is the result if both players then play their best. The
  second line is the share of all the possible games, with good and bad moves, that each player wins. It is
  not your chance to win. Nothing is shown during the turn of the computer.

Two buttons keep the game, with the names of the players and its result:

- **Copy the game** puts the log in the clipboard.
- **Save the game** writes it in a text file, which the command `pytictactoe-analyze game` can
  [study](analysis.md).

The mistakes are marked in the log only if the prediction is shown.

## Use another Qt binding

The game uses PySide6 unless the `QT_API` environment variable is set. QtPy also accepts `pyqt5`,
`pyqt6` and `pyside2`, if the binding is installed. Only PySide6 is tested.
