*This project has been created as part of the 42 curriculum by aseveri,
elvigonz.*

# mazegen

`mazegen` is a standalone Python package that generates and solves mazes on
a rectangular lattice, optionally around a pattern of closed cells such as
the "42" one. It needs the standard library only and is independent of any
rendering: every result is made of plain tuples and numbers, so a terminal
renderer, `matplotlib` or any other drawing library can use it as it is.

A single class, `MazeGenerator`, generates and solves the mazes and gives
access to their structure and solutions; the other public names are the
ready-made "42" pattern and the exceptions. The complete reference is in the
docstrings, written in the NumPy style (`help(mazegen.MazeGenerator)`); this
page is the short guide.

## Installation

The package is distributed as a source archive, installable with pip
(Python 3.10 or later):

```sh
pip install mazegen-1.2.0.tar.gz
```

To rebuild the archive from the sources, in a virtual environment, from the
folder that contains `pyproject.toml`:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install build
.venv/bin/python -m build --sdist
```

The archive is written in `dist/`.

## Basic example

```python
>>> from mazegen import MazeGenerator
>>> maze = MazeGenerator(21, 11, entry=(0, 0), _exit=(20, 10), seed=42)
>>> maze.add_pattern()                    # optional: the "42", centred
>>> maze.generate("algebraic_traversal")  # or "wilson"
>>> walls = maze.get_segments()           # the structure, as wall segments
>>> path = maze.solve("a_star")           # a shortest path; or "bfs"
>>> print(maze.serialize("bfs"), end="")  # the maze and its solution as text
d53d55179157955179553
93c553c56c53a93c38792
ac13bc53953c46c3aa96e
abac2bfaafaffffec6c53
c2ad46fc6f8557f955392
bac553ffffaffff853c6a
869554793fafd55296b96
c3a95396afaffffec3c2b
96ac3c6947ab95513c3c6
c3c3ad3c556c693ac3c53
d47c4545555556c6d4556
<BLANKLINE>
0,0
20,10
EESEEESEESSENNEESSSSSSSWWWNENNWSWSWNWWSESSEEEEEEEEENESENNESESEEE

```

## Parameters

<table>
  <tr><th>Parameter</th><th>Meaning</th></tr>
  <tr><td><code>columns</code>, <code>rows</code></td>
      <td>Size of the maze, in cells; each from 1 to 500.</td></tr>
  <tr><td><code>entry</code>, <code>_exit</code></td>
      <td>Zero-based <code>(x, y)</code> indices of two different cells,
          in the frame of the caller (see <em>Coordinates</em>).</td></tr>
  <tr><td><code>seed</code></td>
      <td>Seed of the private random generator of the instance: two
          instances with the same seed, subjected to the same calls, build
          the same mazes.</td></tr>
  <tr><td><code>perfect</code></td>
      <td><code>True</code> (default): a perfect maze. <code>False</code>:
          an imperfect one (see <em>Perfect and imperfect
          mazes</em>).</td></tr>
</table>

`generate(algorithm, animation=False, perfect=None)` takes the name of the
algorithm, `"algebraic_traversal"` or `"wilson"`, and can override `perfect`
for a single call. `add_pattern(pattern=pattern_42, included=True)` accepts
any tuple of one-based `(x, y)` cells and centres it in the maze; it raises
`MazePatternValueError` when the maze is too small for it. The cells that
can be visited must form a connected region: a pattern must not enclose any
of them, as a ring would (this is not checked).

```python
>>> maze = MazeGenerator(21, 11, entry=(0, 0), _exit=(20, 10), seed=42,
...                      perfect=False)
>>> maze.add_pattern()
>>> maze.generate("algebraic_traversal")
>>> len(maze.get_segments())              # 288 walls in the perfect maze
265

```

## Coordinates

The maze lies in a plane equipped with a Cartesian frame `(O; x, y)`, with
the x axis pointing east (right) and the y axis pointing north (up). Every
cell is a unit square, hence every wall has length 1.

* A *vertex* is a lattice point `(x, y)`, with `0 <= x <= columns` and
  `0 <= y <= rows`.
* A *cell* is a square, hence it has an extension; it is identified by the
  vertex at the **upper-right** corner of its square. The cell with zero-based
  index `(cx, cy)` (with `0 <= cx < columns` and `0 <= cy < rows`) occupies the
  square `[cx, cx + 1] x [cy, cy + 1]` and is identified by the vertex
  `(cx + 1, cy + 1)`.
* The caller refers to the entry and the exit cells by a pair `(x, y)` of
  indices in a second frame. The two frames are related by the transformation
  `t(x, y) := (x, rows - 1 - y)`. Hence the origin of the second frame is
  represented, with respect to the first, by the pair of indices
  `(0, rows - 1)`, with the x axis pointing east (right) and the y axis
  pointing south (down). The transformation `t` is a bijection of the set of
  indices onto itself: the pair `(x, y)` denotes the cell of zero-based index
  `(cx, cy) = t(x, y)`. Since `t` is an involution, `t(t(x, y)) = (x, y)`, the
  same transformation takes an index back to the frame of the caller. The cells
  of a pattern are given in the frame of the pattern, defined in
  `MazeGenerator.add_pattern`.

Every geometric result is a *pair of points*, each point being a pair of
coordinates `(x, y)` in the plane; for instance `((0, 1), (1, 1))`. Its
meaning depends on the result:

* walls, which are the sides of the squares of the cells, and the segments
  yielded while generating, are unit segments, horizontal or vertical,
  between two vertices;
* the entry, the exit and the cells of the pattern are returned as the pair
  of opposite vertices that identifies their square, the lower-left one
  followed by the upper-right one;
* the solution path is a sequence of unit segments, each joining the
  centres of two adjacent cells, which therefore have float coordinates.

Every pair lists its two points in lexicographic order, comparing each point
as a pair `(x, y)`: the point with the smaller `x` comes first, and the one
with the smaller `y` when the `x` are equal. A given pair therefore has a
single canonical representation, independent of how it was computed, and the
output can be fed to renderers that invert or mirror an axis without any
assumption on the way a segment was traversed.

## Mathematical model

The geometry and the algebra of the model are based on an affine space `E`
with group of translations a Euclidean vector space `V` of dimension 2: the
real vector space `C` of the complex numbers (equipped with the standard scalar
product, defined as the real part of the Hermitian product, which naturally
induces the norm `||v|| := sqrt(<v,
v>) = sqrt(Re(v * conj(v))) = sqrt(Re(v)**2 + Im(v)**2) = |v|`, which
allows one to define the distance `d(P, Q) := ||Q - P||` between two points
of `E`, and the angle `theta := arccos(<v, w> / (||v|| * ||w||))` between two
non-zero vectors), together with the properties and the usual terminology
associated with and derived from them. Points and vectors are represented
by complex numbers; the results handed back to the caller are expressed
through their real and imaginary parts, as Cartesian coordinates. Under the
identification `z <-> (Re(z), Im(z))`, the frame `(O; x, y)` of *Coordinates*
corresponds to the canonical frame `(0; 1, i)` of `C`.

The directions East, North, West and South are encoded by the index `d` in
`{0, 1, 2, 3}`, in this order, and modelled by the unit vector (versor)
`i**d` (`i` is the imaginary unit, `complex(0, 1)` in the code), that is
`1`, `i`, `-1` and `-i`. Hence:

* `z + i**d` is the cell adjacent to the cell `z` in direction `d`: the side
  of a cell is 1, so it gives the coordinates of the next cell;
* the map `d -> d ^ 2` (bitwise XOR with 2) associates with each direction
  the opposite one, because `i**(d ^ 2) == -(i**d)`;
* multiplying a vector by `i` rotates it by `pi / 2` counter-clockwise, so a
  vector of direction `d` becomes a vector perpendicular to the direction
  `d`.

The four walls of a cell are the sides of its square. They are indexed like
the directions: wall `w` in `{0, 1, 2, 3}` is the East, North, West or South
side of the cell `z`, that is the side that `z` and the adjacent cell
`z + i**w` have in common; the line that contains it has `i * i**w` as a
direction vector, which is perpendicular to `i**w`. The wall between two
adjacent cells is stored twice, as wall `w` of `z` and as wall `w ^ 2` of
`z + i**w`, and the two copies are always modified together.

## Perfect and imperfect mazes

A perfect maze has exactly one path between any two cells that can be
visited; an imperfect one has more than one between some pairs of cells,
that is, it contains cycles. An imperfect maze is built as a perfect one
first, with either generation algorithm, and then modified by a
post-processing pass. On the cells that can be visited, the pass guarantees
that:

* each of them is still reachable from every other one;
* there is no dead end (a cell with three closed walls), except those that
  the pattern makes unavoidable;
* there is no fully open 3 x 3 area (one with no closed wall inside it);
* at least two independent cycles exist, unless the pattern leaves room for
  fewer (it never does with `pattern_42`).

The dead ends that remain depend only on the shape of the pattern and on
where it is placed: with `pattern_42` the only ones are the two at the ends
of the closed pockets of the "2". The four corners of the maze, and the cell
or cells at its centre, are open corridors, unless the pattern prevents it.

An imperfect maze needs at least 2 rows, 2 columns and 6 cells (2 x 3 or
3 x 2), otherwise `MazeValueError` is raised. The kind of maze can be chosen
for a single call with `generate(algorithm, perfect=False)`.

```python
>>> maze = MazeGenerator(9, 9, entry=(0, 0), _exit=(8, 8), seed=3)
>>> maze.generate("algebraic_traversal")
>>> len(maze.get_segments())              # a perfect 9 x 9 maze: 100 walls
100
>>> maze.generate("algebraic_traversal", perfect=False)
>>> len(maze.get_segments()) < 100        # cycles: fewer walls
True

```

## Generation algorithms

The algorithm is chosen by name in `generate`.

<table>
  <tr><th>Name</th><th>Description</th></tr>
  <tr><td><code>"algebraic_traversal"</code></td>
      <td>The <em>Algebraic Traversal</em>, a personal algorithm. Each cell
          keeps the directions still allowed and its rank in the order of
          discovery; when the exploration ahead is exhausted, the traversal
          goes back along that order, with no explicit stack. It produces
          long winding corridors. It is called algebraic because of the
          modelling of its states and operations (see
          <a href="#mathematical-model">Mathematical model</a>): for
          instance, the cell adjacent to <code>z</code> in direction
          <code>d</code> is <code>z + i**d</code>, the opposite direction is
          <code>d ^ 2</code>, and the presence of allowed directions is
          tested through a sum.</td></tr>
  <tr><td><code>"wilson"</code></td>
      <td>Wilson's algorithm, based on loop-erased random walks: it generates
          a perfect maze on the cells that can be visited as a sample of the
          uniform distribution, hence without bias: no feature of the maze,
          such as long corridors or dead ends, is favoured. The walls of each
          walk are removed from the tree towards the start of the walk, so that
          in an animation every branch grows out of the tree.</td></tr>
</table>

In both cases the removed walls form a tree that spans all the cells that
can be visited, which is why they must form a connected region.

## Solving algorithms

The algorithm is chosen by name in `solve`.

<table>
  <tr><th>Name</th><th>Description</th></tr>
  <tr><td><code>"bfs"</code></td>
      <td>Breadth-first search, from the exit to the entry.</td></tr>
  <tr><td><code>"a_star"</code></td>
      <td>A* search, from the exit to the entry, with the Manhattan
          distance as heuristic.</td></tr>
</table>

Both return a shortest path, listed from the entry to the exit, and leave
the maze unchanged. In a perfect maze the path is unique, so they return the
same one; in an imperfect maze there may be several shortest paths, and the
two algorithms need not return the same one.

```python
>>> maze = MazeGenerator(9, 9, entry=(0, 0), _exit=(8, 8), seed=3)
>>> maze.generate("wilson")
>>> maze.solve("bfs") == maze.solve("a_star")   # perfect: a single path
True

```

## Step-by-step generation and solving

With `animation=True`, `generate` and `solve` return a generator that
yields one segment at a time: the wall whose state has just changed, or the
next segment of the path, from the entry to the exit. The maze can be
inspected between two steps, so the generator can be used, for example, to
render the construction or the solution as an animation, drawing each segment
as it arrives.

The maze counts as generated only when the generator is exhausted: if the
generator is abandoned half way, the maze remains partially generated and
cannot be solved (`solve` raises `MazeValueError`).

```python
>>> maze = MazeGenerator(6, 4, entry=(0, 0), _exit=(5, 3), seed=7)
>>> steps = maze.generate("wilson", animation=True)
>>> next(steps)                           # the first wall removed
((2, 2), (2, 3))
>>> len(maze.get_segments())
57
>>> for _ in steps:
...     pass
>>> len(maze.get_segments())
35

```

The solution can be followed in the same way:

```python
>>> walker = maze.solve("bfs", animation=True)
>>> next(walker)                          # the first segment of the path
((0.5, 2.5), (0.5, 3.5))
>>> len(list(walker)) + 1 == len(maze.solve("bfs"))
True

```

## Accessing the structure

<table>
  <tr><th>Call</th><th>Result</th></tr>
  <tr><td><code>get_segments()</code></td>
      <td>The walls currently present, one unit segment
          <code>((x1, y1), (x2, y2))</code> for each, outer boundary
          included.</td></tr>
  <tr><td><code>get_entry()</code>, <code>get_exit()</code></td>
      <td>The square of the cell, as its lower-left and upper-right
          vertices.</td></tr>
  <tr><td><code>get_pattern()</code></td>
      <td>The squares of the pattern cells, in the same form.</td></tr>
  <tr><td><code>str(maze)</code></td>
      <td>One hexadecimal digit for each cell, rows from top to bottom;
          a set bit is a closed wall: 1 north, 2 east, 4 south, 8 west.
          Then an empty line, the entry and the exit.</td></tr>
  <tr><td><code>columns</code>, <code>rows</code></td>
      <td>Size of the maze (read-only).</td></tr>
</table>

```python
>>> maze = MazeGenerator(6, 4, entry=(0, 0), _exit=(5, 3), seed=7)
>>> maze.generate("wilson")
>>> maze.get_entry(), maze.get_exit()
(((0, 3), (1, 4)), ((5, 0), (6, 1)))
>>> len(maze.get_segments())              # 58 walls at first, 23 removed
35
>>> print(maze, end="")
9793bb
c16c2a
941782
c7c7ee
<BLANKLINE>
0,0
5,3

```

## Accessing a solution

`solve(algorithm)` returns a shortest path from the entry to the exit as a
list of unit segments joining the centres of adjacent cells, in travelling
order. `serialize(algorithm)` returns the text of `str(maze)` followed by
the same path as one letter (`N`, `E`, `S`, `W`) for each step. Both raise
`MazeValueError` if the maze has not been generated yet.

```python
>>> path = maze.solve("bfs")
>>> path[0]                               # from the centre of the entry
((0.5, 2.5), (0.5, 3.5))
>>> len(path) == len(maze.solve("a_star"))
True
>>> maze.serialize("bfs").splitlines()[-1]
'SEENESESES'

```

## State of the instance

The state of the instance is kept coherent whatever the order in which the
public methods are called:

* *Generated or not.* A maze counts as generated only when its generation
  has completed. With `animation=True` (in `generate`) this happens when the
  returned generator is exhausted (its `StopIteration`), not when the last
  segment is received. Until then `solve` raises `MazeValueError`.
* *Observability.* The lattice is updated before each segment is yielded, so
  between two `next()` calls the instance is in a well-defined intermediate
  state that can be inspected with `get_segments` or `str`.
* *Restoration.* `generate` and `add_pattern` first restore the initial
  lattice, with the pattern applied if there is one. Every generator
  returned by `generate` and `solve` for the previous maze is closed (it
  raises `StopIteration` if advanced) and the maze is marked as not
  generated.
* *Validation.* Arguments are checked before any state is modified, so a
  call rejected for an invalid argument leaves the instance unchanged.
* *Solving.* Solvers do not modify the lattice. Any number of them, with the
  same or with different algorithms, can run on the same generated maze;
  with `animation=True` (in `solve`), their generators can be advanced
  independently of one another.
* *Reproducibility.* The instance owns a `random.Random` seeded with `seed`;
  the global state of `random` is neither read nor changed. Only `generate`
  draws random numbers, both to build the perfect maze and, if requested, in
  the imperfect post-processing pass; `add_pattern` and the solvers draw
  none. With `animation=True` (in `generate`) the draws are the same and in
  the same order, but they take place step by step, as the generator is
  advanced. Hence two instances with the same `seed`, subjected to the same
  sequence of calls, generate the same mazes, whether or not `animation` is
  used. On a single instance, instead, each call to `generate` continues the
  stream from where the previous call left it, so each completed maze is
  built from values of the stream that the previous ones did not use.

  ```python
  >>> maze = MazeGenerator(6, 4, entry=(0, 0), _exit=(5, 3), seed=7)
  >>> maze.generate("wilson")
  >>> first = str(maze)
  >>> maze.generate("wilson")               # discards the first maze
  >>> first != str(maze)                    # the stream continues: new maze
  True
  >>> other = MazeGenerator(6, 4, entry=(0, 0), _exit=(5, 3), seed=7)
  >>> other.generate("wilson")
  >>> other.generate("wilson")
  >>> str(other) == str(maze)               # same seed, same calls, same maze
  True

  ```

  `random` does not guarantee that its algorithms are stable across Python
  versions: the same seed gave identical mazes on Python 3.10 to 3.14 in the
  tests carried out, which is an observation and not a guarantee.

## Errors

Every error reported by the package derives from `MazeError`. Invalid types
raise `MazeTypeError` (also a `TypeError`), invalid values `MazeValueError`
(also a `ValueError`); the pattern has its own `MazePatternTypeError` and
`MazePatternValueError`, which derive from them.

```python
>>> from mazegen import MazeError
>>> try:
...     MazeGenerator(0, 4, entry=(0, 0), _exit=(1, 1), seed=1)
... except MazeError as error:
...     print(type(error).__name__, "-", error)
MazeValueError - Columns must be greater than or equal to 1.

```

## Quality checks

The package is checked with the tools of the `dev` extra, whose versions are
pinned in `pyproject.toml`:

<table>
  <tr><th>Tool</th><th>What it checks</th></tr>
  <tr><td>flake8</td>
      <td>The style of the code, with its default settings.</td></tr>
  <tr><td>mypy</td>
      <td>The type hints, in strict mode (<code>--strict</code>). The
          package is typed: it ships the PEP 561 marker
          <code>py.typed</code>.</td></tr>
  <tr><td>Ruff</td>
      <td>The docstrings: their form, in the NumPy convention, and their
          consistency with the code (rules <code>D</code> and
          <code>DOC</code>).</td></tr>
  <tr><td>pytest</td>
      <td>The examples in the docstrings (doctests).</td></tr>
</table>

To run them on the contents of the archive:

```sh
pip install "mazegen-1.2.0.tar.gz[dev]"
tar xzf mazegen-1.2.0.tar.gz
cd mazegen-1.2.0
flake8 mazegen
mypy mazegen --strict
ruff check mazegen
pytest
```

The examples in this page can be run too, from the same folder:
`python -m doctest -o NORMALIZE_WHITESPACE README_MAZEGEN.md`.

## References

### Mathematics

* Kieran G. O'Grady, *Algebra Lineare e Geometria*, Sapienza Università di
  Roma.
* Edoardo Sernesi, *Geometria 1*, second revised and expanded edition,
  Bollati Boringhieri.

### Algorithms

* David B. Wilson, "Generating random spanning trees more quickly than the
  cover time", STOC '96, Philadelphia, ACM, 1996.
* Peter E. Hart, Nils J. Nilsson, Bertram Raphael, "A formal basis for the
  heuristic determination of minimum cost paths", IEEE Transactions on
  Systems Science and Cybernetics 4(2), 100-107, 1968.
* Edward F. Moore, "The shortest path through a maze", Proceedings of the
  International Symposium on the Theory of Switching, Part II, Harvard
  University Press, 1959, pp. 285-292.
* Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein,
  *Introduction to Algorithms*, fourth edition, The MIT Press, 2022.

### Python and tools

* numpydoc, "Style guide":
  <https://numpydoc.readthedocs.io/en/latest/format.html>
* PEP 8, "Style Guide for Python Code":
  <https://peps.python.org/pep-0008/>
* PEP 561, "Distributing and Packaging Type Information":
  <https://peps.python.org/pep-0561/>
* mypy, "The mypy command line":
  <https://mypy.readthedocs.io/en/latest/command_line.html>
* Flake8, "Your Tool For Style Guide Enforcement":
  <https://flake8.pycqa.org/>
* Ruff, documentation:
  <https://docs.astral.sh/ruff/>
* pytest, "How to run doctests":
  <https://docs.pytest.org/doctest.html>

## Authors

**Alessio Severi** — architecture and development of the package `mazegen`.

* Architecture of the package and technical design.
* Implementation of all the Python source code, docstrings included.
* Debugging and validation of the methods of `MazeGenerator` and of the package
  as a whole.
* Build configuration and packaging, and verification of the build and of the
  installation.
* Documentation of the package.

**James Gonzales Oyolo** — verification and testing of the package `mazegen`.

* Verification of the installation from the archive, following the instructions
  of this document.
* Checks of the package: the generation and the solving algorithms, and the
  handling of invalid parameters.
* Checks of the output files of the mazes generated with the package, with
  `maze_analyzer.py`, the script provided with the subject.
* Execution of the quality checks described in the section "Quality checks".
* Verification of the requirements of the subject that concern the package, the
  bonus ones included.

## License

Copyright (C) 2026 Alessio Severi

`mazegen` is distributed under the GNU General Public License version 3
only (`GPL-3.0-only`). The full text of the license is in `LICENSE.md`.
