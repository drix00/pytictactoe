# Changelog

The notable changes of each version, the most recent first. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the version numbers follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- The option *Statistics* in the window, which shows the result of a move before you play it, when the mouse
  is over its cell.

## [0.4.0] - 2027-01-01

### Added

- A notation for the cells, the positions and the games, similar to the one of chess, in the engine.
- A solver, in the engine, that predicts the result of any position with perfect play, and finds the best
  moves and the mistakes. A game log can mark the mistakes with `?`.
- The list and the count of all the games and positions, with their symmetries, and the exact chances of
  each result between two levels of the computer, in the engine.
- The command `pytictactoe-analyze`, to study a position, a game or the whole game in the terminal.
- In the window, the moves of the round and the prediction of its result, which are hidden by default, and
  buttons to copy or save the game.
- A page of the documentation that explains the mathematics of the game.

### Changed

- In the engine, `Solver.best_moves` replaces the function `best_moves`, and `choose_move` refuses a player
  whose turn it is not.

## [0.3.0] - 2027-01-01

### Added

- Two medium difficulties: one only sees the wins and the blocks, and the other is sometimes wrong.
- The opponent, the difficulty, the mark, and the size and position of the window are kept for the next
  session.
- The steps to release a new version, in the README.

## [0.2.0] - 2027-01-01

### Added

- Play against the computer: choose the opponent, the difficulty and your mark at the top of the window.
- Two difficulties: Easy plays at random, and Hard never loses.
- `pytictactoe.__version__` and the other information of the project, read from `pyproject.toml`.
- A changelog, and a page of tasks to do in the documentation.
- Checks of the code with flake8, pylint, ty and pyright.

### Changed

- A change of the opponent, the difficulty or the mark starts a new round and resets the score.
- The documentation opens on the README, which replaces the separate page of the rules.

## [0.1.0] - 2026-12-29

### Added

- Tic-Tac-Toe for two players on the same computer, in a Qt window that shows whose turn it is, the
  result, the winning line and the score.
- Game engine in pure Python, independent of the window.
- Documentation with the rules, a user guide, the architecture and the API reference.

[Unreleased]: https://github.com/drix00/pytictactoe/compare/v0.4.0...HEAD
[0.4.0]: https://github.com/drix00/pytictactoe/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/drix00/pytictactoe/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/drix00/pytictactoe/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/drix00/pytictactoe/releases/tag/v0.1.0
