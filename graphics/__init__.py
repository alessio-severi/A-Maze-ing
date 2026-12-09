# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Standalone package that draws figures on the terminal.

The terminal is used as a raster display: a figure is drawn on a canvas
of pixels, and each pixel is printed as a few spaces with a coloured
background. The package depends on no other package of the project, and
it works on POSIX systems and on Windows. On POSIX systems standard
input must be a terminal.

The public names are:

* ``pyplot``: the functions ``subplots`` and ``show``, to create a
  figure with its axes and to show it;
* ``Figure`` and ``Axes``: the figure, and the region of it where the
  collections are drawn;
* ``Collection``, ``LineCollection`` and ``RectangleCollection``: the
  segments and the rectangles to draw, with ``IntGeometry`` and
  ``FloatGeometry``, the type aliases of their geometries;
* ``FuncAnimation``: the animation of a figure;
* ``GraphicsError`` and its subclasses ``GraphicsTypeError``,
  ``GraphicsValueError``, ``GraphicsRestrictValueError``,
  ``TerminalError`` and ``TerminalSizeError``: the exceptions.

A typical use::

    from graphics import FloatGeometry, LineCollection, pyplot as plt

    fig, ax = plt.subplots(figsize=(6.0, 4.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    lines = LineCollection[FloatGeometry](
        [((0.0, 0.0), (10.0, 0.0)), ((0.0, 0.0), (0.0, 5.0))],
        color=(255, 0, 0))
    ax.add_collection(lines)
    plt.show()

The optional package ``graphics_utils`` makes the *restrict mode*
available: when it is requested, through the ``restrict`` arguments, the
sizes, the colours and other parameters must belong to the presets of
``graphics_utils.presets``. Without that package the restrict mode is
not available, and requesting it raises ``GraphicsRestrictValueError``.
"""

from . import pyplot
from .figure import Figure
from .axes import Axes
from .collection import (Collection, LineCollection, RectangleCollection,
                         IntGeometry, FloatGeometry)
from .animation import FuncAnimation
from .graphics_exceptions import (GraphicsError, GraphicsRestrictValueError,
                                  GraphicsTypeError, GraphicsValueError,
                                  TerminalError, TerminalSizeError)


__all__ = ["pyplot", "FuncAnimation", "Axes", "Figure", "LineCollection",
           "IntGeometry", "FloatGeometry",
           "RectangleCollection", "Collection", "GraphicsError",
           "GraphicsTypeError", "GraphicsValueError",
           "GraphicsRestrictValueError", "TerminalError", "TerminalSizeError"]
