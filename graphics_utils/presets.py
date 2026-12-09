# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Presets of the restrict mode of ``graphics``.

Each class is an enumeration of the values that a parameter may take
when the restrict mode is requested, and it is used by ``graphics`` only
in that case. Outside the restrict mode any valid value is accepted.
"""

from enum import Enum


# Available figure sizes (width, height).
class FigureSize(Enum):
    """Sizes of a figure, as ``(width, height)``.

    The landscape sizes are ``SMALL`` ``(4.0, 3.0)``, ``MEDIUM``
    ``(6.0, 4.0)``, ``LARGE`` ``(8.0, 5.0)`` and ``EXTRA_LARGE``
    ``(10.0, 6.0)``. The members with the prefix ``PORTRAIT_`` have the same
    sizes with width and height swapped. ``SQUARE_SMALL``, ``SQUARE_MEDIUM``
    and ``SQUARE_LARGE`` have equal sides, 4.0, 6.0 and 8.0.

    It restricts the parameter ``figsize`` of ``Figure`` and of
    ``pyplot.subplots``, if the first flag of ``restrict`` is ``True``.
    """

    SMALL = (4.0, 3.0)
    MEDIUM = (6.0, 4.0)
    LARGE = (8.0, 5.0)
    EXTRA_LARGE = (10.0, 6.0)

    PORTRAIT_SMALL = (3.0, 4.0)
    PORTRAIT_MEDIUM = (4.0, 6.0)
    PORTRAIT_LARGE = (5.0, 8.0)
    PORTRAIT_EXTRA_LARGE = (6.0, 10.0)

    SQUARE_SMALL = (4.0, 4.0)
    SQUARE_MEDIUM = (6.0, 6.0)
    SQUARE_LARGE = (8.0, 8.0)


class Padding(float, Enum):
    """Paddings of the limits of the axes, in world units.

    The members are ``P00``, ``P02``, ..., ``P20``, whose values go from 0.0 to
    2.0 in steps of 0.2.

    It restricts the paddings of ``Axes.set_xlim_padding`` and
    ``Axes.set_ylim_padding``, if ``restrict`` is ``True``.
    """

    P00 = 0.0
    P02 = 0.2
    P04 = 0.4
    P06 = 0.6
    P08 = 0.8
    P10 = 1.0
    P12 = 1.2
    P14 = 1.4
    P16 = 1.6
    P18 = 1.8
    P20 = 2.0


class Color(Enum):
    """Named colours, as ``(red, green, blue)`` with the channels in [0, 255].

    The members come in groups: the basic colours, the blues, the greens, a few
    other bright colours, the neon colours, the dark tones and the warm and
    earth tones.

    It restricts the colours of ``Figure``, ``pyplot.subplots`` and of the
    collections, if the second flag of ``restrict`` is ``True``.
    """

    # Basic colours
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)

    RED = (255, 0, 0)
    GREEN = (0, 255, 0)
    BLUE = (0, 0, 255)
    YELLOW = (255, 255, 0)
    CYAN = (0, 255, 255)
    MAGENTA = (255, 0, 255)

    # Blues
    SKY_BLUE = (135, 206, 235)
    ROYAL_BLUE = (65, 105, 225)
    DEEP_BLUE = (0, 70, 180)
    MIDNIGHT_BLUE = (25, 25, 112)
    DARK_SLATE = (58, 80, 125)
    # DARK_SLATE = (42, 58, 91)

    # Greens
    LIME = (50, 205, 50)
    EMERALD = (80, 200, 120)
    SEA_GREEN = (46, 139, 87)
    TEAL = (0, 128, 128)
    MINT = (152, 255, 152)
    LEAF_GREEN = (62, 104, 54)
    GT_GREEN = (92, 145, 85)
    GT_LIME = (178, 211, 108)

    # Extra
    ORANGE = (255, 165, 0)
    CORAL = (255, 127, 80)
    GOLD = (255, 215, 0)
    VIOLET = (138, 43, 226)
    PINK = (255, 105, 180)

    # Neon
    ELECTRIC_CYAN = (0, 245, 255)
    ELECTRIC_BLUE = (0, 140, 255)
    ICE_BLUE = (165, 243, 252)
    NEON_PINK = (255, 0, 168)
    NEON_PURPLE = (161, 0, 255)
    NEON_GREEN = (57, 255, 20)
    NEON_ORANGE = (255, 107, 0)
    ACID_YELLOW = (239, 255, 0)
    MATRIX_GREEN = (0, 255, 65)
    ELECTRIC_ORANGE = (255, 85, 0)
    PLASMA_PURPLE = (190, 75, 255)
    LASER_RED = (255, 35, 65)
    HOLOGRAM_CYAN = (0, 255, 200)
    NEON_WHITE = (235, 250, 255)

    # Dark tones
    OBSIDIAN = (5, 5, 16)
    GT_DARK = (18, 27, 23)
    DEEP_PURPLE = (22, 0, 43)
    DARK_UMBER = (26, 15, 10)
    DEEP_SEA = (0, 38, 56)
    DEEP_JADE = (4, 30, 24)
    MAROON = (90, 25, 25)

    # Warm and earth tones
    SANDSTONE = (210, 170, 115)
    ORICHALCUM = (232, 152, 60)
    GILT = (203, 164, 68)
    RUST = (158, 55, 32)
    IVORY = (255, 248, 225)
    LEMON = (255, 228, 120)


class StrokeWidth(int, Enum):
    """Thickness parameters of the segments: the odd integers from 1 to 9.

    It restricts the parameter ``linewidths`` of ``LineCollection``, if the
    first flag of ``restrict`` is ``True``.
    """

    SW_1 = 1
    SW_3 = 3
    SW_5 = 5
    SW_7 = 7
    SW_9 = 9


class Size(int, Enum):
    """Size parameters of the rectangles: the odd integers from 1 to 9.

    It restricts the parameter ``sizes`` of ``RectangleCollection``, if the
    first flag of ``restrict`` is ``True``.
    """

    S_1 = 1
    S_3 = 3
    S_5 = 5
    S_7 = 7
    S_9 = 9


class AnimationSpeed(int, Enum):
    """Speeds of an animation: the integers from 1 to 5.

    It restricts the parameter ``speed`` of ``FuncAnimation`` if ``restrict``
    is ``True``.
    """

    AS_1 = 1
    AS_2 = 2
    AS_3 = 3
    AS_4 = 4
    AS_5 = 5
