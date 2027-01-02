# Mathematics of the game

Tic-Tac-Toe is a [solved game](https://en.wikipedia.org/wiki/Solved_game): the result of any position is
known if both players play their best. This page explains how the numbers of the project are obtained. Most
of them are printed by the [command](analysis.md) `pytictactoe-analyze statistics`. The tests check the
numbers of the 3 × 3 board.

## Count the games

A game is a sequence of moves. If the players always filled the nine cells, there would be
$9! = 362\,880$ games. There are fewer, because a game stops as soon as a player has a line:

| Moves | Winner | Games |
|---|---|---|
| 5 | X | 1 440 |
| 6 | O | 5 328 |
| 7 | X | 47 952 |
| 8 | O | 72 576 |
| 9 | X | 81 792 |
| 9 | draw | 46 080 |
| | **total** | **255 168** |

The shortest games can be counted by hand:

- **5 moves:** X fills one of the 8 lines, in $3!$ orders. O plays two of the 6 other cells, in
  $6 \times 5$ ways. The number of games is $8 \times 3! \times 30 = 1\,440$.
- **6 moves:** O fills a line, and X has three of the 6 other cells, which gives $\binom{6}{3} = 20$
  choices. X must not have a line too, because the game would have stopped before. Beside a row or a
  column, two of the 20 choices are lines. Beside a diagonal, there is none. The number of games is
  $(6 \times 18 + 2 \times 20) \times 3! \times 3! = 5\,328$.

For the draws, only 16 full boards have no line. X can place their 5 marks in $5!$ orders, and O their 4
marks in $4!$ orders, so there are $16 \times 5! \times 4! = 46\,080$ games.

The other numbers come from the program, which plays all the games.

## Count the positions

Different orders of the same moves give the same position. Each cell is empty, X or O, so there are at most
$3^9 = 19\,683$ ways to fill the board. Since X starts and the players alternate, a position with $k$
marks has $\lceil k/2 \rceil$ X and $\lfloor k/2 \rfloor$ O. Their number is at most

$$
\binom{9}{k} \binom{k}{\lfloor k/2 \rfloor}
$$

in which the first factor chooses the marked cells, and the second one the cells of O. Some of these
positions cannot be reached, because the game would have stopped before:

| Marks | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| At most | 1 | 9 | 72 | 252 | 756 | 1 260 | 1 680 | 1 260 | 630 | 126 | 6 046 |
| Reached | 1 | 9 | 72 | 252 | 756 | 1 260 | 1 520 | 1 140 | 390 | 78 | **5 478** |

Of these positions, 958 are the end of a game.

## Use the symmetries

A position stays the same problem if the board is turned or reflected. There are 8 symmetries: 4 rotations,
including the one that changes nothing, and 4 reflections. The number of different positions is not
$5\,478 / 8$, because some positions are their own image. Burnside's lemma gives the right number: it is the
average, over the symmetries, of the number of positions that each one leaves unchanged.

| Symmetry | How many | Unchanged positions for each |
|---|---|---|
| No change | 1 | 5 478 |
| Quarter turn, in each direction | 2 | 6 |
| Half turn | 1 | 42 |
| Reflection that exchanges the left and the right, or the top and the bottom | 2 | 136 |
| Reflection across a diagonal | 2 | 158 |

$$
\frac{5\,478 + 2 \times 6 + 42 + 2 \times 136 + 2 \times 158}{8} = \frac{6\,120}{8} = 765
$$

The program finds the same number in another way: it keeps one position of each group of symmetric ones.

## Solve a position

The minimax algorithm gives a value to each position: $+1$ if X wins, $-1$ if O wins and $0$ for a draw.
The value of a finished game is known. For the other positions, X chooses the move with the largest value,
and O the one with the smallest:

$$
v(p) =
\begin{cases}
\text{result of the game} & \text{if } p \text{ is final} \\
\max_m v(p + m) & \text{if X plays} \\
\min_m v(p + m) & \text{if O plays}
\end{cases}
$$

In this example, `XOX/OOX/3 X`, X plays next and three cells are empty:

```text
     a   b   c
0    X | O | X
    ---+---+---
1    O | O | X
    ---+---+---
2      |   |
```

- **X plays `a2`.** O can win at once in `b2`, which has the value $-1$. In `c2`, O would only draw, with the
  value $0$. O chooses the smallest, so the value of `a2` is $-1$.
- **X plays `b2`.** If O plays `a2`, X wins in `c2`, with the value $+1$. If O blocks in `c2`, the game is a
  draw, with the value $0$. The value of `b2` is $0$.
- **X plays `c2`.** The column is complete and X wins: the value is $+1$.

X chooses the largest value, so the value of the position is $+1$, and the best move is `c2`.

The program also counts the moves, to choose the quickest win and the latest loss.

## Why perfect play is a draw

**O cannot force a win.** Suppose that O had a way to always win. X could play a first move anywhere, then
follow this way as if they were the second player. If it asks for a cell that X already has, X plays anywhere
else. An additional mark is never harmful, so X would also always win, which is impossible. This argument,
called strategy stealing, needs no calculation.

**X cannot force a win either.** No such argument exists for X, and this is where the calculation is needed.
The value of the empty board is $0$, and all the first moves have this value. O has to be careful, because
only some replies keep the draw:

| First move of X | Replies of O that draw |
|---|---|
| Corner | 1 of 8: the center |
| Center | 4 of 8: the corners |
| Edge | 4 of 8: the center, the two corners beside X, and the opposite edge |

With perfect play, X wins from 2 936 of the 5 478 positions, O from 1 474, and 1 068 are draws.

## Calculate the chances

When a player does not play perfectly, the result is not certain, but its probability is. If a level plays
the move $m$ with the probability $q(m)$, the probability that X wins from a position is

$$
P(p) = \sum_m q(m) \, P(p + m)
$$

with $P = 1$ if X has won, and $P = 0$ after another end. The calculation uses fractions, so the
probabilities are exact. With two players who play at random, X wins with the probability
$737/1260 \approx 58.5\,\%$, O with $121/420 \approx 28.8\,\%$, and $8/63 \approx 12.7\,\%$ of the games
are draws.

### A surprise

When *Hard* plays X, it wins more often against *Medium (wins and blocks)* than against *Medium (sometimes
wrong)*: $77.5\,\%$ and $44.9\,\%$ of the games. The first reply explains a large part of the difference.
*Hard* opens in any cell with the same probability, because all of them have the value $0$.

- *Wins and blocks* sees neither a win nor a block after one move, so it replies at random. It goes wrong
  with 7 cells of 8 after a corner, and 4 of 8 after the center or an edge:

  $$
  \frac{4}{9} \times \frac{7}{8} + \frac{5}{9} \times \frac{4}{8} = \frac{2}{3}
  $$

- *Sometimes wrong* replies at random only one time in four, so it goes wrong with the probability
  $\frac{1}{4} \times \frac{2}{3} = \frac{1}{6}$.

After a mistake, *Hard* always wins.

## Larger boards

The numbers grow very fast with the size of the board. These are upper limits, calculated as above:

| Board | Ways to fill it | Positions, at most | Orders of the cells |
|---|---|---|---|
| 3 × 3 | 19 683 | 6 046 | $3.6 \times 10^{5}$ |
| 4 × 4 | 43 046 721 | 10 165 779 | $2.1 \times 10^{13}$ |
| 5 × 5 | $8.5 \times 10^{11}$ | $1.6 \times 10^{11}$ | $1.6 \times 10^{25}$ |

The games of a 4 × 4 board are too many to list one by one. Its positions can still be counted in millions,
and the symmetries divide them by almost 8. For a 5 × 5 board, looking at all the positions is not realistic
for this program, which will have to look only some moves ahead.
