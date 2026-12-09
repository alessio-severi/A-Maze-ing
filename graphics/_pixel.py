# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Pixel of the canvas."""

from dataclasses import dataclass


@dataclass
class Pixel:
    """One pixel of the canvas.

    Attributes
    ----------
    intensity : float, default 0.0
        Intensity of the pixel.
    color : tuple[int, int, int], default (255, 255, 255)
        Colour of the pixel, as the RGB channels, each in the range [0, 255].
    """

    intensity: float = 0.0
    color: tuple[int, int, int] = (255, 255, 255)
