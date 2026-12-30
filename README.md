# PyTicTacToe

A Tic-Tac-Toe game for two players on the same computer, written in Python with a Qt GUI.

## Rules of the game

1. The game is played by two players on a grid of 3 rows and 3 columns, which starts empty.
2. One player uses the mark **X** and the other uses the mark **O**.
3. **X always plays first**, in every round. The players then alternate turns.
4. On their turn, a player puts one mark in an empty cell. A player cannot pass, use an occupied
   cell, or move or remove a mark.
5. **Win:** the first player with three of their marks in a line wins. The line can be a row,
   a column or a diagonal, so there are 8 possible winning lines.
6. **Draw:** if all 9 cells are filled and no player has a line, nobody wins.
7. The round ends as soon as there is a win or a draw. No more marks can be placed.

For example, X wins this round with the diagonal from the top left to the bottom right:

```text
 X | O | O
---+---+---
   | X |
---+---+---
   |   | X
```

## Installation

You need [uv](https://docs.astral.sh/uv/). The project requires Python 3.15 or newer, which uv
downloads if it is missing.

```shell
git clone https://github.com/drix00/pytictactoe.git
cd pytictactoe
uv sync
```

The GUI uses [QtPy](https://github.com/spyder-ide/qtpy), with PySide6 as the default Qt binding.

## Playing

```shell
uv run pytictactoe
```

`uv run python -m pytictactoe` does the same. Click an empty cell to place your mark. The winning
line is highlighted, and **New Game** starts another round. The score is kept until you close the
window; a round that you abandon is not counted.

## Development

Run the tests with the coverage report:

```shell
uv run pytest --cov=pytictactoe
```

Build the documentation, then open `docs/_build/html/index.html`:

```shell
uv run --group docs sphinx-build -W -b html docs docs/_build/html
```

## License

MIT License, see [LICENSE](LICENSE).
