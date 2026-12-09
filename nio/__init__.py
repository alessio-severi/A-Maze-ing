# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Configuration, output file and terminal rendering of the project.

The package reads the configuration file, writes the output file with the
maze and renders the maze on the terminal. It uses ``mazegen``, ``graphics``,
``graphics_utils`` and ``theme``.

The public names are:

* ``load_config`` and ``config_txt``: the function that reads the
  configuration file, and the dictionary that stores its values;
* ``create_output_txt``: the function that writes the maze to the output
  file, with a shortest path from the entry to the exit;
* ``manage_rendering``: the function that renders the maze, with or without
  an animation;
* ``DisplaySettings``: the ``TypedDict`` of the settings of the drawing;
* ``ConfigFormatError`` and its subclasses ``ConfigKeyError`` and
  ``ConfigValueError``: the exceptions.
"""

from .config_exceptions import (ConfigFormatError, ConfigKeyError,
                                ConfigValueError)
from .rendering import manage_rendering, DisplaySettings
from .txtgen import create_output_txt
from .parse import load_config, config_txt

__all__ = ["manage_rendering", "DisplaySettings", "create_output_txt",
           "load_config", "config_txt", "ConfigFormatError", "ConfigKeyError",
           "ConfigValueError"]
