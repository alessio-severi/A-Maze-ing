# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Pyplot: functions to create a figure with its ``Axes`` and to show it.

The module keeps a reference to the figure created by the last call to
``subplots``: ``show`` shows that figure.
"""

from collections.abc import Callable
from .figure import Figure
from .axes import Axes


_current_figure: Figure | None = None


def subplots(figsize: tuple[float, float] = (8.0, 8.0),
             restrict: tuple[bool, bool] = (False, False)
             ) -> tuple[Figure, Axes]:
    """Create a figure with one ``Axes``.

    Parameters
    ----------
    figsize : tuple[float, float], default (8.0, 8.0)
        Width and height of the figure, as in ``Figure``.
    restrict : tuple[bool, bool], default (False, False)
        Flags of the restrict mode of the figure. If the first is ``True``,
        ``figsize`` must be a value of ``graphics_utils.presets.FigureSize``.
        If the second is ``True``, the background colour of the figure must be
        a value of ``graphics_utils.presets.Color``.

    Returns
    -------
    tuple[Figure, Axes]
        The new figure and its ``Axes``, which is already in the list ``axes``
        of the figure.

    See Also
    --------
    Figure :
        Raises ``GraphicsTypeError`` if ``figsize`` or ``restrict`` has an
        invalid type, where numbers are checked by their exact type, so a
        ``bool`` is rejected where an ``int`` or a ``float`` is required;
        ``GraphicsValueError`` if a dimension of ``figsize`` is not greater
        than 0; ``GraphicsRestrictValueError`` if ``figsize`` does not satisfy
        the restrict mode, or if a flag of ``restrict`` is ``True`` and
        ``graphics_utils`` is not installed; and ``TerminalError`` on POSIX
        systems, if standard input is not a terminal.

    Notes
    -----
    The new figure replaces the previous one as the figure that ``show`` shows.
    """

    global _current_figure

    fig = Figure(figsize, restrict=restrict)
    ax = Axes()

    fig.axes.append(ax)
    _current_figure = fig

    return fig, ax


def show(event: Callable[[], str | None] | None = None,
         persistent: bool = True) -> None:
    """Show the figure created by the last call to ``subplots``.

    Nothing happens if no figure has been created.

    Parameters
    ----------
    event : callable or None, default None
        Function without arguments that returns a ``str`` or ``None``. It is
        called repeatedly, and the figure is closed when it returns
        ``"close"``. It is required if ``persistent`` is ``False`` and ignored
        otherwise.
    persistent : bool, default True
        If ``True``, the figure stays on the screen when the function returns.
        If ``False``, it is closed through ``event`` and the screen is cleared.

    See Also
    --------
    Figure.show :
        Method of ``Figure`` that shows the figure. It raises
        ``GraphicsTypeError`` if ``event`` is neither callable nor ``None``,
        if ``persistent`` is not a ``bool``, if ``axes`` of the figure is not
        a list of ``Axes``, or if an ``Axes`` contains an object that is
        neither a ``LineCollection`` nor a ``RectangleCollection``;
        ``GraphicsValueError`` if ``persistent`` is ``False`` and ``event`` is
        ``None``, or if ``axes`` of the figure is empty; and
        ``TerminalSizeError`` if the terminal is too small for the figure, as
        described in the notes of ``Figure``.
    """

    if _current_figure is not None:
        _current_figure.show(event, persistent)
