To do
=====

Suggested tasks that are not done yet. The pull request that does a task also removes it from this
page.

.. todo::

   Test :py:func:`pytictactoe.time_function`, and describe its parameter and its return value in its
   docstring.

.. todo::

   Move two tests from ``tests/gui/test_app.py`` to the files that match the tested modules, which
   have no test yet: the one of ``python -m pytictactoe`` to ``tests/test___main__.py``, and the one of
   the default Qt binding to ``tests/gui/test_gui.py``.

.. todo::

   Allow the name ``O`` (E741) only on its line in ``pytictactoe/engine/board.py``, instead of in the
   whole project in ``setup.cfg``. ``pycodestyle`` ignores ``# noqa`` for this code, so this needs
   another tool, such as ``flake8``.
