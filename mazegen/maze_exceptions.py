# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Exceptions raised by ``mazegen``.

The classes are declared as follows::

    MazeError(Exception)
    MazeTypeError(MazeError, TypeError)
    MazeValueError(MazeError, ValueError)
    MazePatternError(Exception)
    MazePatternTypeError(MazePatternError, MazeTypeError)
    MazePatternValueError(MazePatternError, MazeValueError)

Consequently:

* ``except MazeError`` catches every error that the package reports
  explicitly, pattern errors included, since each of them derives from
  ``MazeTypeError`` or ``MazeValueError``;
* ``except MazePatternError`` catches pattern errors only;
* ``MazeTypeError`` is also a ``TypeError`` and ``MazeValueError`` is
  also a ``ValueError``, and the same holds for ``MazePatternTypeError``
  and ``MazePatternValueError`` respectively, so callers that are
  unaware of this package can still handle the failures with the
  built-in exceptions;
* ``MazePatternError`` itself is a grouping base class: the package
  never raises it directly, and it is not a ``MazeError``.
"""


# MazeError.__doc__
class MazeError(Exception):
    """Base exception for the maze generator.

    Every error that the package reports explicitly derives from this
    class, through ``MazeTypeError`` or ``MazeValueError``.
    """


class MazeTypeError(MazeError, TypeError):
    """Raised when a maze argument has an invalid type.

    It is also a built-in ``TypeError``. Integers are checked by their exact
    type: a ``bool`` is rejected wherever an ``int`` is required.
    """


class MazeValueError(MazeError, ValueError):
    """Raised when a maze argument has an invalid value.

    It is also a built-in ``ValueError``. It is raised as well when an
    operation is requested in a state that does not allow it, for instance
    solving a maze that has not been generated yet.
    """


class MazePatternError(Exception):
    """Base exception for pattern-related errors.

    It groups ``MazePatternTypeError`` and ``MazePatternValueError``
    and is never raised directly.
    """


class MazePatternTypeError(MazePatternError, MazeTypeError):
    """Raised when a pattern argument has an invalid type.

    It is both a ``MazePatternError`` and a ``MazeTypeError``. For instance,
    it is raised when the pattern is not a non-empty tuple of pairs of
    ``int``, or when ``included`` is not a ``bool``.
    """


class MazePatternValueError(MazePatternError, MazeValueError):
    """Raised when a pattern argument has an invalid value.

    It is both a ``MazePatternError`` and a ``MazeValueError``. For
    instance, it is raised when the smallest ``x`` or the smallest ``y`` of
    the pattern is not 1, or when the pattern, with a margin of at least one
    free cell on every side, does not fit in the maze.
    """
