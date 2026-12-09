# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Point of the plane."""

from dataclasses import dataclass


@dataclass
class Point:
    """A point of the plane, with float coordinates.

    The package uses it for points in canvas coordinates: ``x`` increases to
    the right and ``y`` increases downwards.

    Attributes
    ----------
    x : float
        Horizontal coordinate.
    y : float
        Vertical coordinate.

    See Also
    --------
    Axes._transform : Map a point from world to canvas coordinates.
    """

    x: float
    y: float
