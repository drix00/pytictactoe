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

## Studying the game

Tic-Tac-Toe is a solved game: the result of any position with perfect play is known. This command
predicts it, finds the mistakes of a game, and counts all the games:

```shell
uv run pytictactoe-analyze position "XO1/1X1/3 O"
uv run pytictactoe-analyze game my_game.txt
uv run pytictactoe-analyze statistics
```

The documentation describes the
[notation](https://github.com/drix00/pytictactoe/blob/main/docs/notation.md) of the positions and the
games, and the [reports](https://github.com/drix00/pytictactoe/blob/main/docs/analysis.md).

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
version. Add each new change that matters to the users or the developers to its *Unreleased* section.

## Releasing a new version

The version is only written in `pyproject.toml`; the code and the documentation read it from there.
Increase the last number (`patch`) for corrections only, and the middle one (`minor`) for new features.
These steps release version 0.3.0 as an example:

1. Create the branch of the release from an up to date `main`:

   ```shell
   git switch main
   git pull
   git switch -c release/0.3.0
   ```

2. Increase the version, which changes `pyproject.toml` and `uv.lock`:

   ```shell
   uv version --bump minor
   ```

3. In `CHANGELOG.md`, add the title `## [0.3.0] - YYYY-MM-DD`, with the date of the release, between the
   *Unreleased* title, which stays for the next changes, and the list of changes. At the end of the file,
   add the link of the new version, and make the *Unreleased* link start from `v0.3.0`.
4. Run the tests, the checks of the code and the build of the documentation, as described above.
5. Commit, push the branch, and open a pull request:

   ```shell
   git commit -a -m "Raise the version to 0.3.0"
   git push -u origin release/0.3.0
   ```

6. When the continuous integration passes, merge the pull request on GitHub, which also deletes the
   branch there. Then update `main` and delete the local branch:

   ```shell
   git switch main
   git pull --prune
   git branch -d release/0.3.0
   ```

7. Check that the continuous integration also passes on `main`, and that the changelog has the right date.
   Then create the tag and push it. Do not move a tag after it is pushed:

   ```shell
   git tag -a v0.3.0 -m "PyTicTacToe 0.3.0"
   git push origin v0.3.0
   ```

8. [Create the release on GitHub](https://github.com/drix00/pytictactoe/releases/new) from this tag, with
   the title `PyTicTacToe 0.3.0`. Use the section of the version in the changelog as the notes, followed
   by the steps to run the game and the known limits, as in the previous release.

## License

MIT License, see [LICENSE](https://github.com/drix00/pytictactoe/blob/main/LICENSE).
