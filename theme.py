# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Colour themes for the drawing of the maze.

This module provides ``Theme``, the enumeration of the themes; ``ThemeColors``,
the type of the colours of a theme; and ``THEMES``, the dictionary that maps
each theme to its colours.

``THEMES`` holds the seven predefined themes. ``nio.load_config`` adds to it
the theme ``Theme.CUSTOM``, with the colours of the configuration file, when
it reads the file successfully.
"""

from enum import Enum
from graphics_utils import Color
from typing import TypedDict


class Theme(Enum):
    """Theme of the colours for the drawing of the maze.

    The members are:

    * ``ATLANTIS``, ``NOVA``, ``CYBERPUNK``, ``GALAXY``, ``NEURODIKTYON``,
      ``ARIADNE`` and ``GIVERNY``: the predefined themes;
    * ``CUSTOM``: the theme that the configuration file defines.

    The value of each member is a lower-case ``str``, for example
    ``"galaxy"`` for ``GALAXY``.
    """

    ATLANTIS = "atlantis"
    NOVA = "nova"
    CYBERPUNK = "cyberpunk"
    GALAXY = "galaxy"
    NEURODIKTYON = "neurodiktyon"
    ARIADNE = "ariadne"
    GIVERNY = "giverny"
    CUSTOM = "custom"


class ThemeColors(TypedDict):
    """Colours of a theme, one for each element of the drawing.

    A ``str`` is not a valid colour: ``nio.manage_rendering`` rejects it.

    Attributes
    ----------
    FIGURE_COLOR : Color or str
        Background colour of the figure.
    WALLS_COLOR : Color or str
        Colour of the walls.
    PATTERN_42_COLOR : Color or str
        Colour of the 42 pattern.
    PATH_COLOR : Color or str
        Colour of a shortest path from the entry to the exit.
    ENTRY_COLOR : Color or str
        Colour of the entry cell.
    EXIT_COLOR : Color or str
        Colour of the exit cell.
    """

    FIGURE_COLOR: Color | str
    WALLS_COLOR: Color | str
    PATTERN_42_COLOR: Color | str
    PATH_COLOR: Color | str
    ENTRY_COLOR: Color | str
    EXIT_COLOR: Color | str


THEMES: dict[Theme, ThemeColors] = {
    Theme.ATLANTIS: {
        "FIGURE_COLOR": Color.DEEP_SEA,
        "WALLS_COLOR": Color.TEAL,
        "PATTERN_42_COLOR": Color.ORICHALCUM,
        "PATH_COLOR": Color.HOLOGRAM_CYAN,
        "ENTRY_COLOR": Color.IVORY,
        "EXIT_COLOR": Color.CORAL
    },

    Theme.NOVA: {
        "FIGURE_COLOR": Color.OBSIDIAN,
        "WALLS_COLOR": Color.IVORY,
        "PATTERN_42_COLOR": Color.LEMON,
        "PATH_COLOR": Color.SKY_BLUE,
        "ENTRY_COLOR": Color.LASER_RED,
        "EXIT_COLOR": Color.CORAL
    },

    Theme.CYBERPUNK: {
        "FIGURE_COLOR": Color.DEEP_PURPLE,
        "WALLS_COLOR": Color.NEON_PURPLE,
        "PATTERN_42_COLOR": Color.NEON_PINK,
        "PATH_COLOR": Color.ELECTRIC_CYAN,
        "ENTRY_COLOR": Color.NEON_GREEN,
        "EXIT_COLOR": Color.ACID_YELLOW
    },

    Theme.GALAXY: {
        "FIGURE_COLOR": Color.OBSIDIAN,
        "WALLS_COLOR": Color.ELECTRIC_BLUE,
        "PATTERN_42_COLOR": Color.ICE_BLUE,
        "PATH_COLOR": Color.NEON_WHITE,
        "ENTRY_COLOR": Color.NEON_GREEN,
        "EXIT_COLOR": Color.NEON_PINK
    },

    Theme.NEURODIKTYON: {
        "FIGURE_COLOR": Color.OBSIDIAN,
        "WALLS_COLOR": Color.MATRIX_GREEN,
        "PATTERN_42_COLOR": Color.ELECTRIC_CYAN,
        "PATH_COLOR": Color.WHITE,
        "ENTRY_COLOR": Color.GOLD,
        "EXIT_COLOR": Color.NEON_ORANGE
    },

    Theme.ARIADNE: {
        "FIGURE_COLOR": Color.DARK_UMBER,
        "WALLS_COLOR": Color.SANDSTONE,
        "PATTERN_42_COLOR": Color.IVORY,
        "PATH_COLOR": Color.LASER_RED,
        "ENTRY_COLOR": Color.DARK_SLATE,
        "EXIT_COLOR": Color.GOLD
    },

    Theme.GIVERNY: {
        "FIGURE_COLOR": Color.DEEP_JADE,
        "WALLS_COLOR": Color.EMERALD,
        "PATTERN_42_COLOR": Color.IVORY,
        "PATH_COLOR": Color.GOLD,
        "ENTRY_COLOR": Color.SKY_BLUE,
        "EXIT_COLOR": Color.PLASMA_PURPLE
    }
}
