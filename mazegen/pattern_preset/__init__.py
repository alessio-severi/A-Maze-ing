# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Collection of ready-made patterns for ``MazeGenerator.add_pattern``.

Every pattern lives in its own module and is re-exported here. A pattern
is a plain ``tuple`` of ``(x, y)`` cell coordinates (see
``MazeGenerator.add_pattern`` for the exact convention), so new patterns
are added by creating a module with such a tuple and exporting it from
this package; no other change is required.

The available patterns are:

pattern_42
    The digits "4" and "2", 24 cells in a 9 x 5 bounding box.
"""

from .PATTERN_42 import pattern_42


__all__ = ["pattern_42"]
