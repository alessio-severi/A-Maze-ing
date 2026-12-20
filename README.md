![Score](https://img.shields.io/badge/Score-125%2F100-brightgreen)

*This project has been created as part of the 42 curriculum by aseveri,
elvigonz.*

# A-Maze-ing

A-Maze-ing is a project of the 42 curriculum. The subject asks for a Python
program that reads a configuration file with some mandatory keys and generates
a random maze, reproducible through a seed, with an entry and an exit that
are different cells and with a "42" pattern made of closed cells that cannot be
visited. If `PERFECT=True` the maze must be perfect (with a single path between
the entry and the exit); if `PERFECT=False` (the default), it must be a board
directly usable by a Pac-Man-like game.

The program must write the maze to a file with a hexadecimal representation
of the walls, followed by the entry, the exit and a shortest path from the
entry to the exit. It must also display the maze, with a terminal ASCII
rendering or a graphical display using the MiniLibX (MLX) library, and with
user interactions: at least to generate a new maze, to show or hide the
shortest path from the entry to the exit, to change the colours of the walls
and, as in the example of the subject, to quit the program with a command of
its own, without interrupting it.

The generation of the maze must be a class (for example `MazeGenerator`) of a
standalone module that can be imported in later projects and installed with
pip from a single file, named `mazegen-*`, at the root of the repository. The
module must give access to the structure of the maze and to at least one
solution.

## Contents

* [Description](#description)
* [Instructions](#instructions)
* [Configuration file](#configuration-file)
* [Using the application](#using-the-application)
* [Error handling](#error-handling)
* [Project structure](#project-structure)
* [Algorithms](#algorithms)
* [Output file](#output-file)
* [Reusable code](#reusable-code)
* [The mazegen package](#the-mazegen-package)
* [Quality checks](#quality-checks)
* [Team and project management](#team-and-project-management)
* [Resources](#resources)
* [Project license](#project-license)

## Description

A-Maze-ing is a complete application for the terminal, written in Python,
that reads a configuration file, generates, solves and displays mazes, and
writes them to an output file. It is organized in reusable components: three
standalone packages, `mazegen`, for the generation and the solving of mazes,
`graphics`, for creating figures in the terminal, and `graphics_utils`, a
package that adds functionality to `graphics`. The mazes are random, but the
same seed always gives the same sequence of mazes.

![Four mazes drawn in the terminal](docs/examples.png)

*Screenshots of four mazes drawn in the terminal, with the themes Galaxy and
Cyberpunk (top) and Atlantis and Ariadne (bottom). The width of the walls and
the texture of the pattern "42" are also chosen from the menu.*

### Features

* Configuration file with the six keys of the subject and additional keys for
  the drawing and the animation; an invalid file gives an error message and the
  exit status 1 (see [Configuration file](#configuration-file)).
* Interactive and responsive menu, used with the mouse or the keyboard, to
  start the actions and choose the settings; it adapts to the size of the
  terminal (see [Using the application](#using-the-application)).
* Two generation algorithms, chosen from the menu: the *Algebraic Traversal*, a
  personal algorithm, and Wilson's algorithm (see [Generation](#generation)).
* Perfect mazes (`PERFECT=True`: exactly one path between entry and exit) and
  imperfect ones (`PERFECT=False`: a board for a Pac-Man-like game, with
  cycles, no 3 x 3 open areas and no dead ends except those of the pattern).
  See [Perfect and imperfect mazes](#perfect-and-imperfect-mazes).
* The "42" pattern, drawn with closed cells that cannot be visited, in the
  middle of the maze (see [The 42 pattern](#the-42-pattern)).
* Two solving algorithms, chosen from the menu: breadth-first search and A*
  (see [Solving](#solving)).
* Display in the terminal, without any graphics library: the maze is drawn in a
  figure by `graphics`, a standalone package of the project for creating
  static, animated and interactive figures in the terminal (see
  [Reusable code](#reusable-code) and [Terminal size](#terminal-size)).
* Three kinds of animation, chosen from the menu: the generation of the maze,
  the search of the shortest path from the entry to the exit, or both (see
  [Settings of the menu](#settings-of-the-menu)); interactive through keyboard
  commands: pause, resume and display of the last frame (see [Keyboard commands
  while a maze is displayed](#keyboard-commands-while-a-maze-is-displayed));
  with five speeds, chosen from the menu, and a target number of images per
  second, set in the configuration file (see [Settings of the
  menu](#settings-of-the-menu) and [Keys](#keys)).
* Eight colour themes, seven predefined and one defined in the configuration
  file (see [Themes](#themes)).
* Drawing settings: five wall widths and two textures of the "42" pattern,
  chosen from the menu (see [Settings of the menu](#settings-of-the-menu)), and
  the format of the figure and the paddings, set in the configuration file (see
  [Restrict mode: the accepted values](#restrict-mode)).
* Output file in the format of the subject, with the entry, the exit and a
  shortest path from the entry to the exit (see [Output file](#output-file)).

The features are only presented here: the code is documented through
docstrings in the NumPy style, which describe in detail the implementation
and the working of the components. They are checked with Ruff (see
[Quality checks of the project](#quality-checks-of-the-project)).

## Instructions

### Requirements

* Python 3.10 or later. The Makefile creates the virtual environments with
  `python3`, in the rules `install`, `build-package`, `test-package` and
  `run-with-package`; the other rules use the environments already created.
  To use another version, add `PYTHON=python3.13` (for example) to the
  command:

  ```sh
  make install PYTHON=python3.13
  ```

  or set it once for the whole terminal session:

  ```sh
  export PYTHON=python3.13
  ```
* `make` and `bash`, to use the Makefile (macOS and Linux; on Windows, use
  WSL or the manual commands below).
* A terminal that supports 24-bit colours and is large enough for the maze:
  see [Terminal size](#terminal-size).
* The libraries listed in `requirements.txt` (`textual`, `rich` and
  `typing_extensions`), installed in a virtual environment by `make install`.

### Install and run

```sh
make install     # creates .venv and installs the libraries and the tools
make run         # runs the application with config.txt
```

`make run` is a short form of `python a_maze_ing.py config.txt` in the
virtual environment `.venv`. To use another configuration file (a relative
path is resolved from the root folder of the project):

```sh
make run CONFIG=other.txt
```

The same, without `make`:

```sh
python3 -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python a_maze_ing.py config.txt
```

The other rules of the Makefile are listed by `make`, with no arguments.

<table>
  <tr><th>Rule</th><th>What it does</th></tr>
  <tr><td><code>make install</code></td>
      <td>Creates <code>.venv</code> and installs the libraries of the
          application and the development tools.</td></tr>
  <tr><td><code>make run</code></td>
      <td>Runs the application with <code>CONFIG</code> (default
          <code>config.txt</code>).</td></tr>
  <tr><td><code>make debug</code></td>
      <td>Runs the application under <code>pdb</code>, stopped at the first
          line.</td></tr>
  <tr><td><code>make lint</code></td>
      <td>flake8 and mypy with the options that the subject asks for.</td></tr>
  <tr><td><code>make lint-strict</code></td>
      <td>flake8 and <code>mypy --strict</code>.</td></tr>
  <tr><td><code>make check</code></td>
      <td><code>lint-strict</code>, then Ruff on the docstrings and pytest
          (which also runs the examples in the docstrings).</td></tr>
  <tr><td><code>make build-package</code></td>
      <td>Builds <code>mazegen-1.2.0.tar.gz</code> in <code>dist/</code>, in
          its own environment <code>.venv-mazegen</code>.</td></tr>
  <tr><td><code>make test-package</code></td>
      <td>Builds the archive, installs it and runs the checks on the
          extracted folder.</td></tr>
  <tr><td><code>make run-with-package</code></td>
      <td>Builds the archive and runs the application with the installed
          package (see below).</td></tr>
  <tr><td><code>make clean</code>, <code>make fclean</code></td>
      <td>Delete the caches; <code>fclean</code> also deletes every virtual
          environment.</td></tr>
</table>

### Run the application with the installed package

In the repository the application imports the folder `mazegen` from the root
folder of the project. To check that it also works with `mazegen` installed
from the archive, as a user of the package would have it, use two virtual
environments: one to build the archive, and one, new, to install it together
with the libraries of the application and to run the application from a copy
that does not contain the folder `mazegen`. The Makefile performs all the
steps with one command:

```sh
make run-with-package
```

The same, step by step, from the root folder of the project:

```sh
# 1. Build the archive mazegen-1.2.0.tar.gz in dist/
python3 -m venv .venv-mazegen
source .venv-mazegen/bin/activate
pip install build==1.6.1
python -m build --sdist
rm -rf mazegen.egg-info
deactivate

# 2. A copy of the application WITHOUT the folder mazegen
mkdir -p run/app
cp -R a_maze_ing.py theme.py graphics graphics_utils menu nio config.txt \
   run/app

# 3. A second, new environment: the archive and the libraries together
python3 -m venv run/.venv
source run/.venv/bin/activate
pip install dist/mazegen-1.2.0.tar.gz -r requirements.txt

# 4. Check where Python imports mazegen from, then run the application
cd run/app
python -I -c "import mazegen; print(mazegen.__file__)"
python a_maze_ing.py config.txt
```

The path printed by the check must be inside `run/.venv`, in
`site-packages`: the copy in `run/app` has no `mazegen` folder, so Python can
only find the installed package. Delete the `run` folder afterwards.

To only build and check the package, without the application, use `make
test-package`; the details are in [The mazegen package](#the-mazegen-package).

## Configuration file

The application reads a configuration file given on the command line
(`python a_maze_ing.py config.txt`). A default one, `config.txt`, is in the
root folder of the repository. A relative path is resolved from the root
folder of the project, not from the current directory.

### Format

* One `KEY=VALUE` pair per line, with a single `=`: no space is allowed
  immediately before or after the `=`, because it would become part of the key
  or of the value. Spaces before the key and after the value are ignored, so a
  line may be indented or end with spaces.
* A `#` starts a comment, which runs to the end of the line (it may follow a
  pair). Blank lines are ignored.
* Every key listed below is **mandatory**: a missing key is an error. An
  unknown key is an error too. If a key appears more than once, the last
  value is used.
* Keys and values are case-sensitive.
* If the file is not valid, the application writes the error on the standard
  error stream, in red, and ends with exit status 1.

The six keys of the subject describe the maze; the others are additional
keys for the drawing and the animation.

### Keys

<table>
  <tr><th>Key</th><th>Meaning</th><th>Accepted values</th>
      <th>In <code>config.txt</code></th></tr>
  <tr><th colspan="4">Maze (keys of the subject)</th></tr>
  <tr><td><code>WIDTH</code></td><td>Width of the maze, in cells.</td>
      <td>An integer from 1 to 500.</td><td><code>45</code></td></tr>
  <tr><td><code>HEIGHT</code></td><td>Height of the maze, in cells.</td>
      <td>An integer from 1 to 500.</td><td><code>25</code></td></tr>
  <tr><td><code>ENTRY</code></td>
      <td>Cell of the entry, as <code>x,y</code>: <code>x</code> counts the
          columns from the left and <code>y</code> the rows from the top,
          both from 0.</td>
      <td>Two integers separated by a comma, inside the maze, different
          from <code>EXIT</code> and not on a cell of the 42 pattern.</td>
      <td><code>4,20</code></td></tr>
  <tr><td><code>EXIT</code></td><td>Cell of the exit, in the same way.</td>
      <td>As <code>ENTRY</code>.</td><td><code>39,2</code></td></tr>
  <tr><td><code>OUTPUT_FILE</code></td>
      <td>File where the maze is saved (see <a href="#output-file">Output
          file</a>). A relative path is resolved from the root folder of the
          project; an existing file is overwritten and its folder must
          exist.</td>
      <td>A path that ends in <code>.txt</code>.</td>
      <td><code>maze.txt</code></td></tr>
  <tr><td><code>PERFECT</code></td>
      <td>Kind of maze: perfect (exactly one path between two cells) or
          imperfect (with cycles, see
          <a href="#perfect-and-imperfect-mazes">Perfect and imperfect
          mazes</a>).</td>
      <td><code>True</code> or <code>False</code>. An imperfect maze needs at
          least 2 rows, 2 columns and 6 cells.</td>
      <td><code>False</code></td></tr>
  <tr><th colspan="4">Additional keys: generation and animation</th></tr>
  <tr><td><code>SEED</code></td>
      <td>Seed of the random numbers: the same seed and the same actions
          give the same sequence of mazes.</td>
      <td>An integer.</td><td><code>42</code></td></tr>
  <tr><td><code>FPS</code></td>
      <td>Target number of images per second of the animations (the number
          of images per second actually reached depends on this target and on
          the speed of execution of the program).</td>
      <td>An integer greater than 0.</td><td><code>50</code></td></tr>
  <tr><th colspan="4">Additional keys: drawing (restrict mode, see
      below)</th></tr>
  <tr><td><code>FIGURE_SIZE</code></td>
      <td>Format of the figure: the ratio between its width and its
          height.</td>
      <td>A name of the <a href="#figure_size">table below</a>.</td>
      <td><code>LARGE</code></td></tr>
  <tr><td><code>PADDING_TOP</code>, <code>PADDING_BOTTOM</code>,
          <code>PADDING_LEFT</code>, <code>PADDING_RIGHT</code></td>
      <td>Padding of the drawing area, in units of the side of a cell.</td>
      <td>One of the <a href="#padding_">values below</a>.</td>
      <td><code>0.2</code></td></tr>
  <tr><td><code>FIGURE_COLOR</code></td><td>Colour of the background.</td>
      <td rowspan="6">A name of the <a href="#colors">colour table</a>. The
          colours of the elements drawn must be all different (see
          <a href="#colors">Colours</a>).</td>
      <td><code>GT_DARK</code></td></tr>
  <tr><td><code>WALLS_COLOR</code></td><td>Colour of the walls.</td>
      <td><code>GT_GREEN</code></td></tr>
  <tr><td><code>PATTERN_42_COLOR</code></td><td>Colour of the 42 pattern.</td>
      <td><code>IVORY</code></td></tr>
  <tr><td><code>PATH_COLOR</code></td><td>Colour of the shortest path.</td>
      <td><code>GT_LIME</code></td></tr>
  <tr><td><code>ENTRY_COLOR</code></td><td>Colour of the entry cell.</td>
      <td><code>GOLD</code></td></tr>
  <tr><td><code>EXIT_COLOR</code></td><td>Colour of the exit cell.</td>
      <td><code>CORAL</code></td></tr>
</table>

The six colours define the theme *Custom* of the figure that contains the maze;
the other seven themes have predefined colours (see [Themes](#themes)).

### The 42 pattern

The maze contains a "42" made of closed cells, placed at its centre. It needs
a maze of at least 11 columns and 7 rows: in a smaller one the application
writes an error message, waits three seconds and goes on without the
pattern. The entry and the exit cannot be on the cells of the pattern.

![Three more mazes drawn in the terminal](docs/examples_2.png)

*Screenshots of three more mazes drawn in the terminal, with the themes Nova
and Giverny (top) and Neurodiktyon (bottom). The maze of the last one is twice
as wide as the others and its "Wall Width" is 1:1.*

### Example

The default configuration file, `config.txt`:

```
# A-Maze-ing configuration file.
#
# One KEY=VALUE pair per line, with a single "=" and no space immediately
# before or after it. Spaces at the start and at the end of a line are
# ignored. A "#" starts a comment, which runs to the end of the line. Every
# key below is mandatory. The keys and their accepted values are described in
# README.md.

# [BASIC_CONFIG]

# Size of the maze, in cells: integers from 1 to 500.
WIDTH=45
HEIGHT=25

# Entry and exit as x,y: x counts the columns from the left and y the rows
# from the top, both from 0. They must be different, inside the maze and not
# on a cell of the 42 pattern.
ENTRY=4,20
EXIT=39,2

# Output file: a path that ends in .txt. An existing file is overwritten.
OUTPUT_FILE=maze.txt

# True: perfect maze (one path between two cells). False: maze with cycles,
# usable as a board for a Pac-Man-like game.
PERFECT=False

# Seed of the random numbers (integer): the same seed and the same actions
# give the same sequence of mazes.
SEED=42

# Target number of images per second of the animations (integer above 0; the
# number of images per second actually reached depends on this target and on
# the speed of execution of the program).
FPS=50

# Format of the figure and padding of the drawing area: the accepted values
# are listed in README.md.
FIGURE_SIZE=LARGE
PADDING_TOP=0.2
PADDING_BOTTOM=0.2
PADDING_LEFT=0.2
PADDING_RIGHT=0.2

# Example of a maze too small for the 42 pattern, which needs at least 11
# columns and 7 rows: the application reports it and goes on without the
# pattern. To try it, replace the keys above with:
#   WIDTH=3
#   HEIGHT=2
#   ENTRY=0,1
#   EXIT=0,0

# [CUSTOM_THEME]

# Colours of the theme "Custom" of the figure: names of the colour table in
# README.md. The colours of the elements drawn must be all different.
FIGURE_COLOR=GT_DARK
WALLS_COLOR=GT_GREEN
PATTERN_42_COLOR=IVORY
PATH_COLOR=GT_LIME
ENTRY_COLOR=GOLD
EXIT_COLOR=CORAL
```

<a id="restrict-mode"></a>

### Restrict mode: the accepted values

The drawing keys are checked in the *restrict mode* of the package `graphics`:
the sizes, the colours and the other parameters of the drawing must belong to
fixed lists (the presets of `graphics_utils`), and any other value is an
error. The error is shown in the menu when the maze is drawn; the output file
is written anyway. These are the lists, with a sample of each colour.

<a id="figure_size"></a>

#### `FIGURE_SIZE`

`FIGURE_SIZE` sets the format of the figure, that is the ratio between its
width and its height, for instance 8:5 for `LARGE`. The size at which the
figure is drawn is not fixed by `FIGURE_SIZE`: it is determined by the maze
and by "Wall Width" (see [Terminal size](#terminal-size)).

<table>
  <tr><th colspan="2">Landscape</th><th colspan="2">Portrait</th>
      <th colspan="2">Square</th></tr>
  <tr><th>Value</th><th>Ratio</th><th>Value</th><th>Ratio</th>
      <th>Value</th><th>Ratio</th></tr>
  <tr><td><code>SMALL</code></td><td align="center">4:3</td>
      <td><code>PORTRAIT_SMALL</code></td><td align="center">3:4</td>
      <td><code>SQUARE_SMALL</code></td><td align="center">4:4</td></tr>
  <tr><td><code>MEDIUM</code></td><td align="center">6:4</td>
      <td><code>PORTRAIT_MEDIUM</code></td><td align="center">4:6</td>
      <td><code>SQUARE_MEDIUM</code></td><td align="center">6:6</td></tr>
  <tr><td><code>LARGE</code></td><td align="center">8:5</td>
      <td><code>PORTRAIT_LARGE</code></td><td align="center">5:8</td>
      <td><code>SQUARE_LARGE</code></td><td align="center">8:8</td></tr>
  <tr><td><code>EXTRA_LARGE</code></td><td align="center">10:6</td>
      <td><code>PORTRAIT_EXTRA_LARGE</code></td><td align="center">6:10</td>
      <td></td><td></td></tr>
</table>

The proportions of the maze are kept whatever the format of the figure. If
the format of the figure is not that of the maze with its paddings,
`(WIDTH + PADDING_LEFT + PADDING_RIGHT) : (HEIGHT + PADDING_TOP +
PADDING_BOTTOM)`, the maze does not fill the figure along one axis, and the
remaining space is distributed through two equal margins, one on each side,
thanks to the internal setting of the aspect `equal` of `Axes` in `graphics`,
which the application uses. There are no margins if the two formats
coincide; otherwise they grow with the difference between the formats. For a
given maze, `FIGURE_SIZE` therefore determines the margins.

<a id="padding_"></a>

#### `PADDING_TOP`, `PADDING_BOTTOM`, `PADDING_LEFT`, `PADDING_RIGHT`

The padding of the drawing area: the distance between the maze and each edge
of the drawing area, in units of the side of a cell. The accepted values are
the multiples of `0.2` from `0` to `2`:

<table>
  <tr><td><code>0</code></td><td><code>0.2</code></td><td><code>0.4</code></td>
      <td><code>0.6</code></td><td><code>0.8</code></td><td><code>1</code></td>
      <td><code>1.2</code></td><td><code>1.4</code></td>
      <td><code>1.6</code></td><td><code>1.8</code></td><td><code>2</code></td>
      </tr>
</table>

<a id="colors"></a>

#### Colours

In the configuration file, the values of the six `*_COLOR` keys must be one of
the names in the table below, that is an alias that makes the colour easier to
write: the RGB and hexadecimal values of the table are given for information
only, and they are not valid values for the keys.

Besides belonging to this table, as the restrict mode requires, the colours
are subject to a constraint of the project, which is independent of the
restrict mode: the colours of the elements drawn must be pairwise distinct,
so that each element of the maze can be told apart from the others. If the
constraint is not satisfied, the maze is not drawn and the menu reports an
error. The colour of the path is considered only when the path is drawn. The
similarity of shades is not checked: choosing colours that are clearly
distinguishable is left to the user.

<table>
  <tr><th>Group</th><th>Sample</th><th>Name</th><th>RGB</th><th>Hex</th></tr>
  <tr><td rowspan="8">Basic colours</td>
      <td><img src="docs/colors/WHITE.svg" alt=""></td>
      <td><code>WHITE</code></td><td>255, 255, 255</td><td>#FFFFFF</td></tr>
  <tr><td><img src="docs/colors/BLACK.svg" alt=""></td>
      <td><code>BLACK</code></td><td>0, 0, 0</td><td>#000000</td></tr>
  <tr><td><img src="docs/colors/RED.svg" alt=""></td><td><code>RED</code></td>
      <td>255, 0, 0</td><td>#FF0000</td></tr>
  <tr><td><img src="docs/colors/GREEN.svg" alt=""></td>
      <td><code>GREEN</code></td><td>0, 255, 0</td><td>#00FF00</td></tr>
  <tr><td><img src="docs/colors/BLUE.svg" alt=""></td>
      <td><code>BLUE</code></td><td>0, 0, 255</td><td>#0000FF</td></tr>
  <tr><td><img src="docs/colors/YELLOW.svg" alt=""></td>
      <td><code>YELLOW</code></td><td>255, 255, 0</td><td>#FFFF00</td></tr>
  <tr><td><img src="docs/colors/CYAN.svg" alt=""></td>
      <td><code>CYAN</code></td><td>0, 255, 255</td><td>#00FFFF</td></tr>
  <tr><td><img src="docs/colors/MAGENTA.svg" alt=""></td>
      <td><code>MAGENTA</code></td><td>255, 0, 255</td><td>#FF00FF</td></tr>
  <tr><td rowspan="5">Blues</td>
      <td><img src="docs/colors/SKY_BLUE.svg" alt=""></td>
      <td><code>SKY_BLUE</code></td><td>135, 206, 235</td><td>#87CEEB</td></tr>
  <tr><td><img src="docs/colors/ROYAL_BLUE.svg" alt=""></td>
      <td><code>ROYAL_BLUE</code></td><td>65, 105, 225</td><td>#4169E1</td>
      </tr>
  <tr><td><img src="docs/colors/DEEP_BLUE.svg" alt=""></td>
      <td><code>DEEP_BLUE</code></td><td>0, 70, 180</td><td>#0046B4</td></tr>
  <tr><td><img src="docs/colors/MIDNIGHT_BLUE.svg" alt=""></td>
      <td><code>MIDNIGHT_BLUE</code></td><td>25, 25, 112</td><td>#191970</td>
      </tr>
  <tr><td><img src="docs/colors/DARK_SLATE.svg" alt=""></td>
      <td><code>DARK_SLATE</code></td><td>58, 80, 125</td><td>#3A507D</td></tr>
  <tr><td rowspan="8">Greens</td>
      <td><img src="docs/colors/LIME.svg" alt=""></td>
      <td><code>LIME</code></td><td>50, 205, 50</td><td>#32CD32</td></tr>
  <tr><td><img src="docs/colors/EMERALD.svg" alt=""></td>
      <td><code>EMERALD</code></td><td>80, 200, 120</td><td>#50C878</td></tr>
  <tr><td><img src="docs/colors/SEA_GREEN.svg" alt=""></td>
      <td><code>SEA_GREEN</code></td><td>46, 139, 87</td><td>#2E8B57</td></tr>
  <tr><td><img src="docs/colors/TEAL.svg" alt=""></td>
      <td><code>TEAL</code></td><td>0, 128, 128</td><td>#008080</td></tr>
  <tr><td><img src="docs/colors/MINT.svg" alt=""></td>
      <td><code>MINT</code></td><td>152, 255, 152</td><td>#98FF98</td></tr>
  <tr><td><img src="docs/colors/LEAF_GREEN.svg" alt=""></td>
      <td><code>LEAF_GREEN</code></td><td>62, 104, 54</td><td>#3E6836</td></tr>
  <tr><td><img src="docs/colors/GT_GREEN.svg" alt=""></td>
      <td><code>GT_GREEN</code></td><td>92, 145, 85</td><td>#5C9155</td></tr>
  <tr><td><img src="docs/colors/GT_LIME.svg" alt=""></td>
      <td><code>GT_LIME</code></td><td>178, 211, 108</td><td>#B2D36C</td></tr>
  <tr><td rowspan="5">Other bright colours</td>
      <td><img src="docs/colors/ORANGE.svg" alt=""></td>
      <td><code>ORANGE</code></td><td>255, 165, 0</td><td>#FFA500</td></tr>
  <tr><td><img src="docs/colors/CORAL.svg" alt=""></td>
      <td><code>CORAL</code></td><td>255, 127, 80</td><td>#FF7F50</td></tr>
  <tr><td><img src="docs/colors/GOLD.svg" alt=""></td>
      <td><code>GOLD</code></td><td>255, 215, 0</td><td>#FFD700</td></tr>
  <tr><td><img src="docs/colors/VIOLET.svg" alt=""></td>
      <td><code>VIOLET</code></td><td>138, 43, 226</td><td>#8A2BE2</td></tr>
  <tr><td><img src="docs/colors/PINK.svg" alt=""></td>
      <td><code>PINK</code></td><td>255, 105, 180</td><td>#FF69B4</td></tr>
  <tr><td rowspan="14">Neon</td>
      <td><img src="docs/colors/ELECTRIC_CYAN.svg" alt=""></td>
      <td><code>ELECTRIC_CYAN</code></td><td>0, 245, 255</td><td>#00F5FF</td>
      </tr>
  <tr><td><img src="docs/colors/ELECTRIC_BLUE.svg" alt=""></td>
      <td><code>ELECTRIC_BLUE</code></td><td>0, 140, 255</td><td>#008CFF</td>
      </tr>
  <tr><td><img src="docs/colors/ICE_BLUE.svg" alt=""></td>
      <td><code>ICE_BLUE</code></td><td>165, 243, 252</td><td>#A5F3FC</td></tr>
  <tr><td><img src="docs/colors/NEON_PINK.svg" alt=""></td>
      <td><code>NEON_PINK</code></td><td>255, 0, 168</td><td>#FF00A8</td></tr>
  <tr><td><img src="docs/colors/NEON_PURPLE.svg" alt=""></td>
      <td><code>NEON_PURPLE</code></td><td>161, 0, 255</td><td>#A100FF</td>
      </tr>
  <tr><td><img src="docs/colors/NEON_GREEN.svg" alt=""></td>
      <td><code>NEON_GREEN</code></td><td>57, 255, 20</td><td>#39FF14</td></tr>
  <tr><td><img src="docs/colors/NEON_ORANGE.svg" alt=""></td>
      <td><code>NEON_ORANGE</code></td><td>255, 107, 0</td><td>#FF6B00</td>
      </tr>
  <tr><td><img src="docs/colors/ACID_YELLOW.svg" alt=""></td>
      <td><code>ACID_YELLOW</code></td><td>239, 255, 0</td><td>#EFFF00</td>
      </tr>
  <tr><td><img src="docs/colors/MATRIX_GREEN.svg" alt=""></td>
      <td><code>MATRIX_GREEN</code></td><td>0, 255, 65</td><td>#00FF41</td>
      </tr>
  <tr><td><img src="docs/colors/ELECTRIC_ORANGE.svg" alt=""></td>
      <td><code>ELECTRIC_ORANGE</code></td><td>255, 85, 0</td><td>#FF5500</td>
      </tr>
  <tr><td><img src="docs/colors/PLASMA_PURPLE.svg" alt=""></td>
      <td><code>PLASMA_PURPLE</code></td><td>190, 75, 255</td><td>#BE4BFF</td>
      </tr>
  <tr><td><img src="docs/colors/LASER_RED.svg" alt=""></td>
      <td><code>LASER_RED</code></td><td>255, 35, 65</td><td>#FF2341</td></tr>
  <tr><td><img src="docs/colors/HOLOGRAM_CYAN.svg" alt=""></td>
      <td><code>HOLOGRAM_CYAN</code></td><td>0, 255, 200</td><td>#00FFC8</td>
      </tr>
  <tr><td><img src="docs/colors/NEON_WHITE.svg" alt=""></td>
      <td><code>NEON_WHITE</code></td><td>235, 250, 255</td><td>#EBFAFF</td>
      </tr>
  <tr><td rowspan="7">Dark tones</td>
      <td><img src="docs/colors/OBSIDIAN.svg" alt=""></td>
      <td><code>OBSIDIAN</code></td><td>5, 5, 16</td><td>#050510</td></tr>
  <tr><td><img src="docs/colors/GT_DARK.svg" alt=""></td>
      <td><code>GT_DARK</code></td><td>18, 27, 23</td><td>#121B17</td></tr>
  <tr><td><img src="docs/colors/DEEP_PURPLE.svg" alt=""></td>
      <td><code>DEEP_PURPLE</code></td><td>22, 0, 43</td><td>#16002B</td></tr>
  <tr><td><img src="docs/colors/DARK_UMBER.svg" alt=""></td>
      <td><code>DARK_UMBER</code></td><td>26, 15, 10</td><td>#1A0F0A</td></tr>
  <tr><td><img src="docs/colors/DEEP_SEA.svg" alt=""></td>
      <td><code>DEEP_SEA</code></td><td>0, 38, 56</td><td>#002638</td></tr>
  <tr><td><img src="docs/colors/DEEP_JADE.svg" alt=""></td>
      <td><code>DEEP_JADE</code></td><td>4, 30, 24</td><td>#041E18</td></tr>
  <tr><td><img src="docs/colors/MAROON.svg" alt=""></td>
      <td><code>MAROON</code></td><td>90, 25, 25</td><td>#5A1919</td></tr>
  <tr><td rowspan="6">Warm and earth tones</td>
      <td><img src="docs/colors/SANDSTONE.svg" alt=""></td>
      <td><code>SANDSTONE</code></td><td>210, 170, 115</td><td>#D2AA73</td>
      </tr>
  <tr><td><img src="docs/colors/ORICHALCUM.svg" alt=""></td>
      <td><code>ORICHALCUM</code></td><td>232, 152, 60</td><td>#E8983C</td>
      </tr>
  <tr><td><img src="docs/colors/GILT.svg" alt=""></td>
      <td><code>GILT</code></td><td>203, 164, 68</td><td>#CBA444</td></tr>
  <tr><td><img src="docs/colors/RUST.svg" alt=""></td>
      <td><code>RUST</code></td><td>158, 55, 32</td><td>#9E3720</td></tr>
  <tr><td><img src="docs/colors/IVORY.svg" alt=""></td>
      <td><code>IVORY</code></td><td>255, 248, 225</td><td>#FFF8E1</td></tr>
  <tr><td><img src="docs/colors/LEMON.svg" alt=""></td>
      <td><code>LEMON</code></td><td>255, 228, 120</td><td>#FFE478</td></tr>
</table>

> **Note.** On GitHub and in the preview of VS Code the samples are small
> images (`docs/colors/NAME.svg`, one for each colour). In the terminal the
> colour is painted as the background of a space, exactly as the application
> does when it draws the maze.

<a id="themes"></a>

#### Themes

The menu chooses one of these themes (item "Maze Theme"). They use only the
colours above; the theme *Custom* uses the six colours of the configuration
file, here those of `config.txt`.

<table>
  <tr><th>Theme</th><th>Background</th><th>Walls</th><th>42 pattern</th>
      <th>Path</th><th>Entry</th><th>Exit</th></tr>
  <tr><td>Galaxy</td>
      <td><img src="docs/colors/OBSIDIAN.svg" alt=""><br><code>OBSIDIAN</code></td>
      <td><img src="docs/colors/ELECTRIC_BLUE.svg" alt=""><br><code>ELECTRIC_BLUE</code></td>
      <td><img src="docs/colors/ICE_BLUE.svg" alt=""><br><code>ICE_BLUE</code></td>
      <td><img src="docs/colors/NEON_WHITE.svg" alt=""><br><code>NEON_WHITE</code></td>
      <td><img src="docs/colors/NEON_GREEN.svg" alt=""><br><code>NEON_GREEN</code></td>
      <td><img src="docs/colors/NEON_PINK.svg" alt=""><br><code>NEON_PINK</code></td>
      </tr>
  <tr><td>Cyberpunk</td>
      <td><img src="docs/colors/DEEP_PURPLE.svg" alt=""><br><code>DEEP_PURPLE</code></td>
      <td><img src="docs/colors/NEON_PURPLE.svg" alt=""><br><code>NEON_PURPLE</code></td>
      <td><img src="docs/colors/NEON_PINK.svg" alt=""><br><code>NEON_PINK</code></td>
      <td><img src="docs/colors/ELECTRIC_CYAN.svg" alt=""><br><code>ELECTRIC_CYAN</code></td>
      <td><img src="docs/colors/NEON_GREEN.svg" alt=""><br><code>NEON_GREEN</code></td>
      <td><img src="docs/colors/ACID_YELLOW.svg" alt=""><br><code>ACID_YELLOW</code></td>
      </tr>
  <tr><td>Ariadne</td>
      <td><img src="docs/colors/DARK_UMBER.svg" alt=""><br><code>DARK_UMBER</code></td>
      <td><img src="docs/colors/SANDSTONE.svg" alt=""><br><code>SANDSTONE</code></td>
      <td><img src="docs/colors/IVORY.svg" alt=""><br><code>IVORY</code></td>
      <td><img src="docs/colors/LASER_RED.svg" alt=""><br><code>LASER_RED</code></td>
      <td><img src="docs/colors/DARK_SLATE.svg" alt=""><br><code>DARK_SLATE</code></td>
      <td><img src="docs/colors/GOLD.svg" alt=""><br><code>GOLD</code></td>
      </tr>
  <tr><td>Nova</td>
      <td><img src="docs/colors/OBSIDIAN.svg" alt=""><br><code>OBSIDIAN</code></td>
      <td><img src="docs/colors/IVORY.svg" alt=""><br><code>IVORY</code></td>
      <td><img src="docs/colors/LEMON.svg" alt=""><br><code>LEMON</code></td>
      <td><img src="docs/colors/SKY_BLUE.svg" alt=""><br><code>SKY_BLUE</code></td>
      <td><img src="docs/colors/LASER_RED.svg" alt=""><br><code>LASER_RED</code></td>
      <td><img src="docs/colors/CORAL.svg" alt=""><br><code>CORAL</code></td>
      </tr>
  <tr><td>Giverny</td>
      <td><img src="docs/colors/DEEP_JADE.svg" alt=""><br><code>DEEP_JADE</code></td>
      <td><img src="docs/colors/EMERALD.svg" alt=""><br><code>EMERALD</code></td>
      <td><img src="docs/colors/IVORY.svg" alt=""><br><code>IVORY</code></td>
      <td><img src="docs/colors/GOLD.svg" alt=""><br><code>GOLD</code></td>
      <td><img src="docs/colors/SKY_BLUE.svg" alt=""><br><code>SKY_BLUE</code></td>
      <td><img src="docs/colors/PLASMA_PURPLE.svg" alt=""><br><code>PLASMA_PURPLE</code></td>
      </tr>
  <tr><td>Atlantis</td>
      <td><img src="docs/colors/DEEP_SEA.svg" alt=""><br><code>DEEP_SEA</code></td>
      <td><img src="docs/colors/TEAL.svg" alt=""><br><code>TEAL</code></td>
      <td><img src="docs/colors/ORICHALCUM.svg" alt=""><br><code>ORICHALCUM</code></td>
      <td><img src="docs/colors/HOLOGRAM_CYAN.svg" alt=""><br><code>HOLOGRAM_CYAN</code></td>
      <td><img src="docs/colors/IVORY.svg" alt=""><br><code>IVORY</code></td>
      <td><img src="docs/colors/CORAL.svg" alt=""><br><code>CORAL</code></td>
      </tr>
  <tr><td>Neurodiktyon</td>
      <td><img src="docs/colors/OBSIDIAN.svg" alt=""><br><code>OBSIDIAN</code></td>
      <td><img src="docs/colors/MATRIX_GREEN.svg" alt=""><br><code>MATRIX_GREEN</code></td>
      <td><img src="docs/colors/ELECTRIC_CYAN.svg" alt=""><br><code>ELECTRIC_CYAN</code></td>
      <td><img src="docs/colors/WHITE.svg" alt=""><br><code>WHITE</code></td>
      <td><img src="docs/colors/GOLD.svg" alt=""><br><code>GOLD</code></td>
      <td><img src="docs/colors/NEON_ORANGE.svg" alt=""><br><code>NEON_ORANGE</code></td>
      </tr>
  <tr><td>Custom (<code>config.txt</code>)</td>
      <td><img src="docs/colors/GT_DARK.svg" alt=""><br><code>GT_DARK</code></td>
      <td><img src="docs/colors/GT_GREEN.svg" alt=""><br><code>GT_GREEN</code></td>
      <td><img src="docs/colors/IVORY.svg" alt=""><br><code>IVORY</code></td>
      <td><img src="docs/colors/GT_LIME.svg" alt=""><br><code>GT_LIME</code></td>
      <td><img src="docs/colors/GOLD.svg" alt=""><br><code>GOLD</code></td>
      <td><img src="docs/colors/CORAL.svg" alt=""><br><code>CORAL</code></td>
      </tr>
</table>

## Using the application

The application opens an interactive, responsive menu in the terminal, which
can be used with the mouse (by clicking) or with the keyboard. The three
buttons start the actions and the drop-down lists below them are the
settings; they keep their values from one action to the next. The menu adapts
to the size of the terminal: if the terminal is too small in width or in
height, scroll bars appear.

![Menu of the application](docs/menu.png)

*The menu of the application: the three actions, the eight settings and the
area of the messages.*

<table>
  <tr><th>Button</th><th>Key</th><th>What it does</th></tr>
  <tr><td>Generate Maze</td><td><code>g</code></td>
      <td>Generates a new maze with the chosen algorithms and displays it, with
          its shortest path if "Show Shortest Path" is <em>Yes</em>.</td></tr>
  <tr><td>Run Animation</td><td><code>a</code></td>
      <td>Generates a new maze and displays it as an animation, as set by
          "Animation Mode in 'Run Animation'".</td></tr>
  <tr><td>Quit</td><td><code>q</code></td>
      <td>Ends the application.</td></tr>
</table>

After each action the maze is written to the output file, and the menu
comes back with a message at the bottom: in green if the file has been
written, in red if there has been an error (of the drawing or of the
writing; the two are independent).

With the keyboard, `Tab` moves the focus between the buttons, the settings and
the text area of the messages; `Enter` presses the button in focus or opens
the options of the setting in focus; the arrow keys move through the options,
`Enter` chooses one and `Esc` closes the list without choosing.

### Settings of the menu

<table>
  <tr><th>Setting</th><th>Values</th></tr>
  <tr><td>Algorithm for the Maze</td>
      <td>Algebraic Traversal (default), Wilson.</td></tr>
  <tr><td>Algorithm for the Solver</td>
      <td>A* (default), BFS.</td></tr>
  <tr><td>Show Shortest Path in 'Generate Maze'</td>
      <td>Yes (default), No.</td></tr>
  <tr><td>Maze Theme</td>
      <td>Galaxy (default), Cyberpunk, Ariadne, Nova, Giverny, Atlantis,
          Neurodiktyon, Custom. The colours are in
          <a href="#themes">Themes</a>.</td></tr>
  <tr><td>Wall Width</td>
      <td>1:1, 1:3, 1:5 (default), 1:7, 1:9. The thickness of the walls with
          respect to the cells; the entry, the exit, the pattern and the path
          follow it.</td></tr>
  <tr><td>42 Pattern Texture</td>
      <td>Vintage (default), Futuristic.</td></tr>
  <tr><td>Animation Mode in 'Run Animation'</td>
      <td>Process rendered as an animation. 1: the generation of the maze.
          2: the search of the shortest path from the entry to the exit of
          the maze, in a maze generated beforehand without animation.
          3 (default): the generation of the maze followed by the search of
          the shortest path from the entry to the exit, in a single
          animation.</td></tr>
  <tr><td>Animation Speed</td>
      <td>1 to 5 (default 2). The animation displays up to <code>speed *
          FPS</code> steps per second.</td></tr>
</table>

The path is shown or hidden by the setting "Show Shortest Path", and each
"Generate Maze" makes a new maze.

If `PERFECT=False`, in modes 1 and 3 the animation of the generation
consists of two sequences in cascade: the generation of a perfect
maze, followed by that of the imperfect one built from it (see
[Perfect and imperfect mazes](#perfect-and-imperfect-mazes)).

![Animation of the generation of a maze](docs/animation.gif)

*Animation in mode 3, with the algorithm Wilson, speed 5, the theme Custom (see
[Themes](#themes)) and `PERFECT=False`: the generation of the perfect maze,
then of the imperfect one built from it, and finally the shortest path.*

### Keyboard commands while a maze is displayed

<table>
  <tr><th>Key</th><th>Maze alone or with its path</th><th>Animation</th></tr>
  <tr><td>Left arrow</td><td>Closes the drawing and goes back to the menu.</td>
      <td>Closes the drawing, running or paused.</td></tr>
  <tr><td>Space bar</td><td>-</td><td>Pauses and resumes.</td></tr>
  <tr><td>Right arrow</td><td>-</td>
      <td>Displays the last frame of the animation.</td></tr>
</table>

After the last frame of an animation the maze stays on the screen until the
left arrow is pressed.

### Terminal size

Each pixel of the drawing is printed as two to five spaces, with a coloured
background. The number is chosen by an automatic internal utility of
`graphics`, which optimizes it for the font in use: on POSIX systems (macOS and
Linux) it is derived from the ratio between the height and the width of a
character cell of the terminal, so that a pixel looks square; in the other
cases it is two spaces. The terminal must therefore be large enough for the
whole figure; if it is not, the menu shows an error with the size that is
available and the minimum size that is required (for example
`Terminal too small: available 120x40, required min 566x181`). The required
size grows with the size of the maze and with the "Wall Width", while
`FIGURE_SIZE` gives the format of the figure (the portrait ones need more
lines). With the default `config.txt` (45 x 25 cells, `LARGE`) and the default
wall width 1:5 it is about 566 columns by 181 lines; a smaller wall width, a
smaller maze, or a smaller font or a larger window of the terminal solve the
problem.

### Without a terminal

If the standard input or the standard output is not a terminal (for example
in a script or in a pipe), the application does not open the menu: it writes
a warning, generates one maze with the default algorithms of the menu,
writes the output file and ends.

```sh
python a_maze_ing.py config.txt < /dev/null
```

### Exit status

<table>
  <tr><th>Status</th><th>Meaning</th></tr>
  <tr><td><code>0</code></td><td>Normal end.</td></tr>
  <tr><td><code>1</code></td>
      <td>Wrong command line, invalid configuration file, error of the maze
          generator, or lack of memory; the message is written on the
          standard error stream. Without a terminal, also an output file
          that could not be written.</td></tr>
  <tr><td><code>130</code></td>
      <td>Interrupted by the user (<code>Ctrl+C</code>).</td></tr>
</table>

> **Note.** The interruption by the user is not an error: the application
> writes "Interrupted by user", in blue, on the standard output.

## Error handling

Each package reports the errors of its own area with its own exception classes,
and the application decides what to do with each kind (see
[Behaviour of the application](#behaviour-of-the-application)). The classes of
a package derive from a common base class, so that a single `except` on it
catches all the errors that the package reports explicitly.

### Exception classes

<table>
  <tr><th>Package</th><th>Base class</th><th>Derived classes</th></tr>
  <tr><td><code>mazegen</code></td><td><code>MazeError</code></td>
      <td><code>MazeTypeError</code> and <code>MazeValueError</code>; for the
          pattern, <code>MazePatternTypeError</code> and
          <code>MazePatternValueError</code>, grouped by
          <code>MazePatternError</code>.</td></tr>
  <tr><td><code>nio</code></td><td><code>ConfigFormatError</code></td>
      <td><code>ConfigKeyError</code> (unknown or missing key) and
          <code>ConfigValueError</code> (invalid value).</td></tr>
  <tr><td><code>graphics</code></td><td><code>GraphicsError</code></td>
      <td><code>GraphicsTypeError</code>, <code>GraphicsValueError</code>,
          <code>GraphicsRestrictValueError</code> (restrict mode),
          <code>TerminalError</code> and <code>TerminalSizeError</code>
          (terminal too small).</td></tr>
  <tr><td><code>graphics_utils</code></td><td><code>KeyboardError</code></td>
      <td><code>KeyboardTypeError</code> and
          <code>KeyboardValueError</code>.</td></tr>
</table>

The classes about types and values of `mazegen`, `graphics` and
`graphics_utils` are also the built-in `TypeError` and `ValueError`, so that a
caller unaware of the package can still handle them with the built-in classes.
The hierarchy of each package is described in the docstring of its module of
exceptions: `mazegen/maze_exceptions.py`, `nio/config_exceptions.py`,
`graphics/graphics_exceptions.py` and
`graphics_utils/keyboard_utils/keyboard_exceptions.py`. The errors of
`mazegen` are also shown in [Errors](#errors).

### Behaviour of the application

The message of every error is written in red, and that of every warning in
yellow. The rendering of the maze and the writing of the output file are
independent of each other: an error of one does not prevent the other.

![Menu with an error of the rendering](docs/menu_error.png)

*The menu after an error of the rendering, here a terminal that is too small:
the message in red is followed by the one in green, because the writing of the
output file has no errors. The button "Generate Maze" has the focus, set with
the mouse, and the drop-down list "Algorithm for the Solver" is open.*

<table>
  <tr><th>Condition</th><th>Behaviour</th></tr>
  <tr><th colspan="2">Errors</th></tr>
  <tr><td>Wrong command line, or invalid configuration file (file not found,
          no permission, <code>ConfigFormatError</code> and its derived
          classes). See <a href="#configuration-file">Configuration
          file</a>.</td>
      <td>It writes the message on the standard error stream, followed by
          "Data not loaded", and ends with exit status
          <code>1</code>.</td></tr>
  <tr><td>Error of the maze generator (<code>MazeError</code>), for example
          if it cannot be initialised with the values of the file.</td>
      <td>It writes the message on the standard error stream and ends with
          exit status <code>1</code>.</td></tr>
  <tr><td>Lack of memory (<code>MemoryError</code>).</td>
      <td>It writes a message that suggests smaller dimensions on the
          standard error stream, and ends with exit status
          <code>1</code>.</td></tr>
  <tr><td>The 42 pattern does not fit in the maze
          (<code>MazePatternValueError</code>). See
          <a href="#the-42-pattern">The 42 pattern</a>.</td>
      <td>It does not halt: it writes the message on the standard error
          stream, waits three seconds and goes on without the
          pattern.</td></tr>
  <tr><td>Error of the rendering (<code>GraphicsError</code>,
          <code>KeyboardError</code> or <code>ConfigValueError</code>), for
          example a terminal that is too small. See
          <a href="#terminal-size">Terminal size</a>.</td>
      <td>It does not halt: the menu shows the message when it opens again.
          The output file is written anyway.</td></tr>
  <tr><td>Output file that cannot be written (directory not found, no
          permission or invalid name).</td>
      <td>It does not halt: the menu shows the message, which ends with "Data
          not saved". Without a terminal, it writes the message on the
          standard error stream and ends with exit status
          <code>1</code>.</td></tr>
  <tr><td>Any other exception, which is not expected.</td>
      <td>As a safety net, it writes "Unexpected" followed by the name of the
          exception and its message on the standard error stream, and ends
          with exit status <code>1</code>.</td></tr>
  <tr><th colspan="2">Warnings</th></tr>
  <tr><td>Standard input or standard output that is not a terminal. See
          <a href="#without-a-terminal">Without a terminal</a>.</td>
      <td>It does not open the menu: it writes the message on the standard
          error stream and only writes the output file.</td></tr>
</table>

The exit statuses are also listed in [Exit status](#exit-status).

## Project structure

```
a_maze_ing.py          Entry point of the application.
config.txt             Default configuration file.
theme.py               The colour themes of the figure that contains the maze.
mazegen/               Reusable package: generation and solving of mazes.
graphics/              Reusable package for creating static, animated, and
                       interactive figures in the terminal.
graphics_utils/        Optional package of utilities for graphics: the presets
                       of the restrict mode and the keyboard input for
                       interacting with the figures.
nio/                   Input and output: configuration file, output file and
                       rendering of the maze (uses graphics and mazegen).
menu/                  Implementation of the menu (Textual).
docs/                  Images of this README: the screenshots of the menu and
                       of the mazes, an animation, and the samples of the
                       colours of the restrict mode, in docs/colors/.
Makefile               Rules to install, run, check and build.
pyproject.toml         Packaging of mazegen.
MANIFEST.in            Files of the source archive of mazegen.
requirements.txt       Libraries of the application, with fixed versions.
requirements-dev.txt   The same, plus the development tools.
README_MAZEGEN.md      Documentation of mazegen, shipped in its archive.
LICENSE.md             Text of the license.
.gitignore             Files that Git ignores: bytecode, caches of the tools,
                       virtual environments, files created by the build, the
                       output file, and files of the system and the editors.
.flake8                Configuration of flake8: it skips the virtual
                       environments and build/.
```

The restrict mode of `graphics` is described in
[Restrict mode: the accepted values](#restrict-mode).

`a_maze_ing.py` is the entry point of the application. It reads the
[configuration file](#configuration-file) with `nio`, creates the maze
generator, an instance of `MazeGenerator` of `mazegen`, with the values of
the file, adds the 42 pattern to it and opens the menu, whose implementation
is in `menu`. After "Generate Maze" or "Run Animation" it generates and solves
the maze with `mazegen`, draws it on the terminal with `nio`, also as an
animation, through `graphics` and `graphics_utils`, writes the
[output file](#output-file) with `nio` and opens the menu again; after
"Quit" it ends.

The docstrings of these modules describe them in detail: `help(a_maze_ing)`,
`help(nio)`, `help(menu)` and `help(theme)`, run from the root folder of the
project.

## Algorithms

### Generation

<table>
  <tr><th>Name in the menu</th><th>Description</th></tr>
  <tr><td>Algebraic Traversal</td>
      <td>A personal algorithm, the default one. Each cell keeps the
          directions still allowed and its rank in the order of discovery;
          when the exploration ahead is exhausted, the traversal goes back
          along that order, with no explicit stack. It produces long winding
          corridors. It is called algebraic because of the modelling of its
          states and operations (see
          <a href="#mathematical-model">Mathematical model</a>): for
          instance, the cell next to <code>z</code> in direction
          <code>d</code> is <code>z + i**d</code>.</td></tr>
  <tr><td>Wilson</td>
      <td>Wilson's algorithm (loop-erased random walks): it generates a
          perfect maze on the cells that can be visited as a sample of the
          uniform distribution, hence without bias: no feature of the maze,
          such as long corridors or dead ends, is favoured.</td></tr>
</table>

Both build a perfect maze, that is a tree that spans all the cells that
can be visited. If `PERFECT=False`, the perfect maze is then modified by a
post-processing pass that removes walls, so that it has no dead ends (except
those that the pattern makes unavoidable), no fully open 3 x 3 area, at least
two independent cycles, and the four corners and the centre open; the details
are in [Perfect and imperfect mazes](#perfect-and-imperfect-mazes).

The same seed and the same sequence of actions give the same sequence of
mazes: the application creates the generator once and reuses it.

#### Why these algorithms

**Algebraic Traversal.** The aim was to formulate the generation of a maze as a
mathematical problem and to solve it with an original algorithm. For this
purpose, a mathematical model was defined for the whole `mazegen` package (see
[Mathematical model](#mathematical-model)), and the algorithm is expressed in
it. Its implementation takes the algorithmic complexity into account, to
optimise performance: for example, the cells are accessed through dictionaries,
at a cost of O(1) on average. This algorithm is the second version of an
earlier personal project, published on GitHub, which used functional
programming: a few functions generated a single algorithm, devised only through
logical and mathematical reasoning, without knowing the algorithms used to
generate mazes. This project extends it. A second aim concerned the visual
result: a maze that is not easy to solve by eye, hence with few dead ends,
since these can help the human eye to find the shortest path from the entry to
the exit.

![Animation of the generation of a maze](docs/animation_2.gif)

*Animation in mode 1, with the algorithm Algebraic Traversal, speed 1, the
theme Galaxy (see [Themes](#themes)) and `PERFECT=True`: the generation of the
maze.*

**Wilson.** After studying in depth the characteristics of mazes, an existing
algorithm was chosen to stand beside the first one, so that it would favour
none of them. The first algorithm aims at a particular visual result; this one,
instead, generates a perfect maze as a sample of the uniform distribution,
hence with no privileged characteristic (see [Generation](#generation)).
Moreover, like the first, it is expressed in the mathematical model, and its
implementation too takes the algorithmic complexity into account, to optimise
performance: for example, the erasure of a loop from the random walk costs O(1)
per erased cell.

### Solving

<table>
  <tr><th>Name in the menu</th><th>Description</th></tr>
  <tr><td>BFS</td>
      <td>Breadth-first search, from the exit to the entry. It gives a
          shortest path.</td></tr>
  <tr><td>A*</td>
      <td>A* search, from the exit to the entry, with the Manhattan distance
          as heuristic. It also gives a shortest path.</td></tr>
</table>

Searching from the exit to the entry makes the path come out in the order
that the output file needs, from the entry to the exit.

## Output file

The maze is written to `OUTPUT_FILE` in the format of the subject: one
hexadecimal digit for each cell, row by row, then an empty line, and three
lines with the entry, the exit and a shortest path from the entry to the
exit, as letters `N`, `E`, `S`, `W`. Every line ends with `\n`.

Each digit has one bit for each wall of the cell, set to 1 if the wall is
closed:

<table>
  <tr><th>Bit</th><th>0 (least significant)</th><th>1</th><th>2</th>
      <th>3</th></tr>
  <tr><td>Wall</td><td>North</td><td>East</td><td>South</td>
      <td>West</td></tr>
</table>

For example, `9` (binary `1001`) is a cell closed to the north and to the
west, and open to the east and to the south. The coordinates are those of the
configuration file: `x` from the left and `y` from the top, both from 0. This
is the file of a perfect 6 x 4 maze, with the entry at `0,0` and the exit at
`5,3`:

```
9793bb
c16c2a
941782
c7c7ee

0,0
5,3
SEENESESES
```

The shared walls are coherent: the east wall of a cell is closed if and only
if the west wall of the cell on its right is closed. The files of the
application have been checked with `maze_analyzer.py`, the script provided
with the subject, which also determines whether the maze is perfect or a
usable board.

The file is written after each action of the menu: the maze is the one
generated with the algorithm set in "Algorithm for the Maze", and the path is
the one found with the algorithm set in "Algorithm for the Solver".

> **Note.** The output file is also written if the animation of the
> generation of the maze is closed before reaching the last frame. In that
> case the maze in the file is not the one that was being drawn: it is
> generated again from the beginning, with the same algorithm, so the file
> always contains a complete maze with its shortest path.

## Reusable code

* **`mazegen`** is a component meant to be reused. It is a standalone package
  with no dependencies: it only generates and solves mazes, and returns
  plain tuples and numbers, so any program can draw them. It is installed
  from the archive `mazegen-1.2.0.tar.gz`, built with `make build-package`
  (see [Instructions](#instructions)), with `pip install mazegen-1.2.0.tar.gz`.
  Its documentation is the next section, and the complete reference is in the
  docstrings (`help(mazegen.MazeGenerator)`).
* **`graphics`** is a second standalone package, with an API modelled on that
  of `matplotlib` (`pyplot.subplots`, `Axes`, collections of segments and of
  rectangles, `FuncAnimation`), for creating static, animated, and interactive
  figures in the terminal. It is not specific to mazes, and some of its
  features are not used in this project: for example, segments of any slope
  (the walls and the path of the maze are horizontal or vertical), the clipping
  of segments and rectangles to the drawing area (the maze lies entirely inside
  it) and the inversion of the axes. It is not an installable package: to reuse
  it, copy the folder. Its docstrings document it in detail
  (`help(graphics.Axes)`, for example), and the comments in the code show the
  mathematical proofs that support the implementation. The docstrings also
  contain examples that `pytest` runs as doctests, such as this one of `Axes`,
  with inverted axes and paddings:

  ```python
  >>> from graphics import Axes
  >>> ax = Axes()
  >>> ax.set_xlim(0, 10)
  >>> ax.set_ylim(10, 0)
  >>> ax.set_xlim_padding(1, 1)
  >>> ax.xlim
  (-1, 11)
  >>> ax.set_ylim_padding(0.5, 0.5)
  >>> ax.ylim
  (10.5, -0.5)

  ```
* **`graphics_utils`** is an optional package that adds functionality to
  `graphics`: the presets of the restrict mode (see
  [Restrict mode: the accepted values](#restrict-mode)) and the keyboard
  input for interacting with the figures. It is not installable either: to
  reuse it with `graphics`, copy its folder as well. Its docstrings document
  it (`help(graphics_utils)`, for example).

The components `nio`, `menu` and `theme` are specific to this application;
they are described in [Project structure](#project-structure).

## The mazegen package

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

### Installation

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

### Basic example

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

### Parameters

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

### Coordinates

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

### Mathematical model

The geometry and the algebra of the model are based on an affine space `E`
with group of translations a Euclidean vector space `V` of dimension 2: the
real vector space `C` of the complex numbers (equipped with the standard scalar
product, defined as the real part of the Hermitian product, which naturally
induces the norm `||v|| :=
sqrt(<v, v>) = sqrt(Re(v * conj(v))) = sqrt(Re(v)**2 + Im(v)**2) = |v|`, which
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

### Perfect and imperfect mazes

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

### Generation algorithms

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

### Solving algorithms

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

### Step-by-step generation and solving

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

### Accessing the structure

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

### Accessing a solution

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

### State of the instance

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

### Errors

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

### Quality checks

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

### References

#### Mathematics

* Kieran G. O'Grady, *Algebra Lineare e Geometria*, Sapienza Università di
  Roma.
* Edoardo Sernesi, *Geometria 1*, second revised and expanded edition,
  Bollati Boringhieri.

#### Algorithms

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

#### Python and tools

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

### Authors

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

### License

Copyright (C) 2026 Alessio Severi

`mazegen` is distributed under the GNU General Public License version 3
only (`GPL-3.0-only`). The full text of the license is in `LICENSE.md`.

## Quality checks of the project

The whole project, not only `mazegen`, is checked with these rules of the
Makefile, in the environment `.venv`:

<table>
  <tr><th>Rule</th><th>What it runs</th></tr>
  <tr><td><code>make lint</code></td>
      <td>flake8, then mypy with the options that the subject asks for
          (<code>--warn-return-any --warn-unused-ignores
          --ignore-missing-imports --disallow-untyped-defs
          --check-untyped-defs</code>).</td></tr>
  <tr><td><code>make lint-strict</code></td>
      <td>flake8, then <code>mypy --strict</code>.</td></tr>
  <tr><td><code>make check</code></td>
      <td><code>lint-strict</code>, then Ruff on the docstrings (NumPy
          convention, rules <code>D</code> and <code>DOC</code>) and pytest,
          which runs the examples in the docstrings (doctests).</td></tr>
</table>

The versions of the tools are fixed in `requirements-dev.txt`. The output
files have also been checked with `maze_analyzer.py` (see
[Output file](#output-file)).

## Team and project management

### Roles

**Alessio Severi** — software architecture and development.

* Software architecture and technical design, including the division into
  modules and packages, among them the standalone packages `mazegen`,
  `graphics` and `graphics_utils`.
* Implementation of all the Python source code, docstrings included.
* UI design, styling and visual themes.
* Integration of the modules and of the packages into the application.
* Debugging and validation at each level: the individual modules, the
  packages and the application as a whole.
* Build configuration and packaging of `mazegen`; Makefile and project
  tooling; verification of the build and of the installation.
* Documentation of the whole project.

**James Gonzales Oyolo** — project verification and testing.

* Verification of the installation and of the execution from a clean copy of
  the project, following the instructions of this README.
* Checks of the application: the menu, the algorithms, the themes and the
  animations, the keyboard commands, and the handling of invalid
  configuration files.
* Checks of the output files with `maze_analyzer.py`, the script provided with
  the subject.
* Execution of the quality checks (`make check`) and of the checks of the
  package (`make test-package`, `make run-with-package`).
* Verification of the requirements of the subject, the bonus ones included.

The authors planned together to add the theme Ariadne (see [Themes](#themes)),
inspired by the Greek labyrinth, in which the shortest path from the entry to
the exit recalls the thread of Ariadne.

### Planning and evolution of the project

The structure of the project was defined at the beginning, before writing any
line of code. The plan was to implement each component in a modular way, with
precise and distinct tasks, and to integrate all of them perfectly. It combined
an overall view of the project with a view of each component in broad outline:
the work was not yet planned in detail for each single module, but for the
packages and for the entry module. A deadline was established for each
component of the design.

The first package developed was `graphics`, for the visual display, standalone
and without dependencies, so that it can be reused in future projects. It was
started first because, without it, no data could be displayed, even once
generated. It was a long development, with many tests and many improvements
along the way, above all because of the need to manage the propagation of the
errors due to the representation of floats and to the rounding in the
calculations: as they propagate, they could change the pixels to set. Several
strategies were therefore adopted, such as steps in the code that reduce the
propagation of the errors, and considerations on the ulp (unit in the last
place). The modules of the package cooperate, each with a single and
well-defined responsibility, so the package required a careful design and a
clear view of how the whole worked, while remaining easy to use: many
mechanisms need not be known by the user, although they are documented.

`graphics_utils` was then created next to `graphics`, to make it easier to use.
Many of its features were also useful for this project, which aimed at
validating every value at runtime, with targeted error messages that make an
invalid value easy to identify, and at using the keyboard for the rendering in
an easy and intuitive way, without showing the internal mechanisms.

`mazegen` was implemented next, with attention not only to the requests of the
project but also as a creative project, with additional features that are
useful for reusing the package.

Each package was tested and debugged on its own, with a `main.py` written for
the purpose. The three packages, `graphics`, `graphics_utils` and `mazegen`,
were then tested integrated together, with a further test program: a large part
of `rendering.py` derives from it, and it was restructured and implemented for
the application only at the end.

Subsequently, the project was completed with the other components and the entry
point, which were developed and integrated.

Finally, the management of the project was developed. For the reusable package
`mazegen`: the configuration of its packaging, the choice of the tools, and the
building and the installation of the package. For the whole project: the
configuration of the tools, the management and the installation of the
environment, and the management of the dependencies. The installation and the
execution were tested on macOS and Linux.

### What worked well and what could be improved

The modular approach worked well: for example, adding a generation algorithm
remains simple, because of the modular design of the class of the `mazegen`
package. The writing of the docstrings, and the choice of the NumPy convention,
which suits a project with a scientific basis, were also satisfactory.

With more time, two things could be improved:

* the size of the pixel is chosen from the aspect ratio of a character cell
  only on POSIX systems; the same behaviour could be extended to Windows (see
  [Terminal size](#terminal-size));
* the size of the maze is bounded by a fixed upper limit (500 columns and
  500 rows); a module or a package that manages the memory could be added,
  with a limit customized to the machine where the application runs, which
  would make more robust and customizable what is now handled by that fixed
  limit and, as a last resort, as a `MemoryError` (see
  [Behaviour of the application](#behaviour-of-the-application)).

For the rest, the choices made are confirmed.

### Tools used

The following tools were used in the development:

* Python 3.10 or later, with `venv` and `pip` for the virtual environments and
  the dependencies;
* `make`, for the rules of the Makefile (see [Instructions](#instructions));
* Visual Studio Code, as the editor;
* flake8 and mypy, for the style and the types (`make lint` and
  `make lint-strict`);
* Ruff, for the docstrings, in the NumPy convention (see
  [Quality checks of the project](#quality-checks-of-the-project));
* pytest, for the examples of the docstrings and the tests;
* `build`, for building the archive of `mazegen`.

## Resources

### Classic references

* Subject of the project, *A-Maze-ing*, 42.
* The references of `mazegen` (mathematics, algorithms, Python and tools) are
  in its section [References](#references).
* Textual, documentation: <https://textual.textualize.io/>
* Rich, documentation: <https://rich.readthedocs.io/>
* Python documentation: <https://docs.python.org/3/>
* Python documentation, "Floating-Point Arithmetic: Issues and Limitations":
  <https://docs.python.org/3/tutorial/floatingpoint.html>
* Python documentation, `math.ulp`:
  <https://docs.python.org/3/library/math.html#math.ulp>
* ANSI escape code, for the colours of the terminal:
  <https://en.wikipedia.org/wiki/ANSI_escape_code>

### Use of AI

Artificial intelligence (an AI assistant) was used for the following tasks:

* check for typos in the docstrings and in the README files
  (whose contents were entirely written by the author);
* checks of the project each time it is modified: searches in the files of
  the project, to verify that the other files do not still follow the previous
  version, for example that the names of the methods are up to date;
* generation of the SVG images of the [colour table](#colors)
  (`docs/colors/`).

## Project license

Copyright (C) 2026 Alessio Severi

The project is distributed under the GNU General Public License version 3
only (`GPL-3.0-only`). The full text of the license is in `LICENSE.md`.
