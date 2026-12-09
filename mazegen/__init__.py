# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Standalone maze generation and solving package.

``mazegen`` builds rectangular mazes, optionally with a pattern of cells
that cannot be visited, and solves them. It depends only on the Python
standard library and is deliberately independent of any rendering, to
remain flexible and compatible with any renderer: every geometric result
is returned as plain coordinates, made only of standard Python tuples
and numbers, so that a terminal renderer, ``matplotlib`` or any other
drawing library can use them as they are, up to a change of scale or of
axis orientation.

The public names are:

MazeGenerator
    The class that configures, generates, solves and serializes mazes.
    The module ``mazegen.maze_generator`` documents the coordinate
    conventions, the mathematical model, an overview of the algorithms
    and a summary of the text format, whose full definition is in the
    docstring of ``MazeGenerator.__str__``.
pattern_42
    Ready-made "42" pattern, the default argument of
    ``MazeGenerator.add_pattern``. It lives in the subpackage
    ``mazegen.pattern_preset``, where further patterns can be added.
MazeError, MazeTypeError, MazeValueError
    Exceptions raised for invalid arguments, or for operations requested
    in a state that does not allow them.
MazePatternError, MazePatternTypeError, MazePatternValueError
    Exceptions raised for invalid patterns. The class hierarchy is
    described in the docstring of ``mazegen.maze_exceptions``.

Examples
--------
>>> from mazegen import MazeGenerator
>>> maze = MazeGenerator(21, 11, entry=(0, 0), _exit=(20, 10), seed=42)
>>> maze.add_pattern()  # the "42" pattern, centred in the maze
>>> maze.generate("wilson")
>>> walls = maze.get_segments()  # the walls, as unit segments
>>> path = maze.solve("a_star")  # the path, as unit segments
>>> text = maze.serialize("bfs")  # the maze as text, then its solution
>>> len(text.splitlines()[-1]) == len(path)  # one letter per segment
True
"""

from .pattern_preset import pattern_42
from .maze_exceptions import (MazeError, MazePatternError,
                              MazePatternTypeError, MazePatternValueError,
                              MazeTypeError, MazeValueError)
from .maze_generator import MazeGenerator


__all__ = ["MazeGenerator", "pattern_42", "MazeError", "MazeTypeError",
           "MazeValueError", "MazePatternError", "MazePatternTypeError",
           "MazePatternValueError"]


__version__ = "1.2.0"
