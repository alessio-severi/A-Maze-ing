# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""The "42" pattern.

``pattern_42`` is the default pattern of ``MazeGenerator.add_pattern``.
It has 24 cells, spread over a 9 x 5 bounding box that is placed at the
centre of the maze. Its coordinates are expressed in the frame of the
pattern itself: the specifications for such coordinates, and how the
maze handles them, are defined in the docstring of
``MazeGenerator.add_pattern``. Below, ``#`` marks a cell of the pattern,
``.`` a position of the bounding box that is not part of it, ``x`` grows
to the right and ``y`` upwards::

    y=5   #..#.####
    y=4   #..#....#
    y=3   ####.####
    y=2   ...#.#...
    y=1   ...#.####
          123456789  (x)

The cells are listed glyph by glyph: first the "4", then the "2".
"""

pattern_42 = (
    # 4
    (1, 5), (4, 5),
    (1, 4), (4, 4),
    (1, 3), (2, 3), (3, 3), (4, 3),
    (4, 2),
    (4, 1),

    # 2
    (6, 5), (7, 5), (8, 5), (9, 5),
    (9, 4),
    (6, 3), (7, 3), (8, 3), (9, 3),
    (6, 2),
    (6, 1), (7, 1), (8, 1), (9, 1),
)
