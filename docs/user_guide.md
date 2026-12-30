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

## Play

```{image} images/win.png
:alt: Game window in which X has won with a highlighted diagonal
:width: 400px
```

- The text at the top says whose turn it is, then who won or that the round is a draw.
- Click an empty cell to place your mark. Clicks on an occupied cell, or after the end of the
  round, do nothing.
- The winning line is highlighted in green.
- **New Game** starts another round, in which X plays first. A round that you abandon is not
  counted.
- The score is shown under the board. It is lost when you close the window.

## Use another Qt binding

The game uses PySide6 unless the `QT_API` environment variable is set. QtPy also accepts `pyqt5`,
`pyqt6` and `pyside2`, if the binding is installed. Only PySide6 is tested.
