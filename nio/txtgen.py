# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Writing of the output file.

This module provides ``create_output_txt``, which saves the serialization
of a maze, as produced by ``MazeGenerator.serialize``, to a text file.
"""

from pathlib import Path
from .config_exceptions import ConfigValueError
from mazegen import MazeGenerator, MazeError


def check_name(name: str) -> None:
    """Check that the name of the output file ends with ``.txt``.

    Parameters
    ----------
    name : str
        Path of the output file.

    Raises
    ------
    ConfigValueError
        If ``name`` does not end with ``.txt``.
    """

    if not name.endswith(".txt"):
        raise ConfigValueError(f"OUTPUT_FILE '{name}' must be a valid "
                               "file path with a '.txt' extension.")


# Command to remove write permission for the file owner:
# chmod u-w file_name
def create_output_txt(name: str, gen: MazeGenerator,
                      algorithm: str, algorithm_path: str) -> tuple[str, bool]:
    """Write the maze and a shortest entry-to-exit path to a text file.

    Parameters
    ----------
    name : str
        Path of the output file, with the ``.txt`` extension. A relative
        path is resolved from the root directory of the project; an
        absolute path is used unchanged. The parent directories must
        already exist. An existing file is overwritten.
    gen : MazeGenerator
        The ``MazeGenerator`` instance that generates the maze to write.
    algorithm : str
        Generation algorithm, used only if the maze has not been generated
        yet (see ``MazeGenerator.serialize``).
    algorithm_path : str
        Search algorithm of the shortest path, as in
        ``MazeGenerator.solve``.

    Returns
    -------
    tuple[str, bool]
        A message for the user, coloured with ANSI escape sequences, and
        ``True`` if the file has been written, ``False`` otherwise.

    Notes
    -----
    No ``Exception`` is propagated: every error is reported through the
    returned message. The file is opened only once the text has been
    produced, so an existing file is left unchanged when the maze cannot
    be serialized.
    """

    try:
        check_name(name)

        # Relative paths are resolved from the project root directory.
        # Absolute paths are used directly, ignoring the project root.
        #
        # Examples:
        #   "maze.txt"         -> <project_root>/maze.txt
        #   "results/maze.txt" -> <project_root>/results/maze.txt
        #   "../maze.txt"      -> <project_root>/../maze.txt
        #   "/tmp/maze.txt"    -> /tmp/maze.txt
        file_path = (Path(__file__).resolve(strict=True).parent.parent / name
                     ).resolve()

        # Il file viene aperto in modalità scrittura solo se i dati
        # sono stati generati.
        data = gen.serialize(algorithm_path, algorithm)

        # Parent directories must already exist; they are not created.
        with open(file=file_path, mode='w', encoding='utf-8',
                  newline=None) as handle_file:

            handle_file.write(data)

        return f"\033[32m[OK] Results saved in '{file_path}'.\n\033[0m", True

    except (FileNotFoundError, PermissionError,
            ConfigValueError, MazeError) as error:
        return (f"\033[91m{error.__class__.__name__}: {error}"
                " Data not saved.\n\033[0m", False)
    except Exception as error:
        return (f"\033[91mError file \'{name}\': {error}"
                " Data not saved.\n\033[0m", False)
