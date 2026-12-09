# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Application that generates mazes, renders them and saves them to a file.

Usage: ``python3 a_maze_ing.py config.txt``, where ``config.txt`` is the
configuration file. A relative path is resolved from the root directory of the
project.

The application reads the configuration file, creates the maze generator with
its values, adds the 42 pattern to it and opens the menu, where the user
chooses the settings and one of the actions "Generate Maze", "Run Animation"
and "Quit". After "Generate Maze" or "Run Animation" the application generates
a maze with the algorithms chosen in the menu, renders it on the terminal,
writes the output file and opens the menu again; after "Quit" the application
ends. If standard input or standard output is not a terminal, the application
only writes the output file, with the default algorithms of the menu.

The values come from two sources:

* the configuration file defines the initialization of the maze generator
  (size, entry, exit, seed and whether the mazes are perfect), the name of the
  output file and part of the drawing;
* the settings of the menu define the algorithms of the generation and of the
  solving, which are also used to write the output file, and the rest of the
  drawing.

The maze generator is created only once: every generation is made on the same
instance, which reinitializes its state and keeps the values it was created
with. Hence the same seed and the same actions give the same sequence of mazes
(see *Reproducibility* in the Notes of ``MazeGenerator``).

Each package reports the errors of its own area, either with its own exception
classes or with a message, and the application decides what to do with each
kind. If the configuration file is not valid, or the maze generator cannot be
initialized with its values, the application ends with an error message. The
other errors do not stop it: the rendering and the writing of the output file
are independent of each other, and the menu reports the errors of the rendering
and the outcome of the writing.

The application uses these modules and packages of the project:

* ``mazegen``: the generation and the solving of the maze;
* ``nio``: the configuration file, the output file and the rendering of the
  maze on the terminal;
* ``graphics``: the drawing of figures on the terminal, which ``nio`` uses to
  render the maze;
* ``graphics_utils``: the presets of the drawing, and the keyboard input that
  controls the rendering;
* ``menu``: the menu;
* ``theme``: the colour themes.
"""

from graphics_utils import (StrokeWidth, Size, AnimationSpeed)
from mazegen import MazeGenerator, MazeError, MazePatternValueError
from nio import (manage_rendering, DisplaySettings, create_output_txt,
                 load_config, config_txt)
from theme import Theme, THEMES
from menu import MazeMenu, settings, Message
import sys
import time


def init() -> DisplaySettings:
    """Load the configuration file passed on the command line.

    The values of the file are stored in ``config_txt``.

    Returns
    -------
    DisplaySettings
        The settings of the drawing that the file defines: ``FIGURE_SIZE``,
        ``PADDING_TOP``, ``PADDING_BOTTOM``, ``PADDING_RIGHT``,
        ``PADDING_LEFT`` and ``FPS``.

    Raises
    ------
    SystemExit
        If the command line does not have exactly one argument, or if the
        file cannot be loaded. The exit status is ``1``, and the message of
        the error, coloured with ANSI escape sequences, is written to the
        standard error stream.
    """

    file_name = sys.argv[1:]
    if len(file_name) != 1:
        print("\033[91mUsage: python3 a_maze_ing.py config.txt\033[0m",
              file=sys.stderr)
        raise SystemExit(1)

    if load_config(file_name[0]) == 1:
        raise SystemExit(1)

    return DisplaySettings(
        FIGURE_SIZE=config_txt["FIGURE_SIZE"],
        PADDING_TOP=config_txt["PADDING_TOP"],
        PADDING_BOTTOM=config_txt["PADDING_BOTTOM"],
        PADDING_RIGHT=config_txt["PADDING_RIGHT"],
        PADDING_LEFT=config_txt["PADDING_LEFT"],
        FPS=config_txt["FPS"],
    )


def main(display_settings: DisplaySettings) -> int:
    """Run the program with the settings of the configuration file.

    The function creates the maze generator once, with the values of the
    configuration file, stored in ``config_txt``, adds the 42 pattern to it and
    opens the menu. After "Generate Maze" and "Run Animation" it generates,
    renders and saves a maze with the algorithms and the settings of the menu,
    stored in ``settings``, and opens the menu again; each generation is made
    on the same maze generator, which reinitializes its state and keeps the
    values it was created with. After "Quit" it returns. If standard input or
    standard output is not a terminal, it only writes the output file, with the
    algorithms of ``settings``.

    Parameters
    ----------
    display_settings : DisplaySettings
        The settings of the drawing that the configuration file defines, as
        returned by ``init``. The function completes them with the settings
        of the menu before each rendering.

    Returns
    -------
    int
        The exit status of the program: ``0`` if the program ends normally,
        ``1`` if an error stops it and ``130`` if the user interrupts it
        (``KeyboardInterrupt``).

    Notes
    -----
    If the user chooses "Quit" before any other action, no maze is rendered and
    no output file is written.

    The message of an error that stops the program (``MazeError`` or
    ``MemoryError``) is written to the standard error stream, coloured with
    ANSI escape sequences. The message of the interruption by the user is
    written to the standard output.

    Any other exception is not expected: as a safety net, it is reported on the
    standard error stream as an unexpected error and stops the program in the
    same way.

    If the pattern does not fit in the maze (``MazePatternValueError``), the
    program is not stopped: the message of the error is written to the standard
    error stream, coloured with ANSI escape sequences, and after a pause of
    three seconds the program goes on without the pattern.
    """

    def save_output_txt() -> tuple[str, bool]:
        """Write the maze of ``gen`` to the output file.

        The file also contains a shortest path from the entry to the exit.

        Returns
        -------
        tuple[str, bool]
            A message for the user, coloured with ANSI escape sequences, and
            ``True`` if the file has been written, ``False`` otherwise.
        """

        return create_output_txt(config_txt["OUTPUT_FILE"], gen,
                                 settings["algorithm"],
                                 settings["algorithm_path"])

    def set_display() -> None:
        """Complete ``display_settings`` with the settings of the menu.

        It sets the colours of the theme, the width of the walls, the texture
        of the pattern and the speed of the animation as in ``settings``. The
        sizes of the pattern, of the entry and of the exit, and the width of
        the path, have the same value as the width of the walls.
        """

        display_settings["colors"] = THEMES[Theme(settings["theme"])]
        display_settings["walls_width"] = StrokeWidth(settings["walls_width"])
        display_settings["pattern_texture"] = settings["pattern_texture"]

        display_settings["animation_speed"] = (
            AnimationSpeed(settings["animation_speed"]))

        display_settings["pattern_sizes"] = (
            Size(display_settings["walls_width"]))
        display_settings["entry_sizes"] = (
            Size(display_settings["walls_width"]))
        display_settings["exit_sizes"] = (
            Size(display_settings["walls_width"]))
        display_settings["path_width"] = (
            StrokeWidth(display_settings["walls_width"]))

    try:
        gen = MazeGenerator(
                config_txt["WIDTH"],
                config_txt["HEIGHT"],
                config_txt["ENTRY"],
                config_txt["EXIT"],
                config_txt["SEED"],
                perfect=config_txt["PERFECT"]
            )

        try:
            gen.add_pattern()

        except MazePatternValueError as error:
            print(f"\033[91m{error.__class__.__name__}: {error}\033[0m",
                  file=sys.stderr, flush=True)
            print("\033[38;2;0;120;255m\nLoading...\033[0m")
            time.sleep(3)

        if not all(s and s.isatty() for s in (sys.stdin, sys.stdout)):
            print("\033[93mWarning: no terminal detected. "
                  "Generating the output file only.\033[0m", file=sys.stderr)

            message, saved = save_output_txt()
            print(message, end="", file=sys.stdout if saved else sys.stderr)
            return 0 if saved else 1

        messages: list[Message] = [("Welcome to A-MAZE-ING Project\n", True),
                                   ()]

        while True:

            action = MazeMenu(messages).run()
            if action is None or action == "quit":
                break

            set_display()

            messages[0] = manage_rendering(
                gen, settings["algorithm"],
                settings["algorithm_path"],
                display_settings, action=action,
                animation=settings["animation"]
            ), False

            messages[1] = save_output_txt()

    except MazeError as error:
        print(f"\033[91m{error.__class__.__name__}: {error}\033[0m",
              file=sys.stderr)
        return 1
    except MemoryError:
        print("\033[91mMemoryError: Not enough memory for a maze of "
              "this size. Try smaller dimensions.\033[0m", file=sys.stderr)
        return 1
    except Exception as error:
        print(f"\033[91mUnexpected {error.__class__.__name__}: {error}"
              "\033[0m", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\033[38;2;0;120;255mInterrupted by user.\033[0m")
        # 130 è il codice convenzionale per un processo interrotto
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main(init()))
