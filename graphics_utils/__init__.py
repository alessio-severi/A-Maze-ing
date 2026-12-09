# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Optional utilities for ``graphics``.

The package adds functionality to ``graphics``. It offers:

* the presets that ``graphics`` uses in the *restrict mode*, defined in the
  module ``graphics_utils.presets`` and also importable from
  ``graphics_utils``: ``FigureSize``, ``Padding``, ``Color``,
  ``StrokeWidth``, ``Size`` and ``AnimationSpeed``;
* the keyboard input of the subpackage ``graphics_utils.keyboard_utils``,
  which the user may use to control ``pyplot.show`` and ``FuncAnimation``
  with the keys, through their parameter ``event``. It must be imported
  explicitly.

When the package is installed, ``graphics`` detects it and its restrict
mode becomes available.
"""

from .presets import (Color, FigureSize, Padding, Size,
                      StrokeWidth, AnimationSpeed)


__all__ = ["Color", "FigureSize", "Padding", "Size", "StrokeWidth",
           "AnimationSpeed"]
