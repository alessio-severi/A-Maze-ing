# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Keyboard input for ``graphics``.

The class ``Keyboard`` reads the keys that ``Key`` names and builds the
function that the parameter ``event`` of ``pyplot.show`` and of
``FuncAnimation`` expects. It works on POSIX systems and on Windows. The
exceptions are ``KeyboardError`` and its subclasses ``KeyboardTypeError`` and
``KeyboardValueError``.
"""

from .key_dataset import Key
from .keyboard import Keyboard
from .keyboard_exceptions import (KeyboardError, KeyboardTypeError,
                                  KeyboardValueError)


__all__ = ["Key", "Keyboard", "KeyboardError",
           "KeyboardTypeError", "KeyboardValueError"]
