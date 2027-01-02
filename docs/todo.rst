To do
=====

Suggested tasks that are not done yet. The pull request that does a task also removes it from this
page.

.. todo::

   Play on square boards from 3 x 3 to 5 x 5. The size is a setting of the window, and the positions of the
   :doc:`notation <notation>` already have room for it. The lines, the solver and the documentation must
   not suppose that the board has 3 rows.

.. todo::

   Choose how many marks in a row win, separately from the size of the board, such as 4 in a row on a 5 x 5
   board. The notation of a position has to give this number, because it changes the result.

.. todo::

   Limit the number of moves that the solver looks ahead on the larger boards, where it cannot look at all the
   positions. The Hard level could then lose, and the prediction would not always be certain: the window
   and the documentation have to say so.
