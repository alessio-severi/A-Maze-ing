# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Menu of the project, shown in the terminal.

The package provides the ``textual`` app that implements the menu. In the menu
the user can interact by choosing the settings and the action to perform, and
the app returns that action. It uses ``textual`` and ``rich``.

The public names are:

* ``MazeMenu``: the app that implements the menu;
* ``settings``: the dictionary of the values of the settings. At the
  first start the menu shows its default values. The actions
  "Generate Maze" and "Run Animation" store in it the changes made to
  the settings, and the menu shows the new values at its next start;
* ``MenuSettings``: the ``TypedDict`` of ``settings``;
* ``Message``: the type of the messages that the menu displays.
"""

from .view import MazeMenu, settings, MenuSettings, Message

__all__ = ["MazeMenu", "settings", "MenuSettings", "Message"]
