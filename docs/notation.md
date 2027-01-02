# Notation

The engine can write and read the cells, the positions and the games as text. The notation is similar
to the one of chess, except for the rows, which follow the convention of NumPy: they are counted from 0
at the top.

## Cells

The letter is the column, from the left, and the number is the row, from the top:

```text
     a   b   c
0   a0 | b0 | c0
   ----+----+----
1   a1 | b1 | c1
   ----+----+----
2   a2 | b2 | c2
```

The cell `c0` is the one at `array[0, 2]` in a NumPy array, and at `(0, 2)` in the engine.

## Positions

A position is similar to the FEN notation of chess. It has the rows from the top, separated by a slash,
then the player whose turn it is. A number is a count of empty cells.

For example, `X1O/1X1/3 O` is this position, in which O plays next:

```text
 X |   | O
---+---+---
   | X |
---+---+---
   |   |
```

The empty board is `3/3/3 X`. A position that no game can give is refused, such as one with two more X
than O.

## Games

A game log is similar to the PGN format of chess. It has a line for each tag, then the moves and the
result. Each number is followed by a move of X and a move of O, and `#` marks the winning move:

```text
[X "You"]
[O "Computer"]
[Result "1-0"]

1. a0 b0 2. b1 c2 3. a2 a1 4. c0# 1-0
```

With a `Solver`, `format_log` also writes `?` after each mistake, which is a move that gives a worse
result if both players then play their best. A win that only takes longer is not a mistake. In this
game, O loses because of the first reply:

```text
1. a0 b0? 2. b1 c2 3. a2 a1 4. c0# 1-0
```

The marks `?` are optional, but a log with wrong or missing ones among them is refused.

The result is `1-0` if X wins, `0-1` if O wins, `1/2-1/2` for a draw, and `*` if the game is not
finished. A log is refused if a move is against the rules, or if the result is not the one of the moves.

## Use in Python

```python
from pytictactoe.engine import format_position, parse_log

log = parse_log("1. a0 b0 2. b1 *")
game = log.replay()
print(format_position(game.board))  # XO1/1X1/3 O
```

The solver predicts the result of a position with perfect play:

```python
from pytictactoe.engine import GameLog, Solver, format_cell, format_log

solver = Solver()
print(solver.predict(game.board))  # Prediction(winner=<Player.X: 'X'>, moves_left=4)
print([format_cell(cell) for cell in solver.best_moves(game.board)])  # ['c2']
print(format_log(GameLog(game.moves), solver))  # 1. a0 b0? 2. b1 *
```
