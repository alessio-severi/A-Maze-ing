# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Keys that ``Keyboard`` recognises."""

from enum import Enum, auto


class Key(Enum):
    """Keys that ``Keyboard`` recognises.

    The enumeration is meant to be extended. At present the members are
    ``SPACE``, the space bar, and ``LEFT``, ``RIGHT``, ``UP`` and ``DOWN``,
    the arrow keys. ``NONE`` stands for no key: no key has been pressed, or
    the key is not one of the others.

    Notes
    -----
    Adding a member does not make ``Keyboard`` recognise the key:
    ``Keyboard.get_key`` must be extended as well.
    """

    SPACE = auto()
    LEFT = auto()
    RIGHT = auto()
    UP = auto()
    DOWN = auto()
    NONE = auto()
