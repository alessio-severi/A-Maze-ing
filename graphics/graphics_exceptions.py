# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Exceptions raised by ``graphics``.

The classes are declared as follows::

    GraphicsError(Exception)
    GraphicsTypeError(GraphicsError, TypeError)
    GraphicsValueError(GraphicsError, ValueError)
    GraphicsRestrictValueError(GraphicsValueError)
    TerminalError(GraphicsError)
    TerminalSizeError(TerminalError)

Consequently:

* ``except GraphicsError`` catches every error that the package reports
  explicitly;
* ``GraphicsTypeError`` is also a ``TypeError``, and
  ``GraphicsValueError`` and ``GraphicsRestrictValueError`` are also a
  ``ValueError``, so callers that are unaware of this package can still
  handle the failures with the built-in exceptions;
* ``TerminalError`` and ``TerminalSizeError`` are neither a
  ``TypeError`` nor a ``ValueError``: they depend on the terminal in
  use, not on the value of an argument.
"""


# GraphicsError.__doc__
class GraphicsError(Exception):
    """Base exception for the graphics package.

    Every error that the package reports explicitly derives from this class.
    """


class GraphicsTypeError(GraphicsError, TypeError):
    """Raised when a graphics argument has an invalid type.

    It is also a built-in ``TypeError``. Numbers are checked by their exact
    type: a ``bool`` is rejected wherever an ``int`` or a ``float`` is
    required.
    """


class GraphicsValueError(GraphicsError, ValueError):
    """Raised when a graphics argument has an invalid value.

    It is also a built-in ``ValueError``. It is raised as well when an
    operation is requested in a state that does not allow it, for instance
    drawing a figure that has no drawing area (see ``Axes`` and ``Figure``).
    """


class GraphicsRestrictValueError(GraphicsValueError):
    """Raised when a value does not satisfy the restrict mode.

    It is a ``GraphicsValueError``. In the restrict mode a value must be one of
    those of the corresponding preset of ``graphics_utils.presets``. The error
    is raised when a value is not one of them, or when the mode is requested
    but ``graphics_utils`` is not installed.
    """


class TerminalError(GraphicsError):
    """Raised when the terminal cannot be used as the package requires.

    On POSIX systems it is raised when standard input is not a terminal, which
    the canvas of a ``Figure`` needs in order to determine the aspect ratio of
    a character cell.
    """


class TerminalSizeError(TerminalError):
    """Raised when the terminal is too small for the figure.

    The size that the terminal must have is described in the notes of
    ``Figure``. The error is also raised if the terminal becomes too narrow
    while ``Figure.show`` or a ``FuncAnimation`` waits for ``event``.

    It is a ``TerminalError``.
    """
