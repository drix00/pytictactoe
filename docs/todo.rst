To do
=====

Suggested tasks that are not done yet. The pull request that does a task also removes it from this
page.

Larger boards
-------------

The goal of version 0.5.0 is to play and study square boards from 3 x 3 to 5 x 5, with the number of marks in
a row that wins as a separate setting. The 3 x 3 game stays the default and does not change. The tasks are
in order, with one pull request for each.

A trial solver, which is not in the project, gave these results. It only finds who wins, and not in how many
moves, which takes longer:

- 4 x 4 with 4 in a row is a draw with perfect play, solved in 0.2 s;
- 4 x 4 and 5 x 5 with 3 in a row are always won by X, which is found at once;
- 5 x 5 with 4 in a row was not solved after 50 s and 6 million positions;
- 5 x 5 with 5 in a row was not tried.

These choices are suggestions, to confirm before starting:

- The winning length goes from 3 to the size of the board, and is the full row when the size changes. The
  window says that X wins with perfect play where this is known.
- On a board that it cannot solve, Hard answers within about 1 second and may lose, and the window says so.
- A prediction that is not certain is shown as "not known", and its move never gets a ``?``.
- The possible games under the mouse are shown only when few enough cells are empty to count them quickly.

.. todo::

   ``feature/board-size``: give a size and a winning length to ``Board`` and ``Game``, calculate the lines, and
   replace every use of ``BOARD_SIZE``. All the results of the 3 x 3 board must stay identical.

.. todo::

   ``feature/size-notation``: end a position with the winning length if it is not the full row, such as
   ``5/5/5/5/5 X 4``, and add the tags ``Size`` and ``Line`` to the game logs. The old positions and logs must
   still be read. See the :doc:`notation <notation>`.

.. todo::

   ``feature/fast-solver``: write a faster solver, with compact positions, fewer useless moves and the
   symmetries, and with a limit on the time or the number of moves. It says if its answer is certain. Compare
   it with the current solver on the 5478 positions of the 3 x 3 board, and with the draw of the 4 x 4 board.
   This is the uncertain task: if 5 x 5 is too slow in Python, Hard looks fewer moves ahead. Check the
   measured times before the next tasks.

.. todo::

   ``feature/size-levels``: make the four levels play on every size, with the limit for Hard. The exact chances
   between the levels stay for the 3 x 3 board only.

.. todo::

   ``feature/gui-board-size``: add the size and the winning length to the settings of the window, and save them
   like the others. A change starts a new round and resets the score. The 5 x 5 board must fit on the
   screen, and the calculation must not freeze the window.

.. todo::

   ``docs/larger-boards``: describe the sizes in the user guide, accept them in ``pytictactoe-analyze``, and add
   the results to the page about the mathematics.
