# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Exceptions raised by ``Keyboard``.

The classes are declared as follows::

    KeyboardError(Exception)
    KeyboardTypeError(KeyboardError, TypeError)
    KeyboardValueError(KeyboardError, ValueError)

Consequently:

* ``except KeyboardError`` catches every error that ``Keyboard`` reports
  explicitly;
* ``KeyboardTypeError`` is also a ``TypeError`` and ``KeyboardValueError``
  is also a ``ValueError``, so callers that are unaware of this package can
  still handle the failures with the built-in exceptions.
"""


class KeyboardError(Exception):
    """Base exception for ``Keyboard``.

    Every error that ``Keyboard`` reports explicitly derives from this class.
    It is raised, on POSIX systems, when standard input is not a terminal.
    """


class KeyboardTypeError(KeyboardError, TypeError):
    """Raised when a ``Keyboard`` argument has an invalid type.

    It is also a built-in ``TypeError``.
    """


class KeyboardValueError(KeyboardError, ValueError):
    """Raised when a ``Keyboard`` argument has an invalid value.

    It is also a built-in ``ValueError``.
    """
