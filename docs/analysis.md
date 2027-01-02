# Analysis

The command `pytictactoe-analyze` studies the game in the terminal, without opening the window. The
positions and the games are written in the [notation](notation.md) of the project. Perfect play means that
both players always choose one of their best moves.

## Position

```shell
uv run pytictactoe-analyze position "XO1/1X1/3 O"
```

```text
     a   b   c
0    X | O |
    ---+---+---
1      | X |
    ---+---+---
2      |   |

O to play: X wins in 4 moves
Best moves: c2

Move  Result with perfect play
c0    X wins in 1 move
a1    X wins in 1 move
c1    X wins in 1 move
a2    X wins in 1 move
b2    X wins in 1 move
c2    X wins in 3 moves
```

The number of moves counts both players. The best moves are the quickest wins, or else the draws, or else
the latest losses. A `?` marks a mistake, which is a move that gives a worse result. There is none here,
because O has already lost.

## Game

Write the log of the game in a text file, then give its name:

```shell
uv run pytictactoe-analyze game my_game.txt
```

```text
[X "You"]
[O "Computer"]
[Result "1-0"]

1. a0 b0? 2. b1 c2 3. a2 a1 4. c0# 1-0

Move  Player  Cell  Result with perfect play
0                   draw
1     X       a0    draw
2     O       b0?   X wins in 5 moves
3     X       b1    X wins in 4 moves
4     O       c2    X wins in 3 moves
5     X       a2    X wins in 2 moves
6     O       a1    X wins in 1 move
7     X       c0    X won
```

The first reply of O is the mistake that loses the game: the only good one is in the center.

## Statistics

```shell
uv run pytictactoe-analyze statistics
```

```text
                          Total   X wins  Draw   O wins
Games                     255168  131184  46080  77904
Positions                 5478    2936    1068   1474
Positions up to symmetry  765

The result of a position is the one with perfect play.

Moves  Games
5      1440
6      5328
7      47952
8      72576
9      127872

Chances of each result between two levels of the computer:

X                         O                         X wins  Draw    O wins
Easy                      Easy                      58.5%   12.7%   28.8%
Easy                      Medium (wins and blocks)  6.1%    23.9%   70.0%
Easy                      Medium (sometimes wrong)  13.5%   20.6%   66.0%
Easy                      Hard                      0.0%    22.3%   77.7%
Medium (wins and blocks)  Easy                      89.6%   9.1%    1.3%
Medium (wins and blocks)  Medium (wins and blocks)  31.1%   51.5%   17.4%
Medium (wins and blocks)  Medium (sometimes wrong)  33.9%   54.2%   11.9%
Medium (wins and blocks)  Hard                      0.0%    83.5%   16.5%
Medium (sometimes wrong)  Easy                      89.5%   5.5%    5.0%
Medium (sometimes wrong)  Medium (wins and blocks)  49.1%   29.3%   21.6%
Medium (sometimes wrong)  Medium (sometimes wrong)  35.5%   45.4%   19.1%
Medium (sometimes wrong)  Hard                      0.0%    74.7%   25.3%
Hard                      Easy                      96.8%   3.2%    0.0%
Hard                      Medium (wins and blocks)  77.5%   22.5%   0.0%
Hard                      Medium (sometimes wrong)  44.9%   55.1%   0.0%
Hard                      Hard                      0.0%    100.0%  0.0%
```

The chances are calculated from the probability of each move, and not simulated. The symmetric positions,
which are the same one after a rotation or a reflection, can be counted as one.
