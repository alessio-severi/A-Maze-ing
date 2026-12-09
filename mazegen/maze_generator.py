# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Maze generation, solving and serialization.

This module provides ``MazeGenerator``, a self-contained class that
builds mazes on a rectangular lattice, optionally with a pattern of
cells that cannot be visited, and solves them.

It depends only on the standard library and is deliberately independent
of any rendering, to remain flexible and compatible with any renderer.
Every geometric result is returned as plain coordinates, made only of
standard Python tuples and numbers: nothing is specific to a library or
to an output device. A terminal renderer, ``matplotlib`` or any other
drawing library can therefore use them as they are, up to a change of
scale or of axis orientation (see *Coordinate conventions* below).

Notes
-----
Coordinate conventions
^^^^^^^^^^^^^^^^^^^^^^
The maze lies in a plane equipped with a Cartesian frame ``(O; x, y)``,
with the x axis pointing east (right) and the y axis pointing north
(up). Every cell is a unit square, hence every wall has length 1.

* A *vertex* is a lattice point ``(x, y)``, with ``0 <= x <= columns``
  and ``0 <= y <= rows``.
* A *cell* is a square, hence it has an extension; it is identified by
  the vertex at the **upper-right** corner of its square. The cell with
  zero-based index ``(cx, cy)`` (with ``0 <= cx < columns`` and
  ``0 <= cy < rows``) occupies the square
  ``[cx, cx + 1] x [cy, cy + 1]`` and is identified by the vertex
  ``(cx + 1, cy + 1)``.
* The caller refers to the entry and the exit cells by a pair ``(x, y)``
  of indices in a second frame. The two frames are related by the
  transformation ``t(x, y) := (x, rows - 1 - y)``. Hence the origin of
  the second frame is represented, with respect to the first, by the
  pair of indices ``(0, rows - 1)``, with the x axis pointing east
  (right) and the y axis pointing south (down). The transformation ``t``
  is a bijection of the set of indices onto itself: the pair ``(x, y)``
  denotes the cell of zero-based index ``(cx, cy) = t(x, y)``. Since
  ``t`` is an involution, ``t(t(x, y)) = (x, y)``, the same
  transformation takes an index back to the frame of the caller. The
  cells of a pattern are given in the frame of the pattern, defined in
  ``MazeGenerator.add_pattern``.

Every geometric result is a *pair of points*, each point being a pair of
coordinates ``(x, y)`` in the plane; for instance ``((0, 1), (1, 1))``.
Its meaning depends on the result:

* walls, which are the sides of the squares of the cells, and the
  segments yielded while generating, are unit segments, horizontal or
  vertical, between two vertices;
* the entry, the exit and the cells of the pattern are returned as the
  pair of opposite vertices that identifies their square, the lower-left
  one followed by the upper-right one;
* the solution path is a sequence of unit segments, each joining the
  centres of two adjacent cells, which therefore have float coordinates.

Every pair lists its two points in lexicographic order, comparing each
point as a pair ``(x, y)``: the point with the smaller ``x`` comes first,
and the one with the smaller ``y`` when the ``x`` are equal. A given pair
therefore has a single canonical representation, independent of how it
was computed, and the output can be fed to renderers that invert or
mirror an axis without any assumption on the way a segment was traversed.

Mathematical model
^^^^^^^^^^^^^^^^^^
The geometry and the algebra of the model are based on an affine space
``E`` with group of translations a Euclidean vector space ``V`` of
dimension 2: the real vector space ``C`` of the complex numbers
(equipped with the standard scalar product, defined as the real part of
the Hermitian product, which naturally induces the norm
``||v|| := sqrt(<v, v>) = sqrt(Re(v * conj(v)))
= sqrt(Re(v)**2 + Im(v)**2) = |v|``, which allows one to define the
distance ``d(P, Q) := ||Q - P||`` between two points of ``E``, and the
angle ``theta := arccos(<v, w> / (||v|| * ||w||))`` between two non-zero
vectors), together with the properties and the usual terminology
associated with and derived from them.
Points and vectors are represented by complex numbers; the results
handed back to the caller are expressed through their real and
imaginary parts, as Cartesian coordinates. Under the identification
``z <-> (Re(z), Im(z))``, the frame ``(O; x, y)`` of *Coordinate
conventions* corresponds to the canonical frame ``(0; 1, i)`` of ``C``.

The directions East, North, West and South are encoded by the index
``d`` in ``{0, 1, 2, 3}``, in this order, and modelled by the unit
vector (versor) ``i**d`` (``i`` is the imaginary unit, ``complex(0, 1)``
in the code), that is ``1``, ``i``, ``-1`` and ``-i``. Hence:

* ``z + i**d`` is the cell adjacent to the cell ``z`` in direction ``d``:
  the side of a cell is 1, so it gives the coordinates of the next cell;
* the map ``d -> d ^ 2`` (bitwise XOR with 2) associates with each
  direction the opposite one, because ``i**(d ^ 2) == -(i**d)``;
* multiplying a vector by ``i`` rotates it by ``pi / 2``
  counter-clockwise, so a vector of direction ``d`` becomes a vector
  perpendicular to the direction ``d``.

The four walls of a cell are the sides of its square. They are indexed like
the directions: wall `w` in `{0, 1, 2, 3}` is the East, North, West or South
side of the cell `z`, that is the side that `z` and the adjacent cell
`z + i**w` have in common; the line that contains it has `i * i**w` as a
direction vector, which is perpendicular to `i**w`. The wall between two
adjacent cells is stored twice, as wall `w` of `z` and as wall `w ^ 2` of
`z + i**w`, and the two copies are always modified together.

Lattice and cell record
^^^^^^^^^^^^^^^^^^^^^^^
The lattice is a ``dict`` that maps each cell, identified by a complex
number, to its *record*: a ``list`` of four fields
``[walls, directions, position, mark]``, since they are modified in
place. Accessing a cell through its complex number is therefore an
operation of cost O(1) on average. The cells of the pattern belong to
the lattice only if they are included (see ``add_pattern``).

walls
    Four integers ``[east, north, west, south]``; 1 means that the wall
    is present, 0 that it has been removed.
directions
    Four integers in the same order; 1 means that, during the
    generation, the adjacent cell in that direction can be visited.
    Initially, this holds when that cell exists and does not belong to
    the pattern.
position
    The complex number identifying the cell.
mark
    One integer slot shared by the generation algorithms, whose initial
    value is 0. For the Algebraic Traversal it is the id of the cell,
    i.e. its rank in the order of discovery, starting from 1; for
    Wilson's algorithm it is set to 1 in the cells that belong to the
    spanning tree.

The record layout is deliberately common to the two generation
algorithms: a single state shape serves both of them symmetrically. The
lattice is the internal state that represents the maze: whichever
algorithm builds it, the imperfect post-processing pass, the solvers and
the serialization work on the same representation.

Generation algorithms
^^^^^^^^^^^^^^^^^^^^^
The algorithm is chosen by name in ``MazeGenerator.generate``. Each
one is defined in the docstring of the method that implements it.

``"algebraic_traversal"``
    The *Algebraic Traversal*, a personal implementation and
    representation of a maze-generation algorithm: it produces long
    winding corridors, as a randomized depth-first search does
    (``MazeGenerator._algebraic_traversal``).
``"wilson"``
    Wilson's algorithm, based on loop-erased random walks: it draws an
    unbiased sample from the uniform distribution over all the perfect
    mazes on the cells that can be visited (``MazeGenerator._wilson``).

Perfect and imperfect mazes
^^^^^^^^^^^^^^^^^^^^^^^^^^^
A perfect maze has exactly one path between any two cells that can be
visited; an imperfect maze has more than one between some pair of them,
that is, it contains cycles. An imperfect maze is obtained by building a
perfect one first and then applying a post-processing pass, whose
guarantees are listed in the Notes of ``MazeGenerator.generate``.

Solving algorithms
^^^^^^^^^^^^^^^^^^
The algorithm is chosen by name in ``MazeGenerator.solve``. Each one is
defined in the docstring of the method that implements it. Both return a
shortest path from the entry to the exit, as described in *Coordinate
conventions*, and do not modify the lattice.

``"bfs"``
    A breadth-first search (``MazeGenerator._bfs``).
``"a_star"``
    An A* search with the Manhattan distance as heuristic
    (``MazeGenerator._a_star``).

Text format
^^^^^^^^^^^
``str(maze)`` represents the maze as text: one hexadecimal digit per
cell, which encodes its walls, followed by the entry and the exit cells,
each given by ``t(cx, cy)``, where ``(cx, cy)`` is the lower-left vertex
of its square, that is, since ``t`` is an involution, by the pair of
indices supplied by the caller. ``MazeGenerator.serialize`` appends the
directions along a shortest path. The format is defined in the docstring
of ``MazeGenerator.__str__``.

Type aliases
^^^^^^^^^^^^
Coordinates
    ``tuple[int, int]``: a point, or the indices of a cell.
Geometry
    ``tuple[Coordinates, Coordinates]``: a pair of points that identifies
    either a segment, by its endpoints, or the square of a cell, by its
    lower-left and upper-right vertices.
FloatCoordinates, FloatGeometry
    Same as above, with float components (centres of cells).
CellType
    ``list[int] | complex | int``: the union of the types of the four
    fields of a cell record (see *Lattice and cell record*).
"""

import random as rn
from heapq import heappush, heappop
from inspect import getgeneratorstate, GEN_CLOSED
from collections.abc import Generator
from typing import TYPE_CHECKING, Literal, overload
from .maze_exceptions import (MazeTypeError, MazeValueError,
                              MazePatternTypeError, MazePatternValueError)
from .pattern_preset.PATTERN_42 import pattern_42


Coordinates = tuple[int, int]
Geometry = tuple[Coordinates, Coordinates]

FloatCoordinates = tuple[float, float]
FloatGeometry = tuple[FloatCoordinates, FloatCoordinates]

CellType = list[int] | complex | int

if TYPE_CHECKING:
    class Cell():
        """Type of a cell record, for static type checkers only.

        The class is defined only while type checking: at run time the
        lattice stores plain lists. It describes the list
        ``[walls, directions, position, mark]`` (see *Lattice and cell
        record* in the module documentation) with a precise type for each
        of its four fields.
        """

        def __init__(self, values: list[CellType]) -> None:
            """Store the four fields of the record."""

            self._values = values

        @overload
        def __getitem__(self, index: Literal[0, 1]) -> list[int]:
            ...

        @overload
        def __getitem__(self, index: Literal[2]) -> complex:
            ...

        @overload
        def __getitem__(self, index: Literal[3]) -> int:
            ...

        @overload
        def __getitem__(self, index: int) -> CellType:
            ...

        def __getitem__(self, index: int) -> CellType:
            """Return the field of the record at ``index``.

            Returns
            -------
            list[int] or complex or int
                The walls, the directions, the position or the mark of the
                cell, according to ``index``.
            """

            return self._values[index]

        @overload
        def __setitem__(self, index: Literal[0, 1], value: list[int]) -> None:
            ...

        @overload
        def __setitem__(self, index: Literal[2], value: complex) -> None:
            ...

        @overload
        def __setitem__(self, index: Literal[3], value: int) -> None:
            ...

        @overload
        def __setitem__(self, index: int, value: CellType) -> None:
            ...

        def __setitem__(self, index: int, value: CellType) -> None:
            """Set the field of the record at ``index``."""

            self._values[index] = value


class MazeGenerator:
    """Maze generator and solver on a rectangular lattice.

    A ``MazeGenerator`` owns a maze of ``columns x rows`` cells. The
    usual life cycle is: construct it, optionally call ``add_pattern``,
    call ``generate``, then query it with ``get_segments``,
    ``solve``, ``serialize`` and the other accessors. Every step
    may be repeated on the same instance. The module documentation
    describes the coordinate conventions, the mathematical model and the
    lattice, and gives an overview of the algorithms and of the text
    format.

    Parameters
    ----------
    columns : int
        Number of columns, from 1 to 500.
    rows : int
        Number of rows, from 1 to 500.
    entry : tuple[int, int]
        Zero-based indices ``(x, y)`` of the entry cell in the frame of the
        caller (see *Coordinate conventions* in the module documentation),
        with ``0 <= x < columns`` and ``0 <= y < rows``.
    _exit : tuple[int, int]
        Zero-based indices ``(x, y)`` of the exit cell, in the same frame,
        within the same ranges and different from ``entry``. The leading
        underscore avoids shadowing the built-in ``exit``.
    seed : int
        Seed of the private pseudo-random generator of the instance (see
        *Reproducibility* in the Notes).
    perfect : bool, default True
        Default kind of maze to generate: perfect (exactly one path between
        any two cells that can be visited) or imperfect (see *Perfect and
        imperfect mazes* in the module documentation). ``generate`` may
        override it for a single call. An imperfect maze requires at least 2
        rows, 2 columns and 6 cells in total (2 x 3 or 3 x 2 at the least).

    Attributes
    ----------
    columns : int
        Number of columns of the maze (read-only).
    rows : int
        Number of rows of the maze (read-only).

    Raises
    ------
    MazeTypeError
        If an argument has the wrong type. ``columns``, ``rows`` and ``seed``
        must be exactly ``int`` (a ``bool`` is rejected), ``entry`` and
        ``_exit`` must be tuples of two such integers, and ``perfect`` must
        be a ``bool``.
    MazeValueError
        If ``columns`` or ``rows`` is smaller than 1, greater than 500 or too
        large to be converted to ``float``, if ``entry`` or ``_exit`` lies
        outside the maze, if they coincide, or if ``perfect`` is ``False`` on
        a maze that is too small (see ``perfect``).

    Notes
    -----
    The state of the instance is kept coherent whatever the order in which
    the public methods are called:

    * *Generated or not.* A maze counts as generated only when its generation
      has completed. With ``animation=True`` (in ``generate``) this happens
      when the returned generator is exhausted (its ``StopIteration``), not
      when the last segment is received. Until then ``solve`` raises
      ``MazeValueError``.
    * *Observability.* The lattice is updated before each segment is
      yielded, so between two ``next()`` calls the instance is in a
      well-defined intermediate state that can be inspected with
      ``get_segments`` or ``str``.
    * *Restoration.* ``generate`` and ``add_pattern`` first restore
      the initial lattice, with the pattern applied if there is one. Every
      generator returned by ``generate`` and ``solve`` for the previous maze
      is closed (it raises ``StopIteration`` if advanced) and the maze is
      marked as not generated.
    * *Validation.* Arguments are checked before any state is modified, so
      a call rejected for an invalid argument leaves the instance unchanged.
    * *Solving.* Solvers do not modify the lattice. Any number of them, with
      the same or with different algorithms, can run on the same generated
      maze; with ``animation=True`` (in ``solve``), their generators can be
      advanced independently of one another.
    * *Reproducibility.* The instance owns a ``random.Random`` seeded with
      ``seed``; the global state of ``random`` is neither read nor changed.
      Only ``generate`` draws random numbers, both to build the perfect
      maze and, if requested, in the imperfect post-processing pass;
      ``add_pattern`` and the solvers draw none. With ``animation=True``
      (in ``generate``) the draws are the same and in the same order, but
      they take place step by step, as the generator is advanced. Hence two
      instances with the same ``seed``, subjected to the same sequence of
      calls, generate the same mazes, whether or not ``animation`` is used.
      On a single instance, instead, each call to ``generate`` continues
      the stream from where the previous call left it, so each completed
      maze is built from values of the stream that the previous ones did
      not use. ``random`` does not guarantee that its algorithms are stable
      across Python versions: the same seed gave identical mazes on Python
      3.10 to 3.14 in the tests carried out, which is an observation and
      not a guarantee.

    Examples
    --------
    >>> from mazegen import MazeGenerator
    >>> maze = MazeGenerator(5, 4, entry=(0, 0), _exit=(4, 3), seed=7)
    >>> maze.get_entry()
    ((0, 3), (1, 4))
    >>> maze.generate("wilson")
    >>> len(maze.get_segments())  # 49 walls in the initial maze, 19 removed
    30
    >>> path = maze.solve("bfs")
    >>> len(path) == len(maze.solve("a_star"))
    True

    The generation can be followed step by step:

    >>> maze = MazeGenerator(5, 4, entry=(0, 0), _exit=(4, 3), seed=7)
    >>> steps = maze.generate("wilson", animation=True)
    >>> first = next(steps)  # a wall has just been removed
    >>> len(maze.get_segments())
    48
    >>> for _ in steps:
    ...     pass
    >>> len(maze.get_segments())
    30

    Two instances with the same seed, subjected to the same calls, give
    the same maze:

    >>> a = MazeGenerator(9, 9, entry=(0, 0), _exit=(8, 8), seed=5)
    >>> b = MazeGenerator(9, 9, entry=(0, 0), _exit=(8, 8), seed=5)
    >>> a.generate("wilson")
    >>> b.generate("wilson")
    >>> str(a) == str(b)
    True
    """

    def __init__(self, columns: int, rows: int,
                 entry: Coordinates, _exit: Coordinates,
                 seed: int, perfect: bool = True) -> None:
        """Initialise the instance; see the class documentation."""

        self._set_seed(seed)
        self._set_rows(rows)
        self._set_columns(columns)
        self._set_perfect(perfect)

        self._lattice = self._setup_lattice()
        self._generator: Generator[Geometry, None, None] | None = None
        self._generated = False
        self._solver: list[Generator[FloatGeometry, None, None]] = []
        self._pattern: set[complex] = set()
        self._pattern_data: tuple[Coordinates, ...] | None = None
        self._included = False

        self._set_entry(entry)
        self._set_exit(_exit)

    @property
    def rows(self) -> int:
        """Number of rows of the maze (read-only)."""

        return self._rows

    @property
    def columns(self) -> int:
        """Number of columns of the maze (read-only)."""

        return self._columns

    @staticmethod
    def _validate_positive_int(arg: int, str_arg: str) -> int:
        """Validate and return a positive integer lattice dimension.

        Parameters
        ----------
        arg : int
            Value to validate.
        str_arg : str
            Name of the argument, used in the error messages.

        Returns
        -------
        int
            ``arg`` itself.

        Raises
        ------
        MazeTypeError
            If ``type(arg)`` is not exactly ``int`` (``bool`` is rejected).
        MazeValueError
            If ``arg < 1``, if it is too large to be converted to ``float``,
            or if it is greater than 500.

        Notes
        -----
        The cells are identified by complex numbers, whose components are
        ``float``: a dimension that cannot be converted to ``float`` could
        not be the coordinate of any cell. The upper limit of 500 bounds the
        memory and the time needed to generate a maze.
        """

        if type(arg) is not int:
            raise MazeTypeError(f"{str_arg} must be an integer.")

        if arg < 1:
            raise MazeValueError(f"{str_arg} must be "
                                 "greater than or equal to 1.")
        try:
            float(arg)
        except OverflowError as exc:
            raise MazeValueError(f"{str_arg} is too large "
                                 "to be represented.") from exc

        if arg > 500:
            raise MazeValueError(f"{str_arg} must be less than "
                                 "or equal to 500.")

        return arg

    def _set_seed(self, seed: int) -> None:
        """Create the private random generator from ``seed``.

        The global state of ``random`` is neither read nor modified.

        Raises
        ------
        MazeTypeError
            If ``type(seed)`` is not exactly ``int`` (``bool`` is rejected).
        """

        if type(seed) is not int:
            raise MazeTypeError("Seed must be an integer.")

        self._rng = rn.Random(seed)

    def _set_perfect(self, perfect: bool) -> None:
        """Validate and store the default kind of maze.

        The attributes ``_rows`` and ``_columns`` must already be set, because
        the minimum size of an imperfect maze is checked here.

        Raises
        ------
        MazeTypeError
            If ``perfect`` is not a ``bool``.
        MazeValueError
            If ``perfect`` is ``False`` and the maze has fewer than 2 rows,
            fewer than 2 columns or fewer than 6 cells.
        """

        if not isinstance(perfect, bool):
            raise MazeTypeError("Perfect must be a bool.")

        if not perfect and (self._rows < 2 or self._columns < 2
                            or self._rows * self._columns < 6):
            raise MazeValueError("Minimum maze size for imperfect "
                                 "generation is 2x3 or 3x2.")

        self._perfect = perfect

    def _set_rows(self, rows: int) -> None:
        """Validate and store the number of rows.

        See Also
        --------
        _validate_positive_int :
            Raises ``MazeTypeError`` if ``type(rows)`` is not exactly ``int``
            (``bool`` is rejected), and ``MazeValueError`` if ``rows < 1``,
            if it is too large to be converted to ``float``, or if it is
            greater than 500.
        """

        self._rows = MazeGenerator._validate_positive_int(rows, "Rows")

    def _set_columns(self, columns: int) -> None:
        """Validate and store the number of columns.

        See Also
        --------
        _validate_positive_int :
            Raises ``MazeTypeError`` if ``type(columns)`` is not exactly
            ``int`` (``bool`` is rejected), and ``MazeValueError`` if
            ``columns < 1``, if it is too large to be converted to
            ``float``, or if it is greater than 500.
        """

        self._columns = MazeGenerator._validate_positive_int(columns,
                                                             "Columns")

    if TYPE_CHECKING:
        def _setup_lattice(self) -> dict[complex, Cell]:
            """Build the initial lattice, in which every wall is closed.

            The cells of the pattern are not taken into account:
            ``add_pattern`` updates the lattice afterwards.

            Returns
            -------
            dict[complex, list]
                For each ``complex(x, y)`` with ``1 <= x <= columns`` and
                ``1 <= y <= rows``, the record
                ``[walls, directions, position, mark]``: all four walls closed,
                ``directions[d]`` equal to 1 exactly when the adjacent cell in
                direction ``d`` exists, ``position`` equal to the key and
                ``mark`` equal to 0.
            """

            # For each cell:
            # position: [walls := [east, north, west, south],
            #            directions := [east, north, west, south],
            #            position, 0]

            return {complex(x, y): Cell([[1, 1, 1, 1],
                                         [int(x < self._columns),
                                          int(y < self._rows),
                                          int(x > 1), int(y > 1)],
                                         complex(x, y), 0])
                    for x in range(1, self._columns + 1)
                    for y in range(1, self._rows + 1)}
    else:
        def _setup_lattice(self) -> dict[complex, list[CellType]]:
            """Build the initial lattice, in which every wall is closed.

            The cells of the pattern are not taken into account:
            ``add_pattern`` updates the lattice afterwards.

            Returns
            -------
            dict[complex, list]
                For each ``complex(x, y)`` with ``1 <= x <= columns`` and
                ``1 <= y <= rows``, the record
                ``[walls, directions, position, mark]``: all four walls closed,
                ``directions[d]`` equal to 1 exactly when the adjacent cell in
                direction ``d`` exists, ``position`` equal to the key and
                ``mark`` equal to 0.
            """

            return {complex(x, y): [[1, 1, 1, 1],
                                    [int(x < self._columns),    # east
                                     int(y < self._rows),       # north
                                     int(x > 1),                # west
                                     int(y > 1)],               # south
                                    complex(x, y), 0]
                    for x in range(1, self._columns + 1)
                    for y in range(1, self._rows + 1)}

    def add_pattern(self, pattern: tuple[Coordinates, ...] = pattern_42,
                    included: bool = True) -> None:
        """Place a pattern of cells at the centre of the maze.

        The cells of the pattern cannot be visited, so no passage goes through
        them. This method *replaces* the previous pattern, if any, and
        discards the maze built so far (see Notes).

        Parameters
        ----------
        pattern : tuple[tuple[int, int], ...], default ``pattern_42``
            Non-empty tuple of cells ``(x, y)`` in the frame of the pattern:
            one-based integers, ``x`` growing to the east and ``y`` to the
            north, with the smallest ``x`` and the smallest ``y`` both equal
            to 1. The components must be exactly ``int``.
        included : bool, default True
            Whether the pattern cells remain part of the lattice. If ``True``
            they stay as cells with all four walls closed: ``get_segments``
            reports all of their walls, internal ones included, and ``str``
            prints them as ``f``. If ``False`` they are removed from the
            lattice: ``get_segments`` reports only the walls of the cells
            that can be visited, so the walls internal to the pattern are
            absent, and ``str`` and ``serialize`` omit the pattern cells.

        Raises
        ------
        MazePatternTypeError
            If ``pattern`` is not a non-empty tuple of tuples of two ``int``
            (``bool`` is rejected), or if ``included`` is not a ``bool``.
        MazePatternValueError
            If the smallest ``x`` or the smallest ``y`` is not 1, or if the
            pattern, with a margin of at least one cell on every side, does
            not fit in the maze.
        MazeValueError
            If the entry or the exit cell would belong to the pattern.

        Warnings
        --------
        The cells that can be visited must form a connected region, two
        cells being connected when they are edge-adjacent. A shape must
        therefore be listed with all its cells, not only with those of its
        border. More generally, the pattern must not enclose any cell that
        can be visited, as a ring would, but it may consist of several
        separate parts. This is not checked: for instance the four cells
        around the cell ``(2, 2)``, ``((2, 1), (1, 2), (3, 2), (2, 3))``,
        make ``generate`` leave that cell unreached with
        ``"algebraic_traversal"`` and fail with an ``IndexError`` with
        ``"wilson"``.

        Notes
        -----
        With ``width = max(x)`` and ``height = max(y)``, the pattern is
        centred: the cell ``(x, y)`` of the pattern is placed on the cell of
        the lattice identified by ``(x + offset_x, y + offset_y)``, where
        ``offset_x = (columns - width) // 2`` and
        ``offset_y = (rows - height) // 2``. When ``columns - width`` is odd
        the extra column is on the right, and when ``rows - height`` is odd
        the extra row is on top. The fit requires ``width + 2 <= columns`` and
        ``height + 2 <= rows``.

        All the arguments are validated before anything is modified, hence a
        rejected call leaves the instance unchanged. Once accepted, the call
        discards any maze already generated or in progress: every generator
        returned by ``generate`` and ``solve`` is closed, the lattice is
        reinitialized and the maze is marked as not generated. The entry and
        the exit are kept, and the random stream is not reset. The
        directions that lead into the pattern, from the adjacent cells, are
        set to 0: the pattern cells cannot be visited, so no passage is ever
        opened towards them.

        Examples
        --------
        >>> maze = MazeGenerator(21, 11, entry=(0, 0), _exit=(20, 10), seed=1)
        >>> maze.add_pattern()
        >>> len(maze.get_pattern())
        24
        >>> maze.generate("wilson")
        >>> str(maze).count("f")  # the pattern cells, closed on all sides
        24
        >>> maze.add_pattern(((1, 1), (2, 1)), included=False)  # replaces it
        >>> len(maze.get_pattern())
        2
        """

        if not (isinstance(pattern, tuple) and pattern
                and all(isinstance(p, tuple) and len(p) == 2
                        and all(type(x) is int for x in p) for p in pattern)):

            raise MazePatternTypeError("Pattern must be a non-empty "
                                       "tuple[tuple[int, int], ...].")

        if not isinstance(included, bool):
            raise MazePatternTypeError("Included must be a boolean.")

        min_x = min(x for x, _ in pattern)
        min_y = min(y for _, y in pattern)

        if min_x != 1 or min_y != 1:
            raise MazePatternValueError("Pattern coordinate bounds must be "
                                        "(1, 1), (1, y), (x, 1), (x, y).")

        width = max(x for x, _ in pattern)
        height = max(y for _, y in pattern)
        if width + 2 > self._columns or height + 2 > self._rows:
            raise MazePatternValueError("Pattern dimensions must fit within "
                                        "the maze with a one-cell margin.")

        offset_x = (self._columns - width) // 2
        offset_y = (self._rows - height) // 2

        data = {complex(x + offset_x, y + offset_y) for x, y in pattern}

        if self._entry in data:
            if included:
                raise MazeValueError("Entry coordinates cannot "
                                     "belong to the pattern.")
            raise MazeValueError("Entry coordinates must be within the maze.")

        if self._exit in data:
            if included:
                raise MazeValueError("Exit coordinates cannot "
                                     "belong to the pattern.")
            raise MazeValueError("Exit coordinates must be within the maze.")

        if self._pattern_data or self._generator:

            if self._generator:
                if not self._generated:
                    self._generator.close()
                else:
                    for x in self._solver:
                        x.close()
                    if self._solver:
                        self._solver = []

                    self._generated = False

                self._generator = None

            self._lattice = self._setup_lattice()

        # settaggio direzioni ammissibili delle celle adiacenti alle
        # celle che insistono sul perimetro del pattern
        for z in data:
            for d in range(4):
                adjacent = z + complex(0, 1) ** d

                if adjacent not in data:
                    self._lattice[adjacent][1][d ^ 2] = 0

        # rimozione delle celle del reticolo che appartengono al pattern
        if not included:
            for z in data:
                del self._lattice[z]

        self._pattern_data = pattern
        self._pattern = data
        self._included = included

    def get_entry(self) -> Geometry:
        """Return a pair of opposite vertices of the square of the entry cell.

        Returns
        -------
        tuple[tuple[int, int], tuple[int, int]]
            ``((cx, cy), (cx + 1, cy + 1))``: the lower-left and the
            upper-right vertices of the square of the entry cell, where
            ``(cx, cy) = t(x, y)`` and ``(x, y)`` is the pair given as
            ``entry`` (see *Coordinate conventions* in the module
            documentation).
        """

        cx, cy = round(self._entry.real) - 1, round(self._entry.imag) - 1

        return ((cx, cy), (cx + 1, cy + 1))

    def get_exit(self) -> Geometry:
        """Return a pair of opposite vertices of the square of the exit cell.

        Returns
        -------
        tuple[tuple[int, int], tuple[int, int]]
            ``((cx, cy), (cx + 1, cy + 1))``: the lower-left and the
            upper-right vertices of the square of the exit cell, where
            ``(cx, cy) = t(x, y)`` and ``(x, y)`` is the pair given as
            ``_exit`` (see *Coordinate conventions* in the module
            documentation).
        """

        cx, cy = round(self._exit.real) - 1, round(self._exit.imag) - 1

        return ((cx, cy), (cx + 1, cy + 1))

    def _set_entry(self, entry: Coordinates) -> None:
        """Validate the entry cell and store it as a complex number.

        ``entry`` is the pair ``(x, y)`` in the frame of the caller: the cell
        of zero-based index ``(cx, cy) = t(x, y)`` is stored as
        ``complex(cx + 1, cy + 1)``. The attributes ``_rows`` and
        ``_columns`` must already be set, because the cell is checked
        against them.

        Raises
        ------
        MazeTypeError
            If ``entry`` is not a tuple of two ``int`` (``bool`` is rejected).
        MazeValueError
            If the cell lies outside the maze.
        """

        if not (isinstance(entry, tuple) and len(entry) == 2
                and all(type(x) is int for x in entry)):

            raise MazeTypeError("Entry must be a tuple[int, int].")

        x, y = entry
        if not (0 <= x < self._columns and 0 <= y < self._rows):
            raise MazeValueError("Entry coordinates must be within the maze.")

        cx, cy = x, self._rows - 1 - y
        self._entry = complex(cx + 1, cy + 1)

    def _set_exit(self, _exit: Coordinates) -> None:
        """Validate the exit cell and store it as a complex number.

        ``_exit`` is the pair ``(x, y)`` in the frame of the caller: the cell
        of zero-based index ``(cx, cy) = t(x, y)`` is stored as
        ``complex(cx + 1, cy + 1)``. The attributes ``_rows``, ``_columns``
        and ``_entry`` must already be set, because the cell is checked
        against them.

        Raises
        ------
        MazeTypeError
            If ``_exit`` is not a tuple of two ``int`` (``bool`` is rejected).
        MazeValueError
            If the cell lies outside the maze or coincides with the entry.
        """

        if not (isinstance(_exit, tuple) and len(_exit) == 2
                and all(type(x) is int for x in _exit)):

            raise MazeTypeError("Exit must be a tuple[int, int].")

        x, y = _exit
        if not (0 <= x < self._columns and 0 <= y < self._rows):
            raise MazeValueError("Exit coordinates must be within the maze.")

        cx, cy = x, self._rows - 1 - y
        value = complex(cx + 1, cy + 1)
        if value == self._entry:
            raise MazeValueError("Entry and exit must be different.")

        self._exit = value

    def get_segments(self) -> list[Geometry]:
        """Return the walls currently present, as unit segments.

        The list always reflects the current state of the maze, even in the
        middle of a generation with ``animation=True`` (see ``generate``).

        Returns
        -------
        list[tuple[tuple[int, int], tuple[int, int]]]
            One unit segment ``((x1, y1), (x2, y2))`` per wall, with integer
            vertex coordinates and the endpoints in lexicographic order. Each
            wall appears exactly once and the outer boundary is included. The
            walls of the pattern cells are reported as described for
            ``included`` in ``add_pattern``.

        Notes
        -----
        The cells are scanned in the order of the lattice. Each contributes
        its north and east walls, if present. Its west and south walls are
        added only when the adjacent cell on that side is not in the
        lattice, which avoids reporting twice the wall shared by two
        adjacent cells. The cost is proportional to the number of cells.

        Examples
        --------
        >>> maze = MazeGenerator(3, 2, entry=(0, 0), _exit=(2, 1), seed=0)
        >>> len(maze.get_segments())  # 10 on the boundary + 7 inside
        17
        >>> maze.generate("wilson")
        >>> len(maze.get_segments())  # 5 walls removed: 6 cells, 5 passages
        12
        """

        segments = []

        # Per ogni cella viene creata una lista dei segmenti,
        # corrispondenti ai muri del labirinto:
        # sapendo le coordinate di ogni cella, derivanti dal numero
        # complesso associato, del vertice in alto a destra del
        # quadrato (cella) e sapendo se un muro (lato su di esso)
        # è presente o abbattuto grazie alla lista
        # muri := [est := 1, nord := 1, ovest:= 1, sud := 1] ove
        # 1 rappresenta muro presente e 0 muro non presente (abbattuto).
        #
        # I muri Nord ed Est vengono sempre considerati, mentre i muri Ovest
        # e Sud vengono aggiunti solo sulla frontiera del dominio, evitando
        # segmenti duplicati tra celle adiacenti.
        for cell in self._lattice.values():

            z = cell[2]
            x, y = round(z.real), round(z.imag)

            # Nord
            if cell[0][1]:
                segments.append(((x - 1, y), (x, y)))

            # Est
            if cell[0][0]:
                segments.append(((x, y - 1), (x, y)))

            # Ovest: frontiera del dominio
            if z - 1 not in self._lattice and cell[0][2]:
                segments.append(((x - 1, y - 1), (x - 1, y)))

            # Sud: frontiera del dominio
            if z - 1j not in self._lattice and cell[0][3]:
                segments.append(((x - 1, y - 1), (x, y - 1)))

        return segments

    # Sia Z il vertice in alto a destra della cella di lato di
    # ampiezza 1, identificando i punti con le loro coordinate complesse,
    # il centro P_c della cella è:
    #
    #   P_c = Z - (1 + i) / 2
    #
    # Siano P_c il centro della cella e P_m il centro del muro
    # di indice wall_idx. Si ha:
    #
    #   i^wall_idx = 2(P_m - P_c) = v
    #
    # quindi il centro P_m del muro si ottiene:
    #
    #   P_m = P_c + v / 2
    #       = Z - (1 + i) / 2 + v / 2
    #
    # Moltiplicando v per i si ottiene un vettore ruotato di π/2,
    # ossia perpendicolare a v e quindi parallelo al muro.
    # I due estremi del segmento sono pertanto:
    #
    #   P_1 = P_m + i * v / 2
    #   P_2 = P_m - i * v / 2
    #
    def _get_wall_segment(self, z: complex, wall_idx: int
                          ) -> Geometry:
        """Return the unit segment of wall ``wall_idx`` of cell ``z``.

        Parameters
        ----------
        z : complex
            Point identifying the cell, as a complex number.
        wall_idx : int
            Index of the wall, in ``{0, 1, 2, 3}`` (East, North, West, South).

        Returns
        -------
        tuple[tuple[int, int], tuple[int, int]]
            The endpoints in vertex coordinates, in lexicographic order.

        Notes
        -----
        Let ``P_c = z - (1 + i) / 2`` be the centre of the cell and
        ``v = i**wall_idx``. The centre of the wall is ``P_m = P_c + v / 2``.
        The wall is perpendicular to ``v``, hence parallel to ``i * v`` (``v``
        rotated by ``pi / 2``), so its endpoints are ``P_m + i * v / 2`` and
        ``P_m - i * v / 2``.
        """

        v = complex(0, 1) ** wall_idx
        pm = z - complex(1, 1) / 2 + v / 2

        p1 = pm + complex(0, 1) * v / 2
        p2 = pm - complex(0, 1) * v / 2

        point1 = (round(p1.real), round(p1.imag))
        point2 = (round(p2.real), round(p2.imag))

        return (min(point1, point2), max(point1, point2))

    def get_pattern(self) -> list[Geometry]:
        """Return a pair of opposite vertices for each cell of the pattern.

        Returns
        -------
        list[tuple[tuple[int, int], tuple[int, int]]]
            One element ``((x, y), (x + 1, y + 1))`` per pattern cell: the
            lower-left and the upper-right vertices of its square. The order
            of the list is not specified. The list is empty if no pattern has
            been added. The same cells are returned whether or not they
            belong to the lattice (see ``included`` in ``add_pattern``).
        """

        return [((round(z.real) - 1, round(z.imag) - 1),
                (round(z.real), round(z.imag))) for z in self._pattern]

    @overload
    def generate(self, algorithm: str, animation: Literal[False] = False,
                 perfect: bool | None = None
                 ) -> None:
        ...

    @overload
    def generate(self, algorithm: str, animation: Literal[True],
                 perfect: bool | None = None
                 ) -> Generator[Geometry, None, None]:
        ...

    @overload
    def generate(self, algorithm: str, animation: bool,
                 perfect: bool | None = None
                 ) -> Generator[Geometry, None, None] | None:
        ...

    def generate(self, algorithm: str, animation: bool = False,
                 perfect: bool | None = None
                 ) -> Generator[Geometry, None, None] | None:
        """Generate a maze, discarding any previous one.

        The maze is generated at once or, with ``animation=True``, step by
        step as the returned generator is advanced.

        Parameters
        ----------
        algorithm : {"algebraic_traversal", "wilson"}
            Algorithm that builds the perfect maze, defined in
            ``_algebraic_traversal`` and ``_wilson``. When an imperfect maze
            is requested, a post-processing pass is applied afterwards.
        animation : bool, default False
            If ``False``, the maze is completely generated before the method
            returns. If ``True``, no wall is removed until the returned
            generator is advanced.
        perfect : bool or None, default None
            If not ``None``, it overrides for this call only the default kind
            of maze, which stays unchanged.

        Returns
        -------
        None or generator of tuple[tuple[int, int], tuple[int, int]]
            ``None`` if ``animation`` is ``False``. Otherwise a generator that
            yields, each time the state of a wall changes, the unit segment
            of that wall, in the format of the segments returned by
            ``get_segments``. The wall has normally just been removed; the
            only exception is the local repair of the post-processing pass
            (when opening a wall would complete a 3 x 3 open area), which
            closes a wall again. Each time a segment is yielded, the set of
            segments that ``get_segments`` returns gains or loses it:
            applying each yielded segment in turn reproduces the maze step
            by step.

        Raises
        ------
        MazeTypeError
            If ``algorithm`` is not a ``str``, or ``animation`` is not a
            ``bool``, or ``perfect`` is neither a ``bool`` nor ``None``.
        MazeValueError
            If ``algorithm`` is not one of the two supported names, or if
            ``perfect`` is ``False`` and the maze has fewer than 2 rows,
            fewer than 2 columns or fewer than 6 cells.

        Notes
        -----
        Any maze generated before, complete or not, is discarded first: every
        generator returned by ``generate`` and ``solve`` is closed, the
        lattice is reinitialized and the maze is marked as not generated. The
        entry, the exit and the pattern, if any, are kept, and the random
        stream is not reset.

        The maze is marked as generated only when the generation completes;
        with ``animation=True`` this happens when the generator is exhausted.
        If the generator is abandoned half way, the maze remains partially
        generated and cannot be solved.

        An imperfect maze is obtained by building a perfect one first and then
        applying a post-processing pass. On the cells that can be visited, the
        pass guarantees that:

        * each of them is still reachable from every other one;
        * there is no dead end (a cell with three closed walls), except those
          that the geometry of the pattern makes unavoidable: a cell that has
          at most one adjacent cell that can be visited;
        * there is no fully open 3 x 3 area (one with no closed wall inside
          it);
        * at least two independent cycles exist, unless the pattern leaves
          room for fewer than two (it never does with ``pattern_42``).

        The dependence on the pattern is intrinsic: the dead ends that are not
        removed depend only on the cells that the pattern occupies, hence on
        its shape and on where it is placed. Therefore the four corners of the
        maze, which can always be visited, are open corridors; so are the cell
        or cells at its centre, unless the pattern prevents it. In particular,
        with ``pattern_42`` the only dead ends left are the two at the ends of
        the closed pockets of the "2".

        Examples
        --------
        A perfect 9 x 9 maze with no pattern always has 100 walls: the 180 of
        the initial maze minus the 80 that are removed to connect its 81 cells.
        An imperfect one has fewer.

        >>> maze = MazeGenerator(9, 9, entry=(0, 0), _exit=(8, 8), seed=3)
        >>> maze.generate("algebraic_traversal")
        >>> len(maze.get_segments())
        100
        >>> maze.generate("algebraic_traversal", perfect=False)
        >>> len(maze.get_segments()) < 100
        True
        """

        if not isinstance(algorithm, str):
            raise MazeTypeError("Algorithm must be a str.")

        if algorithm not in ("algebraic_traversal", "wilson"):
            raise MazeValueError("Algorithm must be 'algebraic_traversal' "
                                 "or 'wilson'.")

        if not isinstance(animation, bool):
            raise MazeTypeError("Animation must be a bool.")

        if perfect is not None:
            if not isinstance(perfect, bool):
                raise MazeTypeError("Perfect must be a bool.")

            if not perfect and (self._rows < 2 or self._columns < 2
                                or self._rows * self._columns < 6):
                raise MazeValueError("Minimum maze size for imperfect "
                                     "generation is 2x3 or 3x2.")

        if self._generator:
            if self._pattern_data is not None:
                self.add_pattern(self._pattern_data, self._included)
            else:
                if not self._generated:
                    self._generator.close()
                else:
                    for x in self._solver:
                        x.close()
                    if self._solver:
                        self._solver = []

                self._lattice = self._setup_lattice()

        self._generated = False
        self._generator = self._generate(algorithm, animation, perfect)

        if animation:
            return self._generator

        for _ in self._generator:
            pass

        return None

    def _generate(self, algorithm: str, animation: bool, perfect: bool | None
                  ) -> Generator[Geometry, None, None]:
        """Run a complete generation as a single generator.

        The perfect-maze algorithm named ``algorithm`` is executed first and,
        if the requested kind of maze is imperfect, the imperfect
        post-processing pass follows. The maze is marked as generated by the
        last statement, which is reached only when the generator is exhausted.

        Parameters
        ----------
        algorithm : str
            Name of the perfect-maze algorithm, as in ``generate``.
        animation : bool
            If ``True``, the segments of the walls whose state changes are
            yielded.
        perfect : bool or None
            Kind of maze to generate; ``None`` stands for the default kind.

        Yields
        ------
        tuple[tuple[int, int], tuple[int, int]]
            The segment of each wall whose state changes (see ``generate``).
        """

        yield from getattr(self, f"_{algorithm}")(animation)

        if not (self._perfect if perfect is None else perfect):
            yield from self._make_imperfect(animation)

        self._generated = True

    def _algebraic_traversal(self, animation: bool
                             ) -> Generator[Geometry, None, None]:
        """Build a perfect maze with the Algebraic Traversal.

        The Algebraic Traversal is a perfect-maze generation algorithm based on
        persistent directional state and global visitation ordering: each cell
        keeps the directions still allowed and its rank in the global order of
        discovery (its id, stored in ``mark``). It is called algebraic because
        its states and operations are modelled algebraically, following the
        mathematical model of the module documentation: for example, the cell
        adjacent to ``z`` in direction ``d`` is ``z + i**d``, the opposite
        direction is ``d ^ 2``, and the presence of allowed directions is
        tested through a sum. When the forward exploration is exhausted, the
        traversal resumes according to the global order of discovery of the
        cells rather than according to the parent relation of a depth-first
        stack: backtracking is encoded by that order together with the residual
        state of the cells, and no explicit stack is kept. From a cell with no
        allowed direction left, the traversal goes back along that order, one
        cell at a time, until it reaches a cell that still has one. The outcome
        is comparable to that of a randomized depth-first backtracking (long
        winding corridors), reached through a different mechanism.

        Every removed wall joins a newly discovered cell to a cell already
        discovered, so the removed walls form a tree, which spans all the cells
        that can be visited when these are connected.

        Parameters
        ----------
        animation : bool
            If ``True``, the segment of each removed wall is yielded.

        Yields
        ------
        tuple[tuple[int, int], tuple[int, int]]
            The unit segment of the removed wall, after the lattice has been
            updated.

        Notes
        -----
        The cells are found in dictionaries, by position in the lattice and by
        id in ``lattice_id``, at a cost of O(1) on average. The backtracking
        advances one rank at a time, also across cells that have no allowed
        direction left, so the number of iterations of the main loop is not
        linear in the number of cells.
        """

        # per ogni cella:
        # [muri := [est := 1, nord := 1, ovest:= 1, sud := 1],
        # direzioni_possibili := [est := 1, nord := 1, ovest:= 1, sud := 1],
        # posizione_cella, id_visita]
        cellaStart = self._lattice[self._entry]
        lattice_id = {1: cellaStart}

        # temp id max della cella visitata quando si ritorna ad una cella
        # già visitata
        enum = 0
        absolute_id = len(self._lattice)
        relative_id = absolute_id - len(self._pattern)
        max_id = relative_id if self._included else absolute_id
        cellaStart[3] = 1

        while True:

            # Caso base: quando tutte le celle del labirinto sono visitate
            # tutti i muri sono stati settatati
            if cellaStart[3] == max_id:
                return

            # se la somma dei valori associati alle direzioni ammesse
            # della cella corrente è non nulla allora si può andare
            # avanti con l'esplorazione
            if sum(cellaStart[1]):

                # calcolo implicitamente le direzioni possibili e quindi
                # anche il muro candidato per essere abbattuto
                interval = [(a * b) for a, b in zip(cellaStart[1],
                                                    range(4)) if a]

                # scelgo una direzione sapendo che per costruzione è presente
                # un muro candidato per essere abbattuto
                var = self._rng.choice(interval)

                # calcolo le coordinate nel piano di Gauss della cella
                # adiacente che posso esplorare
                xyCellaNext = cellaStart[2] + (complex(0, 1) ** var)

                # ricerca della cella successiva (adiacente a quella corrente)
                # del reticolo sapendo
                # le sue coordinate nel piano di Gauss
                cellaNext = self._lattice[xyCellaNext]

                # considero se la cella adiacente a quella corrente non è
                # mai stata visitata
                if not cellaNext[3]:

                    # l'id prosegue dall'ultima cella esplorata
                    if not enum:
                        cellaNext[3] = cellaStart[3] + 1

                    # l'id riparte dall'ultima cella esplorata (con id max)
                    else:
                        cellaNext[3] = enum + 1
                        enum = 0

                    # aggiorna la mappatura id->cella per lookup O(1)
                    lattice_id[cellaNext[3]] = cellaNext

                    # si effettua la xor fra i due valori in binario e il
                    # risultato lo esprimo in decimale per abbattere/settare
                    # il muro della cella adiacente
                    cellaNext[0][var ^ 2] = 0

                    # poiché ora il muro è aperto non è possibile esplorare
                    # verso quella direzione
                    cellaNext[1][var ^ 2] = 0

                    # setto/abbatto il muro della cella corrente
                    cellaStart[0][var] = 0

                    # poiché ora il muro è aperto non è possibile esplorare
                    # verso quella direzione
                    cellaStart[1][var] = 0

                    if animation:
                        yield self._get_wall_segment(cellaStart[2], var)

                # se la cella adiacente a quella corrente è già stata visitata
                # non è possibile andare in quella direzione
                else:
                    cellaStart[1][var] = 0

                    # la cella successiva rimane quella corrente
                    # cellaNext = cellaStart
                    continue

            # poiché non posso andare in avanti con l'esplorazione torno
            # indietro alla cella precedente
            else:
                if cellaStart[3] == 1:
                    return

                # ricerca della cella precedete nel reticolo
                cellaNext = lattice_id[cellaStart[3] - 1]

                # salvo l'id massimo della cella corrente tra quelle esplorate
                # in modo da ripartire da questo valore quando esploro
                # il reticolo
                if enum < cellaNext[3] + 1:
                    enum = cellaNext[3] + 1

            cellaStart = cellaNext

    def _wilson(self, animation: bool) -> Generator[Geometry, None, None]:
        """Build a perfect maze with Wilson's algorithm.

        The ``mark`` of a cell is its membership of the tree (1 means "in the
        tree"). A root cell, drawn uniformly among the cells that can be
        visited, forms the initial tree. The remaining cells that can be
        visited are then taken in random order; for each one that is not in the
        tree yet a random walk starts from it, choosing uniformly among the
        allowed directions, until it reaches the tree.

        The walk is stored in an insertion-ordered ``dict`` that maps each cell
        to the direction that points back to its predecessor. When the walk
        steps on a cell already in the dictionary, the entries inserted after
        it are popped: this is the erasure of the loop, at O(1) per erased
        cell. When the walk hits the tree, the whole dictionary is popped, in
        reverse order of insertion, from the cell that hit the tree back to the
        starting cell of the walk: popping the last entry costs O(1) and
        requires no search in the dictionary. For each cell popped but the
        starting one, the wall that it shares with its predecessor is removed
        in both cells and its segment is yielded. The cells of the path are
        marked as belonging to the tree. Unlike the usual formulation of the
        algorithm, which commits the path from its starting cell, the walls are
        thus removed from the tree towards the starting cell: this is a
        deliberate choice, which in an animation makes each branch (the path of
        a walk) extend out of the tree.

        The resulting spanning tree is uniformly distributed over all the
        spanning trees of the graph formed by the cells that can be visited,
        for any choice of the root and of the order of the starting cells. The
        expected running time is proportional to the mean hitting time of that
        graph (Wilson, 1996), which may be much smaller than its cover time.
        The cells that can be visited must be connected.

        Parameters
        ----------
        animation : bool
            If ``True``, the segment of each removed wall is yielded.

        Yields
        ------
        tuple[tuple[int, int], tuple[int, int]]
            The unit segment of the removed wall, after the lattice has been
            updated.

        References
        ----------
        D. B. Wilson, "Generating random spanning trees more quickly than the
        cover time", Proceedings of the 28th ACM Symposium on Theory of
        Computing, 1996.
        """

        cells = [x for x in self._lattice if x not in self._pattern]

        self._rng.shuffle(cells)
        z_target = cells.pop()
        self._lattice[z_target][3] = 1

        while cells:
            z_start = cells.pop()

            if self._lattice[z_start][3] == 1:
                continue

            # creazione walk
            z_next = z_start
            walk: dict[complex, int | None] = {z_next: None}

            while True:

                interval = [(a * b) for a, b in zip(self._lattice[z_next][1],
                                                    range(4)) if a]
                var = self._rng.choice(interval)
                z_next = z_next + (complex(0, 1) ** var)

                if z_next in walk:
                    while next(reversed(walk)) != z_next:
                        walk.popitem()
                    continue

                walk[z_next] = var ^ 2

                if self._lattice[z_next][3] == 1:
                    while (item := walk.popitem())[1] is not None:

                        self._lattice[z := item[0]][0][var := item[1]] = 0
                        prev_z = z + (complex(0, 1) ** var)
                        self._lattice[prev_z][0][var ^ 2] = 0
                        self._lattice[z][3] = 1

                        if animation:
                            yield self._get_wall_segment(z, var)

                    self._lattice[z_start][3] = 1
                    break

    def _make_imperfect(self, animation: bool
                        ) -> Generator[Geometry, None, None]:
        """Turn the perfect maze just built into an imperfect one.

        The guarantees that the imperfect post-processing pass provides are
        listed in the Notes of ``generate``. A dead end is a cell that can be
        visited and has exactly three closed walls; a fully open 3 x 3 area is
        one with no closed wall inside it. The pass has two phases.

        Phase 1 removes the dead ends, wherever possible, by opening one
        candidate wall for each of them. For each dead end the candidates are
        its closed walls that separate it from an adjacent cell that can be
        visited. A candidate is admissible if opening it does not complete a
        fully open 3 x 3 area (see ``_creates_open_block``).

        * If some candidate is admissible, one is chosen uniformly and opened.
          This adds a cycle.
        * Otherwise, since every candidate would complete a fully open 3 x 3
          area alpha, with the dead end at one of its corners (see
          ``_creates_open_block``), a local repair is applied. Let ``o_var`` be
          the direction of the only open wall of the dead end and ``w_var`` the
          direction of the candidate, chosen uniformly. By construction, the
          centre ``c`` of alpha has four passages (connections) and the cell
          ``c_next`` adjacent to it (in direction ``o_var``) has at least
          three. The wall between them is closed again, which leaves ``c`` with
          three passages and ``c_next`` with at least two: no dead end is
          created, and the maze stays connected because the passages of alpha
          still link its cells. Then the candidate is opened: by construction
          it is a wall of neither ``c`` nor ``c_next``, so their passages do
          not change, and alpha is not fully open, since one of its internal
          walls is now closed. The repair removes a cycle and the opening adds
          one, so the net number of cycles does not change.

        Phase 2 makes sure that the maze has at least two independent cycles.
        In a graph whose nodes are the cells that can be visited and whose
        edges are the passages between them, the number of independent cycles
        is edges - nodes + connected components, where the connected components
        are the groups of cells that can be reached from one another. An open
        3 x 3 area has 12 passages between its 9 cells and is a single
        component, hence 12 - 9 + 1 = 4 independent cycles: it cannot exist in
        a maze that has fewer than 4. If Phase 1 added only ``loops < 2``
        cycles, then ``2 - loops`` further closed walls between cells that can
        be visited are chosen at random and opened (all of them, if fewer are
        available): the total is at most 2, which is less than 4, so no open
        area appears and no dead end is created.

        Parameters
        ----------
        animation : bool
            If ``True``, the segment of each wall whose state changes is
            yielded.

        Yields
        ------
        tuple[tuple[int, int], tuple[int, int]]
            The unit segment of a wall that has just changed state: a wall
            that has been removed, or the one that a local repair has closed
            again.

        Notes
        -----
        The cost is linear in the number of cells: each check of a 3 x 3 area
        inspects at most nine cells.
        """

        # L'apertura del muro w_var forma una regione alpha 3 x 3 se:
        # 1. Le direzioni sono perpendicolari.
        # 2. La cella centrale esiste e non ha muri.
        # 3. Tutte le nove celle esistono.
        # 4. Tutti gli altri collegamenti interni sono aperti.
        def _creates_open_block(z: complex, w_var: int) -> bool:
            """Check whether opening a wall completes a fully open 3 x 3 area.

            Parameters
            ----------
            z : complex
                The dead end: a cell that can be visited and has exactly three
                closed walls. ``o_var`` denotes the index of its only open
                wall.
            w_var : int
                Index of the closed wall of ``z`` that is a candidate for
                opening.

            Returns
            -------
            bool
                ``True`` if opening the wall completes a fully open 3 x 3 area
                that has ``z`` as a corner and extends from it in directions
                ``o_var`` and ``w_var``, so that the wall must not be opened.
                ``False`` otherwise, that is, when at least one of these holds:

                * ``w_var`` is the direction opposite to ``o_var``, so ``z``
                  cannot be a corner of the area;
                * the central cell of the area is not in the lattice or has a
                  closed wall;
                * one of the nine cells is not in the lattice;
                * one of the internal walls of the area, other than the
                  candidate, is closed.
            """

            o_var = self._lattice[z][0].index(0)

            # se l'unico muro aperto del vicolo cieco (o_var) è // al
            # muro candidato che si vuole aprire allora non appartiene
            # ad un angolo di un ipotetica regione alpha, quindi si può aprire
            if w_var == o_var ^ 2:
                return False

            # la cella appartiene ad un angolo dell'ipotetica alpha
            # quindi si verificano i muri della cella "centrale"
            u, v = complex(0, 1) ** o_var, complex(0, 1) ** w_var
            centre = self._lattice.get(z + u + v)

            # se la cella centrale rispetto alpha non appartiene al
            # reticolo oppure ha almeno un muro si può aprire il muro w_var
            if centre is None or any(centre[0]):
                return False

            # a e b rappresenta le coordinate relative alle due direzioni
            # scelte, non necessariamente con l'orientamento degli assi,
            # ossia nella direzione del muro aperto di o_var e del muro
            # candidato all'apertura, ossia w_var
            for a in range(3):
                for b in range(3):
                    # si visitano tutte le nove celle del blocco
                    cell = self._lattice.get(z + a * u + b * v)

                    # se una delle nove celle è fuori al reticolo, il 3 x 3 non
                    # può esistere
                    if cell is None:
                        return False

                    # si considerano i muri interni della regione alpha
                    # (quindi rispetto alle celle che appartengono ad alpha)
                    # lungo la direzione d individuata da o_var
                    if a < 2 and cell[0][o_var]:
                        return False

                    # analogamente a sopra, con la differenza che
                    # (a, b) != (0, 0) poiché (a, b) identifica z e quindi:
                    # il suo muro relativo ad w_var è quello che si sta
                    # valutando di abbattere e al momento del controllo è
                    # ancora chiuso; mentre quello relativo ad o_var per
                    # assunto è aperto e quindi si esclude
                    if b < 2 and cell[0][w_var] and (a, b) != (0, 0):
                        return False

            return True

        loops = 0
        for z in self._lattice:
            if z in self._pattern:
                continue

            # in presenza di un vicolo cieco: non continue
            if sum(self._lattice[z][0]) != 3:
                continue

            # muri candidati ad essere aperti (del vicolo cieco)
            candidates = [a * b for a, b in zip(self._lattice[z][0], range(4))
                          if a and (z + complex(0, 1) ** b) in self._lattice
                          and (z + complex(0, 1) ** b) not in self._pattern]

            if not candidates:
                continue

            # filtraggio dei muri candidati affinché non formino una regione
            # 3 x 3 non avente nessun muro (chiuso) al suo interno, ossia
            # internamente ovunque connessa
            interval = [b for b in candidates
                        if not _creates_open_block(z, b)]

            if interval:
                w_var = self._rng.choice(interval)
                loops += 1

            # se interval è vuoto per eliminare un vicolo cieco si procede
            # con una modifica locale del reticolo che mantenga tutte le
            # proprietà di un labirinto imperfetto come da specifiche
            else:
                w_var = self._rng.choice(candidates)

                # o_var rappresenta la direzione dell'unico passaggio
                # già disponibile che appartiene alla cella z situata in una
                # angolo della regione alpha per costruzione derivante le
                # considerazioni in "_creates_open_block"
                o_var = self._lattice[z][0].index(0)

                # coordinate complex della cella centrale di alpha:
                # per costruzione totalmente connessa:
                # quindi chiudendo un muro non si genera un vicolo cieco
                # e si mantengono tutte le proprietà di una maze imperfetto,
                # come la connessione tra celle. Analogo discorso per la
                # cella c_next come riportato sotto.
                c = z + complex(0, 1) ** o_var + complex(0, 1) ** w_var
                c_next = c + complex(0, 1) ** o_var

                # la cella c passa ad avere da 4 connessioni a 3 connessioni
                self._lattice[c][0][o_var] = 1

                # la cella c_next passa da avere almeno 3 connessioni ad avere
                # almeno 2 connessioni
                self._lattice[c_next][0][o_var ^ 2] = 1

                if animation:
                    yield self._get_wall_segment(c, o_var)

            z_next = z + complex(0, 1) ** w_var

            # apertura muro di z e della cella adiacente che condivide
            # lo stesso muro
            self._lattice[z][0][w_var] = 0
            self._lattice[z_next][0][w_var ^ 2] = 0

            if animation:
                yield self._get_wall_segment(z, w_var)

        if loops >= 2:
            return

        # Fase 2. Un blocco 3 x 3 aperto ha 12 archi su 9 celle, quindi
        # contiene 12 - 9 + 1 = 4 anelli indipendenti: con meno di 4 anelli
        # in tutto non può esistere. Ogni apertura diretta aggiunge un
        # anello (la riparazione ne toglie uno e ne aggiunge uno). Se ne
        # servono ancora per arrivare a 2, si aprono 2 - loops muri chiusi
        # qualsiasi tra celle libere: gli anelli diventano 2 < 4, dunque
        # non si crea alcun 3 x 3 aperto, né alcun vicolo cieco.
        walls = [(z, d) for z in self._lattice if z not in self._pattern
                 for d in (0, 1) if self._lattice[z][0][d]
                 and (z + complex(0, 1) ** d) in self._lattice
                 and (z + complex(0, 1) ** d) not in self._pattern]

        # d in (0, 1) cosicché la lista contenente i w_var sono
        # senza ripetizioni
        for z, d in self._rng.sample(walls, min(2 - loops, len(walls))):
            z_next = z + complex(0, 1) ** d

            self._lattice[z][0][d] = 0
            self._lattice[z_next][0][d ^ 2] = 0

            if animation:
                yield self._get_wall_segment(z, d)

    def _get_path_segment(self, z: complex, z_next: complex) -> FloatGeometry:
        """Return the unit segment between the centres of two adjacent cells.

        Parameters
        ----------
        z, z_next : complex
            Adjacent cells, each identified by the upper-right vertex of its
            square.

        Returns
        -------
        tuple[tuple[float, float], tuple[float, float]]
            The endpoints, which are the centres ``z - (1 + i) / 2`` and
            ``z_next - (1 + i) / 2``, in lexicographic order.
        """

        # (1 + i) / 2
        v = complex(1, 1) / 2

        # centro P_c della cella z:
        p1 = z - v

        # centro P_c della cella z_next:
        p2 = z_next - v

        point1 = (p1.real, p1.imag)
        point2 = (p2.real, p2.imag)

        return (min(point1, point2), max(point1, point2))

    @overload
    def solve(self, algorithm: str, animation: Literal[False] = False
              ) -> list[FloatGeometry]:
        ...

    @overload
    def solve(self, algorithm: str, animation: Literal[True]
              ) -> Generator[FloatGeometry, None, None]:
        ...

    @overload
    def solve(self, algorithm: str, animation: bool = False
              ) -> Generator[FloatGeometry, None, None] | list[FloatGeometry]:
        ...

    def solve(self, algorithm: str, animation: bool = False
              ) -> Generator[FloatGeometry, None, None] | list[FloatGeometry]:
        """Find a shortest path from the entry to the exit.

        The lattice is only read, never modified.

        Parameters
        ----------
        algorithm : {"bfs", "a_star"}
            Search algorithm, defined in ``_bfs`` and ``_a_star``.
        animation : bool, default False
            If ``False``, the whole path is returned as a list. If ``True``, a
            generator is returned instead.

        Returns
        -------
        list or generator of tuple[tuple[float, float], tuple[float, float]]
            The path as a sequence of unit segments, each between the centres
            of two adjacent cells. The segments are ordered from the entry to
            the exit and consecutive ones share an endpoint. The endpoints of
            each segment are in lexicographic order, so the direction of travel
            is not encoded by the order of the endpoints. With
            ``animation=True``, the generator runs the whole search when it is
            first advanced and then yields the segments one at a time. The
            error for a maze that has not been generated is raised on that
            first advance.

        Raises
        ------
        MazeTypeError
            If ``algorithm`` is not a ``str`` or ``animation`` is not a
            ``bool``.
        MazeValueError
            If ``algorithm`` is neither ``"bfs"`` nor ``"a_star"``.

        See Also
        --------
        generate : Method that generates the maze, to be called first.
        _bfs : Raises ``MazeValueError`` if the maze has not been generated.
        _a_star : Raises ``MazeValueError`` if the maze has not been generated.

        Notes
        -----
        The generators returned when ``animation`` is ``True`` are tracked by
        also storing them internally. When the maze is generated again or the
        pattern changes, they are closed and the internal storage is emptied.
        Those that are closed in any other way (exhausted, or closed by the
        caller) are only removed from the internal storage, at the next call to
        ``solve``. Several solvers, with the same or different algorithms, can
        coexist on one generated maze.

        In a perfect maze the path is unique, so both algorithms return it. In
        an imperfect maze several shortest paths may exist, and the two
        algorithms need not return the same one.

        Examples
        --------
        >>> maze = MazeGenerator(5, 4, entry=(0, 0), _exit=(4, 3), seed=7)
        >>> maze.generate("wilson")
        >>> path = maze.solve("bfs")
        >>> (0.5, 3.5) in path[0]  # the path starts at the centre of the entry
        True
        >>> (4.5, 0.5) in path[-1]  # and ends at the centre of the exit
        True
        >>> walker = maze.solve("a_star", animation=True)
        >>> next(walker) == path[0]  # the path is unique in a perfect maze
        True
        """

        if not isinstance(algorithm, str):
            raise MazeTypeError("Algorithm must be a str.")

        if algorithm not in ("a_star", "bfs"):
            raise MazeValueError("Algorithm must be 'a_star' or 'bfs'.")

        if not isinstance(animation, bool):
            raise MazeTypeError("Animation must be a bool.")

        generator: Generator[FloatGeometry, None, None] = getattr(
            self, f"_{algorithm}")()

        i = 0
        while i < len(self._solver):
            if getgeneratorstate(self._solver[i]) == GEN_CLOSED:
                self._solver[i] = self._solver[-1]
                self._solver.pop()
            else:
                i += 1

        if animation:

            self._solver.append(generator)
            return generator

        return list(generator)

    def _bfs(self) -> Generator[FloatGeometry, None, None]:
        """Find a shortest path with a breadth-first search.

        The search starts from the exit and stops at the entry. A dictionary
        maps each cell reached to its predecessor in the search, that is the
        cell from which it was reached. Once the entry has been reached, the
        shortest path found (the only path in a perfect maze) is rebuilt from
        the entry by following these links up to the exit, so its segments are
        yielded in travelling order without having to reverse it.

        Yields
        ------
        tuple[tuple[float, float], tuple[float, float]]
            The unit segments of the path, from the entry to the exit.

        Raises
        ------
        MazeValueError
            If the maze has not been generated; the error is raised when the
            generator is first advanced.

        Notes
        -----
        Time and space are linear in the number of cells. The discovered cells
        are appended to a list that the loop scans while it grows: they are
        thus processed in first-in first-out order, as in a queue, and no
        element is ever removed from the head of the list, which would cost
        O(n) each time.
        """

        if not self._generated:
            raise MazeValueError("Maze must be generated before solving.")

        nodes = [self._exit]
        visited: dict[complex, complex] = {self._exit: complex(0, 0)}

        for z in nodes:
            if z == self._entry:
                break

            for w_var in range(4):
                # verifica che il passaggio sia aperto.
                if not self._lattice[z][0][w_var]:
                    z_next = z + 1j ** w_var

                    # evita di esplorare nuovamente celle già scoperte.
                    if z_next not in visited:
                        visited[z_next] = z
                        nodes.append(z_next)

        z = self._entry

        # Ricostruisce il percorso minimo dall'entrata all'uscita.
        while z != self._exit:
            z_prev = visited[z]
            yield self._get_path_segment(z, z_prev)
            z = z_prev

    def _a_star(self) -> Generator[FloatGeometry, None, None]:
        """Find a shortest path with A*, using the Manhattan distance.

        The search starts from the exit and stops at the entry. For a cell
        ``z``, ``g`` is the actual cost of the best path known from the exit to
        ``z`` (each move costs 1), ``h`` is the estimated cost from ``z`` to
        the entry, given by the Manhattan distance, and ``f = g + h`` is the
        estimated total cost of the path through ``z``.

        A dictionary maps each cell reached to two values: the ``g`` of the
        best path known from the exit to that cell, and its predecessor in the
        search, that is the cell that precedes it on that path. Once the entry
        has been reached, the shortest path found (the only path in a perfect
        maze) is rebuilt from the entry by following the predecessors up to the
        exit, so its segments are yielded in travelling order without having to
        reverse it.

        The cells still to be explored are kept in ``nodes``, a binary heap of
        triples ``(f, counter, z)``. The counter breaks the ties on ``f`` by
        enumerating the insertions, and prevents Python from comparing complex
        numbers, which are not ordered. A cell may be pushed several times,
        when a cheaper path to it is found: an entry of ``nodes`` whose ``f``
        is out of date is skipped when it is popped. The Manhattan distance is
        a consistent heuristic (a move costs 1 and changes it by at most 1), so
        the cost of a cell is final when it is popped: the search stops as soon
        as the entry is popped, and the path found is a shortest one.

        Yields
        ------
        tuple[tuple[float, float], tuple[float, float]]
            The unit segments of the path, from the entry to the exit.

        Raises
        ------
        MazeValueError
            If the maze has not been generated; the error is raised when the
            generator is first advanced.

        Notes
        -----
        In the worst case the time is O(N log N), where N is the number of
        cells; the space is O(N).
        """

        def _manhattan_distance(z: complex, target: complex) -> int:
            """Return the Manhattan distance between two cells.

            Parameters
            ----------
            z, target : complex
                Cells, each identified by the upper-right vertex of its square.

            Returns
            -------
            int
                ``|Re(z - target)| + |Im(z - target)|``, the number of moves
                between the two cells if there were no walls.
            """

            return int(abs(z.real - target.real) + abs(z.imag - target.imag))

        if not self._generated:
            raise MazeValueError("Maze must be generated before solving.")

        # f = g + h
        # g: costo reale del miglior percorso conosciuto dall'uscita
        #    alla cella z.
        # h: costo stimato dalla cella corrente all'entrata
        #    (Manhattan distance).
        # f: costo totale stimato del percorso.
        #
        # nodes: (f, counter, z)
        # Il contatore risolve le parità di f mantenendo
        # l'ordine di inserimento.
        # g(exit) = 0
        nodes = [(_manhattan_distance(self._exit, self._entry), 0, self._exit)]

        # z: (g(z), z_prev)
        visited: dict[complex, tuple[int, complex]
                      ] = {self._exit: (0, complex(0, 0))}
        counter = 0

        while nodes:
            # In A* il costo di una cella può migliorare dopo la scoperta.
            # Poiché la distanza di Manhattan è un'euristica consistente
            # (h(z) <= 1 + h(z_next)), il costo diventa definitivo
            # quando la cella viene estratta.
            f, _, z = heappop(nodes)

            # esclude dalla ricerca quel percorso obsoleto perché ne è stato
            # trovato già uno migliore per raggiungere la stessa cella.
            if f != visited[z][0] + _manhattan_distance(z, self._entry):
                continue

            if z == self._entry:
                break

            for w_var in range(4):
                if not self._lattice[z][0][w_var]:
                    z_next = z + 1j ** w_var

                    # 1. visited[z][0] è il costo del miglior percorso
                    #    conosciuto per raggiungere z.
                    # 2. +1 è il costo del movimento verso z_next.
                    # 3. g_next è il costo del nuovo percorso che appena
                    #    individuato per raggiungere z_next.
                    g_next = visited[z][0] + 1

                    # - z_next not in visited: la cella non è mai
                    #   stata scoperta.
                    # - g_next < visited[z_next][0]: la cella è già conosciuta,
                    #   ma si è trovato un percorso meno costoso.
                    #   ps: h(z) = h(z_next) se z = z_next
                    if z_next not in visited or g_next < visited[z_next][0]:
                        visited[z_next] = (g_next, z)

                        h = _manhattan_distance(z_next, self._entry)
                        f_next = g_next + h

                        counter += 1
                        heappush(nodes, (f_next, counter, z_next))

        z = self._entry

        # Ricostruisce il percorso minimo dall'entrata all'uscita.
        while z != self._exit:
            z_prev = visited[z][1]
            yield self._get_path_segment(z, z_prev)
            z = z_prev

    def __str__(self) -> str:
        """Return the text representation of the maze.

        The text has one line for each row of cells, from the top row to the
        bottom one. A line holds one lower-case hexadecimal digit for each
        cell, from left to right. The digit encodes the walls of the cell as
        four bits, a set bit meaning that the wall is present: bit 0 is the
        north wall (value 1), bit 1 the east wall (2), bit 2 the south wall (4)
        and bit 3 the west wall (8). Thus ``f`` is a cell with all its walls
        and ``0`` a cell with none.

        The rows are followed by a blank line and by two lines ``x,y``: the
        entry and the exit, with the zero-based indices supplied by the caller.

        Returns
        -------
        str
            The text described above, ending with a newline.

        Notes
        -----
        The text reflects the current state of the maze, also while it is being
        generated. The cells that are not in the lattice (those of the pattern,
        when it was added with ``included=False``) are omitted: no character is
        written for them.

        Examples
        --------
        In a perfect maze with two columns and one row the cells are always
        joined by a single passage: the left cell has every wall but the east
        one (``d``, binary ``1101``) and the right cell every wall but the west
        one (``7``, binary ``0111``).

        >>> maze = MazeGenerator(2, 1, entry=(0, 0), _exit=(1, 0), seed=7)
        >>> maze.generate("wilson")
        >>> print(maze, end="")
        d7
        <BLANKLINE>
        0,0
        1,0

        The rows are written from the top to the bottom: in a perfect maze with
        one column and two rows the upper cell has no south wall (``b``, binary
        ``1011``) and the lower one no north wall (``e``, binary ``1110``).

        >>> maze = MazeGenerator(1, 2, entry=(0, 0), _exit=(0, 1), seed=7)
        >>> maze.generate("wilson")
        >>> print(maze, end="")
        b
        e
        <BLANKLINE>
        0,0
        0,1
        """

        output = []

        for y in range(self._rows - 1, -1, -1):
            for x in range(self._columns):
                cel = self._lattice.get(complex(x + 1, y + 1))
                if not cel:
                    continue

                output.append(
                    f"{sum(a << (i ^ 1) for i, a in enumerate(cel[0]) if a):x}"
                )
            output.append("\n")
        output.append("\n")

        (x, y), _ = self.get_entry()
        output.append(f"{x},{self._rows - 1 - y}\n")

        (x, y), _ = self.get_exit()
        output.append(f"{x},{self._rows - 1 - y}\n")

        return "".join(output)

    def serialize(self, algorithm_path: str,
                  algorithm: str | None = None) -> str:
        """Return the maze followed by the directions along a shortest path.

        The result is the text returned by ``__str__`` followed by one more
        line: the directions followed along a shortest path from the entry to
        the exit, written as one letter (``E``, ``N``, ``W`` or ``S``) for each
        passage crossed.

        Parameters
        ----------
        algorithm_path : {"bfs", "a_star"}
            Search algorithm, as in ``solve``.
        algorithm : {"algebraic_traversal", "wilson"} or None, default None
            Algorithm that builds the perfect maze, as in ``generate``. It is
            used only if the maze has not been generated yet, which includes a
            generation left half way (discarded and restarted); otherwise it is
            ignored, and no error is raised even if its value is invalid.

        Returns
        -------
        str
            The text of the maze followed by the line of directions, ending
            with a newline.

        Raises
        ------
        MazeValueError
            If the maze has not been generated and ``algorithm`` is ``None``,
            or if ``algorithm_path`` is not a supported name.
        MazeTypeError
            If ``algorithm_path`` is not a ``str``.

        See Also
        --------
        generate :
            Called if the maze has not been generated. It raises
            ``MazeTypeError`` if ``algorithm`` is not a ``str``, and
            ``MazeValueError`` if it is not a supported name.

        Notes
        -----
        The call may change the state of the instance: if the maze was not
        generated, it is generated with ``algorithm``.

        Examples
        --------
        In a perfect maze with three columns and one row the path crosses two
        passages, both to the east, so the line of directions has two letters:
        one for each passage, not for each of the three cells. The maze is
        generated by the call.

        >>> maze = MazeGenerator(3, 1, entry=(0, 0), _exit=(2, 0), seed=7)
        >>> print(maze.serialize("bfs", "wilson"), end="")
        d57
        <BLANKLINE>
        0,0
        2,0
        EE
        """

        if not isinstance(algorithm_path, str):
            raise MazeTypeError("Algorithm must be a str.")

        if algorithm_path not in ("a_star", "bfs"):
            raise MazeValueError("Algorithm must be 'a_star' or 'bfs'.")

        if not self._generated:
            if algorithm is None:
                raise MazeValueError("Missing algorithm name: Maze "
                                     "must be generated before its string "
                                     "representation can be obtained.")
            self.generate(algorithm)

        segments: list[FloatGeometry] = self.solve(algorithm_path)
        directions = {complex(0, 1) ** i: "ENWS"[i] for i in range(4)}

        output = [str(self)]

        if (_len := len(segments)) == 1:
            output.append(directions[self._exit - self._entry])
            output.append("\n")
            return "".join(output)

        i = 0
        while i < _len:
            p1, p2 = segments[i]

            if i == _len - 1:
                prev = segments[i - 1]
                start = p1 if p1 in prev else p2
                end = p2 if start == p1 else p1

            else:
                next = segments[i + 1]
                end = p1 if p1 in next else p2
                start = p2 if end == p1 else p1

            output.append(directions[complex(*end) - complex(*start)])
            i += 1

        output.append("\n")

        return "".join(output)
