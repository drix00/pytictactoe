# PyTicTacToe

A Tic-Tac-Toe game for two players on the same computer, or for one player against the computer,
written in Python with a Qt GUI.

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

## Running the application

From the project folder:

```shell
uv run pytictactoe
```

or, equivalently:

```shell
uv run python -m pytictactoe
```

Click an empty cell to place your mark. The winning line is highlighted, and **New Game** starts
another round. To play against the computer, change the opponent at the top of the window, then choose
the difficulty and your mark. The [user guide](https://github.com/drix00/pytictactoe/blob/main/docs/user_guide.md)
gives the details.

## Running the tests

Run all the tests:

```shell
uv run pytest
```

Add the coverage report:

```shell
uv run pytest --cov=pytictactoe
```

Run only the tests of the game engine, or only those of the GUI:

```shell
uv run pytest tests/engine
uv run pytest tests/gui
```

## Checking the code

Check the style with [flake8](https://flake8.pycqa.org/), as in the continuous integration:

```shell
uv run flake8 pytictactoe tests
```

flake8 runs these tools, and its settings are in `setup.cfg`:

- `pycodestyle`: the PEP 8 style;
- `pyflakes`: mistakes, such as unused imports;
- `mccabe`: functions that are too complex;
- `flake8-docstrings`: missing or badly formatted docstrings;
- `pep8-naming`: the names of the classes, functions and variables;
- `flake8-annotations`: missing type hints.

Look for mistakes and code that is hard to maintain with [pylint](https://pylint.readthedocs.io/),
whose settings are also in `setup.cfg`:

```shell
uv run pylint pytictactoe tests
```

Check the types with [ty](https://docs.astral.sh/ty/), whose settings are in `pyproject.toml`:

```shell
uv run ty check
```

Check them also with [pyright](https://microsoft.github.io/pyright/), which is strict for the
`pytictactoe` package. Its settings are in `pyproject.toml` too:

```shell
uv run pyright
```

From time to time, look for other type errors with [mypy](https://mypy-lang.org/). It is not a
dependency of the project, and it does not have to pass:

```shell
uv run --with mypy mypy --strict --always-false=PYQT5 --always-false=PYSIDE2 --always-false=PYQT6 --always-true=PYSIDE6 pytictactoe
```

## Generating the documentation

The documentation is written with [Sphinx](https://www.sphinx-doc.org/). uv installs the tools it
needs from the `docs` dependency group:

```shell
uv run --group docs sphinx-build -W -b html docs docs/_build/html
```

Then open `docs/_build/html/index.html` in a browser. The `-W` option makes the build fail on any
warning, as in the continuous integration.

## Changes

The [changelog](https://github.com/drix00/pytictactoe/blob/main/CHANGELOG.md) lists the changes of each
version. Add each new change that matters to the users or the developers to its *Unreleased* section,
and give this section the version number and the date when you release it.

## License

MIT License, see [LICENSE](https://github.com/drix00/pytictactoe/blob/main/LICENSE).
