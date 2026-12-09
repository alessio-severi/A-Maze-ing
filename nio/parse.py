# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Loading of the configuration file.

This module provides ``load_config``, which reads a configuration file of
``KEY=VALUE`` lines and stores its values in ``config_txt``, a dictionary
with one entry for each accepted key.
"""

import sys
import re
from pathlib import Path
from typing import Any
from graphics_utils import Color, FigureSize
from theme import Theme, THEMES
from .config_exceptions import ConfigFormatError, ConfigKeyError


config_txt: dict[str, Any] = dict(
        FIGURE_SIZE=None,
        FIGURE_COLOR=None,
        WALLS_COLOR=None,
        PATTERN_42_COLOR=None,
        PATH_COLOR=None,
        ENTRY_COLOR=None,
        EXIT_COLOR=None,
        PADDING_TOP=None,
        PADDING_BOTTOM=None,
        PADDING_LEFT=None,
        PADDING_RIGHT=None,
        WIDTH=None,
        HEIGHT=None,
        ENTRY=None,
        EXIT=None,
        OUTPUT_FILE=None,
        PERFECT=None,
        SEED=None,
        FPS=None
    )


# Command to remove read permission for the file owner:
# chmod u-r file_name
def load_config(name: str) -> int:
    """Read the configuration file and store its values in ``config_txt``.

    Parameters
    ----------
    name : str
        Path of the configuration file. A relative path is resolved from
        the root directory of the project; an absolute path is used
        unchanged.

    Returns
    -------
    int
        0 if the file has been read and every key has been stored, 1
        otherwise.

    Notes
    -----
    No ``Exception`` is propagated: every error is reported on the
    standard error stream. If an error occurs, no value of the file is
    stored in ``config_txt``. On success, the colours of the file also
    define the custom theme, ``THEMES[Theme.CUSTOM]``.
    """

    file_path = Path(__file__).resolve(strict=True).parent.parent / name

    try:
        with open(file=file_path, mode='r', encoding='utf-8',
                  newline=None) as handle_file:

            rows = handle_file.read().splitlines()
            _set_config_txt(rows)

    except (FileNotFoundError, PermissionError, ConfigFormatError) as error:
        if isinstance(error, ConfigFormatError):
            config_txt.update(dict.fromkeys(config_txt))

        print(f"\033[91m{error.__class__.__name__}: {error}"
              " Data not loaded.\033[0m", file=sys.stderr)
    except Exception as error:
        print(f"\033[91mError file \'{name}\': {error}"
              " Data not loaded.\033[0m", file=sys.stderr)
    else:
        return 0
    return 1


def _set_config_txt(rows: list[str]) -> None:
    """Parse the lines of the configuration file into ``config_txt``.

    Parameters
    ----------
    rows : list[str]
        The lines of the file. A ``#`` starts a comment, which runs to the
        end of the line, and blank lines are ignored. Every other line must
        have the form ``KEY=VALUE``, with a single ``=``; whitespace before
        the key and after the value is ignored, any other whitespace is
        part of the key or of the value.

    Raises
    ------
    ConfigFormatError
        If a line does not have the form ``KEY=VALUE``.
    ConfigKeyError
        If a key is not accepted, or if an accepted key is missing.

    Notes
    -----
    Each value is converted to the type of its key when the conversion is
    possible; otherwise it is stored as the original string, and the error
    is reported by the component that uses it. A key given more than once
    takes its last value. On success, the colours also define the custom
    theme, ``THEMES[Theme.CUSTOM]``.
    """

    colors: Any = {}

    for row in rows:

        idx = row.find("#")
        if idx != -1:
            row = row[:idx]

        row = row.strip()

        if not row:
            continue

        match = re.fullmatch(r"([^=]+)=([^=]+)", row)
        if not match:
            raise ConfigFormatError("Invalid configuration format: "
                                    f"'{row}'. Expected 'KEY=VALUE'.")

        key, value = match.groups()

        if key not in config_txt:
            raise ConfigKeyError(f"Unknown configuration key: '{key}'.")

        parsed_value: Any = value
        if re.fullmatch(r"PADDING_.+", key):

            # 1. float() non solleva né ValueError né OverflowError per
            #    stringhe troppo lunghe o troppo grandi: restituisce inf
            #    (e accetta anche 'inf' e 'nan').
            # 2. Il controllo di validità non è qui: il valore deve
            #    appartenere all'insieme Padding (restrict=True nel
            #    rendering), che esclude ogni valore non ammesso.
            try:
                parsed_value = float(value)
            except ValueError:
                pass

        elif re.fullmatch(r"WIDTH|HEIGHT|SEED|FPS", key):

            # 3. La regex garantisce solo il formato: int() solleva
            #    comunque ValueError oltre il limite di cifre per la
            #    conversione (4300 di default). In tal caso parsed_value
            #    resta la stringa e l'errore è segnalato dal costruttore.
            if re.fullmatch(r"[+-]?[0-9]+", value):
                try:
                    parsed_value = int(value)
                except ValueError:
                    pass

        elif re.fullmatch(r"ENTRY|EXIT", key):

            # Analogamente al punto 3.
            if re.fullmatch(r"[+-]?[0-9]+,[+-]?[0-9]+", value):
                try:
                    parsed_value = tuple(map(int, value.split(",")))
                except ValueError:
                    pass

        elif key == "FIGURE_SIZE":
            try:
                parsed_value = FigureSize[value]
            except KeyError:
                pass

        elif key == "PERFECT":

            if value in ("True", "False"):
                parsed_value = value == "True"

        elif re.fullmatch(r".+_COLOR", key):
            try:
                parsed_value = Color[value]
            except KeyError:
                pass
            colors[key] = parsed_value

        config_txt[key] = parsed_value

    if tuples := tuple(filter(lambda x: config_txt[x] is None,
                              config_txt.keys())):
        raise ConfigKeyError(f"Missing key: {', '.join(tuples)}.")

    THEMES[Theme.CUSTOM] = colors
