"""Figure: defines a figure and its implementation on a canvas.

A figure is what the terminal shows: a region that encloses the drawing
areas of its ``Axes``, where the caller works in world coordinates.
Internally, however, ``Figure`` also implements the drawing areas in its
canvas, an internal image of pixels that renders the figure.
"""

from math import ceil, floor, ulp
import shutil
import sys
from typing import TYPE_CHECKING, cast
from collections.abc import Callable
from time import sleep
from ._canvas import Canvas
from .axes import Axes
from .collection import LineCollection, RectangleCollection
from ._drawing import draw_line, draw_rectangles, get_rectangle_pixels
from .graphics_exceptions import (TerminalSizeError, GraphicsTypeError,
                                  GraphicsValueError,
                                  GraphicsRestrictValueError)


try:
    from graphics_utils.presets import FigureSize, Color

    _RESTRICT_AVAILABLE = True
except ImportError:
    _RESTRICT_AVAILABLE = False


FloatCoordinates = tuple[float, float]
FloatGeometry = tuple[FloatCoordinates, FloatCoordinates]


class Figure:
    """Defines a figure and its implementation on a canvas.

    A ``Figure`` has a size ``figsize`` and a background colour ``facecolor``.
    Its ``Axes`` are the elements of the public list ``axes``, which is
    initially empty: they are added by appending them to it.
    ``pyplot.subplots`` creates a ``Figure`` that already contains one
    ``Axes``.

    Parameters
    ----------
    figsize : tuple[float, float]
        Width and height of the figure, each an ``int`` or a ``float`` greater
        than 0. Their ratio is the format of the figure, for instance 16:9, and
        the canvas of the ``Figure`` has the same format, up to the rounding to
        whole pixels. The size of the canvas is described in the notes.
    facecolor : tuple[int, int, int], default (255, 255, 255)
        Background colour of the figure, as the RGB channels, each in the range
        [0, 255].
    restrict : tuple[bool, bool], default (False, False)
        Flags of the restrict mode. If the first is ``True``, ``figsize`` must
        be a value of ``graphics_utils.presets.FigureSize``. If the second is
        ``True``, ``facecolor`` must be a value of
        ``graphics_utils.presets.Color``.

    Attributes
    ----------
    axes : list[Axes]
        The axes of the figure. They are implemented in this order.
    figsize : tuple[float, float]
        Width and height of the figure.
    facecolor : tuple[int, int, int]
        Background colour.

    Raises
    ------
    GraphicsTypeError
        If an argument has an invalid type. Numbers are checked by their exact
        type, so a ``bool`` is rejected where an ``int`` or a ``float`` is
        required.
    GraphicsValueError
        If a dimension of ``figsize`` is not greater than 0, or a colour
        channel is outside [0, 255].
    GraphicsRestrictValueError
        If ``figsize`` or ``facecolor`` does not satisfy the restrict mode, or
        if a flag of ``restrict`` is ``True`` and ``graphics_utils`` is not
        installed.
    TerminalError
        On POSIX systems, if standard input is not a terminal, which the canvas
        of the ``Figure`` needs in order to determine the aspect ratio of a
        character cell.

    Notes
    -----
    The ``dpi`` is the resolution of the canvas, that is the number of pixels
    for each unit along the width (or the height) of the figure: the ``width``
    and the ``height`` of the canvas are ``floor(figsize[0] * dpi)`` and
    ``floor(figsize[1] * dpi)``. At each drawing, the ``Figure`` chooses the
    smallest integer ``dpi`` for which two points one world unit apart, in the
    drawing area of an ``Axes``, are separated by a minimum number of pixels:
    at a lower resolution, distinct elements of the drawing would collapse onto
    one another. This minimum is at least one. It is raised by the
    ``linewidths`` of a collection of segments or by the ``sizes`` of a
    collection of rectangles. The size of a pixel on the screen depends on the
    terminal, so these parameters simulate the thickness of the segments and
    the size of the rectangles with respect to the space around them: the
    higher the resolution, the thinner or smaller the elements look. The
    derivation of this rule is given in the comments of the source code.

    The figure can be drawn only if the terminal has more than five columns in
    addition to the columns occupied by ``width`` pixels, and more than five
    lines in addition to ``height`` lines; otherwise ``TerminalSizeError`` is
    raised, and its message gives the size of the terminal and the minimum
    size that it must have.

    The collections are drawn ``Axes`` by ``Axes``, in the order of the list
    ``axes``, and within each ``Axes`` in the order in which they were added:
    what is drawn later covers what is drawn earlier. Segments and rectangles
    are clipped to the drawing area of their ``Axes``: the parts outside it are
    not drawn.
    """

    def __init__(self, figsize: tuple[float, float],
                 facecolor: tuple[int, int, int] = (255, 255, 255),
                 restrict: tuple[bool, bool] = (False, False)) -> None:
        """Initialise the instance; see the class documentation."""

        self._canvas: Canvas | None = None
        self._set_restrict(restrict)
        self.set_figsize(figsize)
        self.set_facecolor(facecolor)
        self._set_canvas(10)
        self.axes: list[Axes] = []

    @property
    def figsize(self) -> tuple[float, float]:
        """Width and height of the figure."""

        return self._figsize

    @property
    def facecolor(self) -> tuple[int, int, int]:
        """Background colour of the figure, as the RGB channels."""

        return self._facecolor

    def _set_restrict(self, restrict: tuple[bool, bool]) -> None:
        """Validate and store the restrict mode.

        Parameters
        ----------
        restrict : tuple[bool, bool]
            The two flags of the restrict mode.

        Raises
        ------
        GraphicsTypeError
            If ``restrict`` is not a tuple of two ``bool``.
        GraphicsRestrictValueError
            If a flag is ``True`` and ``graphics_utils`` is not installed.
        """

        if not (isinstance(restrict, tuple) and len(restrict) == 2
                and all(isinstance(value, bool) for value in restrict)):
            raise GraphicsTypeError("Restrict must be a tuple[bool, bool].")

        if any(restrict) and not _RESTRICT_AVAILABLE:
            raise GraphicsRestrictValueError(
                "Restrict mode requires the optional graphics_utils package.")

        self._restrict = restrict

    def set_figsize(self, figsize: tuple[float, float]) -> None:
        """Set the width and the height of the figure.

        Parameters
        ----------
        figsize : tuple[float, float]
            Width and height, each an ``int`` or a ``float`` greater than 0.

        Raises
        ------
        GraphicsTypeError
            If ``figsize`` is not a tuple of two values, each an ``int`` or a
            ``float`` (``bool`` is rejected).
        GraphicsValueError
            If a dimension is not greater than 0.
        GraphicsRestrictValueError
            If the first flag of ``restrict`` is ``True`` and ``figsize`` is
            not a value of ``graphics_utils.presets.FigureSize``.
        """

        if not (isinstance(figsize, tuple) and len(figsize) == 2
                and all(map(lambda x: type(x) in (int, float), figsize))):

            raise GraphicsTypeError("Figsize must be a tuple (width, height), "
                                    "where each value must be an integer "
                                    "or a float.")

        if any(map(lambda x: x <= 0, figsize)):
            raise GraphicsValueError("Each figsize dimension must be "
                                     "greater than 0.")

        if self._restrict[0] and figsize not in (member.value for member
                                                 in FigureSize):
            raise GraphicsRestrictValueError("Figsize does not belong "
                                             "to the restricted dataset.")
        self._figsize = figsize

    def set_facecolor(self, color: tuple[int, int, int]) -> None:
        """Set the background colour of the figure.

        Parameters
        ----------
        color : tuple[int, int, int]
            Colour as the RGB channels, each in the range [0, 255].

        Raises
        ------
        GraphicsTypeError
            If ``color`` is not a tuple of three ``int`` (``bool`` is
            rejected).
        GraphicsValueError
            If a channel is outside [0, 255].
        GraphicsRestrictValueError
            If the second flag of ``restrict`` is ``True`` and ``color`` is not
            a value of ``graphics_utils.presets.Color``.
        """

        if not (isinstance(color, tuple) and len(color) == 3
                and all(type(x) is int for x in color)):

            raise GraphicsTypeError("Color must be in RGB format "
                                    "(tuple[int, int, int]).")

        if any(map(lambda x: x < 0 or x > 255, color)):
            raise GraphicsValueError("Each RGB color channel must be "
                                     "in the range [0, 255].")

        if self._restrict[1] and color not in (member.value for member
                                               in Color):
            raise GraphicsRestrictValueError("Color does not belong "
                                             "to the restricted dataset.")

        self._facecolor = color

    def _set_canvas(self, dpi: int) -> bool:
        """Create the canvas for a resolution, if needed.

        A canvas is created, with a ``width`` of ``floor(figsize[0] * dpi)``
        and a ``height`` of ``floor(figsize[1] * dpi)``, unless the ``Figure``
        already has a canvas with that ``width``, that ``height`` and the
        ``facecolor`` of the figure: that canvas is then kept, with its pixels.

        Parameters
        ----------
        dpi : int
            Resolution of the canvas: pixels for each unit along the width (or
            the height) of the figure.

        Returns
        -------
        bool
            ``True`` if a canvas has been created, ``False`` if the existing
            one has been kept.
        """

        width = floor(self._figsize[0] * dpi)
        height = floor(self._figsize[1] * dpi)

        if (self._canvas is not None and self._canvas.width == width
                and self._canvas.height == height
                and self._canvas.facecolor == self.facecolor):
            return False

        self._canvas = Canvas(width, height, self.facecolor)
        return True

    # Per la derivazione matematica, vedere la nota a fine classe.
    def _get_min_dpi(self, xlim: tuple[float, float],
                     ylim: tuple[float, float],
                     linewidths: int) -> int:
        """Return the smallest resolution required for a drawing area.

        The resolution is the smallest ``dpi`` for which two points one world
        unit apart, in the drawing area, are separated by a minimum number of
        pixels, which the collections can raise. The rule is described in the
        notes of the class.

        Parameters
        ----------
        xlim : tuple[float, float]
            Limits of the drawing area along ``x``, in either order.
        ylim : tuple[float, float]
            Limits of the drawing area along ``y``, in either order.
        linewidths : int
            Value that raises the minimum number of pixels: the ``linewidths``
            of a collection of segments or the ``sizes`` of a collection of
            rectangles; 1 if the minimum is not raised.

        Returns
        -------
        int
            The resolution ``dpi``.

        Notes
        -----
        The derivation is given in the comments at the end of the class.
        """

        xmin, xmax = xlim
        ymin, ymax = ylim

        # linewidths >= 1. Nel rendering terminale la linea mantiene lo
        # spessore di un pixel; la riduzione del suo spessore viene simulato
        # aumentando la scala minima:
        #
        #     linewidths = 1  ->  scale = 2
        #     linewidths = 2  ->  scale = 3
        #     ...
        #
        scale = linewidths + 1

        min_width = ceil(scale * abs(xmax - xmin))
        min_height = ceil(scale * abs(ymax - ymin))

        dpi_x = ceil(min_width / self._figsize[0])
        dpi_y = ceil(min_height / self._figsize[1])

        return max(dpi_x, dpi_y)

    def show(self, event: Callable[[], str | None] | None,
             persistent: bool) -> None:
        """Show the figure on the terminal.

        The screen and its scrollback buffer are cleared before the figure is
        shown. The figure then remains persistently displayed on the screen or
        is closed, depending on the arguments of the method. The cursor is
        hidden while the method runs and restored when it returns.

        Parameters
        ----------
        event : callable or None
            Function without arguments that returns a ``str`` or ``None``. It
            is called repeatedly, and the figure is closed when it returns
            ``"close"``. It is required if ``persistent`` is ``False`` and
            ignored otherwise.
        persistent : bool
            If ``True``, the figure stays on the screen when the method
            returns. If ``False``, it is closed through ``event`` and the
            screen is cleared.

        Raises
        ------
        GraphicsTypeError
            If ``event`` is neither callable nor ``None``, or if ``persistent``
            is not a ``bool``.
        GraphicsValueError
            If ``persistent`` is ``False`` and ``event`` is ``None``.

        See Also
        --------
        _draw :
            Raises ``GraphicsTypeError`` if ``axes`` is not a list of
            ``Axes``, or if an ``Axes`` contains an object that is neither a
            ``LineCollection`` nor a ``RectangleCollection``;
            ``GraphicsValueError`` if ``axes`` is empty; and
            ``TerminalSizeError`` if the terminal is too small for the
            canvas, as described in the notes of the class.
        _check_terminal_size :
            Called while the method waits for ``"close"``: it checks only
            the columns, and raises ``TerminalSizeError`` if the terminal is
            too narrow for the canvas.
        """

        if event is not None and not callable(event):
            raise GraphicsTypeError("Event must be callable or None.")

        if not isinstance(persistent, bool):
            raise GraphicsTypeError("Persistent must be a bool.")

        if not persistent and event is None:
            raise GraphicsValueError("Event cannot be None when "
                                     "persistent is False.")

        # nasconde il cursore
        sys.stdout.write("\033[?25l")

        try:
            self._clear()
            self._draw()
            if TYPE_CHECKING:
                self._canvas = cast(Canvas, self._canvas)

            sys.stdout.write(self._canvas.render())
            sys.stdout.flush()

            # if not persistent: tuttavia, per mypy si esplicita in
            if not persistent and event is not None:
                required_columns = self._canvas.width * len(
                    self._canvas.pixel_unit)
                try:
                    while event() != "close":
                        sleep(0.02)
                        Figure._check_terminal_size(required_columns)
                finally:
                    sys.stdout.write("\033[2J\033[3J\033[H")

        finally:
            sys.stdout.write("\033[?25h")
            sys.stdout.flush()

    def _draw(self) -> None:
        """Implement the figure on the canvas.

        The canvas is set up with the ``width`` and the ``height`` that
        correspond to the resolution required by the figure, and with the
        background colour of the figure. Each collection of each ``Axes`` is
        then clipped to the drawing area of its ``Axes``, its world coordinates
        are mapped to canvas coordinates according to the limits and the aspect
        of the ``Axes``, and it is drawn on the canvas. The resolution, the
        order of drawing and the clipping are described in the notes of the
        class. On repeated calls, if the ``width``, the ``height`` and the
        background colour of the canvas do not change, the canvas is cleared,
        that is, all its pixels are reset to the background; otherwise a new
        canvas is created.

        Raises
        ------
        GraphicsTypeError
            If ``axes`` is not a list of ``Axes``, or if an ``Axes`` contains
            an object that is neither a ``LineCollection`` nor a
            ``RectangleCollection``.
        GraphicsValueError
            If ``axes`` is empty.
        TerminalSizeError
            If the terminal is too small for the canvas, as described in the
            notes of the class.
        """

        if not isinstance(self.axes, list):
            raise GraphicsTypeError("Figure must contain a list of Axes.")

        if not self.axes:
            raise GraphicsValueError("Figure must contain at least one Axes.")
        # subplots() crea esattamente un Axes
        dpi = []

        for ax in self.axes:
            if not isinstance(ax, Axes):
                raise GraphicsTypeError("Each element of axes must be "
                                        "an instance of Axes.")

            dpi.append(self._get_min_dpi(ax.xlim, ax.ylim, 1))
            for collection in ax.collections:
                if (isinstance(collection, LineCollection)
                        and collection.linewidths > 1):
                    dpi.append(self._get_min_dpi(ax.xlim, ax.ylim,
                                                 collection.linewidths))

                elif (isinstance(collection, RectangleCollection)
                        and collection.sizes > 1):
                    dpi.append(self._get_min_dpi(ax.xlim, ax.ylim,
                                                 collection.sizes))

        dpi_max = max(dpi)
        self._check_canvas_fits(dpi_max)

        if TYPE_CHECKING:
            self._canvas = cast(Canvas, self._canvas)

        if not self._set_canvas(dpi_max):
            self._canvas.clear()

        terminal_columns, terminal_lines = shutil.get_terminal_size()
        required_columns = self._canvas.width * len(self._canvas.pixel_unit)
        required_lines = self._canvas.height
        if (required_columns + 5 >= terminal_columns
                or required_lines + 5 >= terminal_lines):
            raise TerminalSizeError(
                f"Terminal too small: "
                f"available {terminal_columns}x{terminal_lines}, "
                f"required min {required_columns + 6}x{required_lines + 6}.")

        for ax in self.axes:
            for collection in ax.collections:
                if isinstance(collection, LineCollection):
                    for p1, p2 in collection._segments:

                        segment = Figure._clip_segment(p1, p2,
                                                       ax.xlim, ax.ylim)
                        if segment is None:
                            continue
                        p1, p2 = segment

                        p1_canvas = ax._transform(*p1, self._canvas.width,
                                                  self._canvas.height)
                        p2_canvas = ax._transform(*p2, self._canvas.width,
                                                  self._canvas.height)
                        draw_line(self._canvas, p1_canvas, p2_canvas,
                                  collection.color)

                elif isinstance(collection, RectangleCollection):
                    pixels: set[tuple[int, int]] = set()
                    pixel_size = ax._pixel_size(self._canvas.width,
                                                self._canvas.height)

                    for p1, p2 in collection._rectangles:
                        rectangle = Figure._clip_rectangle(p1, p2, ax.xlim,
                                                           ax.ylim,
                                                           collection.border,
                                                           pixel_size)
                        if rectangle is None:
                            continue
                        p1, p2 = rectangle

                        p1_canvas = ax._transform(*p1, self._canvas.width,
                                                  self._canvas.height)
                        p2_canvas = ax._transform(*p2, self._canvas.width,
                                                  self._canvas.height)
                        pixels |= get_rectangle_pixels(p1_canvas, p2_canvas)

                    draw_rectangles(self._canvas, pixels,
                                    collection.color, collection.border)
                else:
                    raise GraphicsTypeError("Axes must contain only "
                                            "LineCollection or "
                                            "RectangleCollection objects.")

    @staticmethod
    def _clip_segment(p1: FloatCoordinates,
                      p2: FloatCoordinates,
                      xlim: tuple[float, float],
                      ylim: tuple[float, float]
                      ) -> FloatGeometry | None:
        """Clip a segment to the drawing area.

        The result is the intersection of the segment with the drawing area,
        boundary included.

        Parameters
        ----------
        p1 : tuple[float, float]
            First extreme of the segment, in world coordinates.
        p2 : tuple[float, float]
            Second extreme of the segment, in world coordinates.
        xlim : tuple[float, float]
            Limits of the drawing area along ``x``, in either order.
        ylim : tuple[float, float]
            Limits of the drawing area along ``y``, in either order.

        Returns
        -------
        tuple[tuple[float, float], tuple[float, float]] or None
            The extremes of the intersection, in the order of ``p1`` and
            ``p2``, or ``None`` if the intersection is empty.

        Examples
        --------
        >>> xlim = ylim = (0.0, 1.0)
        >>> Figure._clip_segment((-1.0, 0.5), (2.0, 0.5), xlim, ylim)
        ((0.0, 0.5), (1.0, 0.5))
        >>> Figure._clip_segment((2.0, 2.0), (3.0, 3.0), xlim, ylim) is None
        True
        """

        x1, y1 = p1
        x2, y2 = p2

        dx = x2 - x1
        dy = y2 - y1

        # La retta passante per p1 e p2 viene rappresentata
        # parametricamente come:
        #
        # x(t) = x1 + t * dx
        # y(t) = y1 + t * dy
        #
        # con 0 <= t <= 1 per il segmento p1-p2.

        # Intersezioni della retta con x = xlim[0] e x = xlim[1].
        if dx:
            t_xlim0 = (xlim[0] - x1) / dx
            t_xlim1 = (xlim[1] - x1) / dx

            t_x_min = min(t_xlim0, t_xlim1)
            t_x_max = max(t_xlim0, t_xlim1)

        elif min(xlim) <= x1 <= max(xlim):
            t_x_min, t_x_max = 0.0, 1.0
        else:
            return None

        # Intersezioni della retta con y = ylim[0] e y = ylim[1].
        if dy:
            t_ylim0 = (ylim[0] - y1) / dy
            t_ylim1 = (ylim[1] - y1) / dy

            t_y_min = min(t_ylim0, t_ylim1)
            t_y_max = max(t_ylim0, t_ylim1)

        elif min(ylim) <= y1 <= max(ylim):
            t_y_min, t_y_max = 0.0, 1.0
        else:
            return None

        # Intersezione degli intervalli di t rispetto a x e y
        # con l'intervallo [0, 1] del segmento p1-p2.
        t_min = max(0.0, t_x_min, t_y_min)
        t_max = min(1.0, t_x_max, t_y_max)

        # Se l'intersezione è vuota, il segmento non è visibile, a meno che
        # t_min superi t_max solo per l'errore di arrotondamento: allora il
        # segmento tocca l'area in un punto (un angolo).
        if t_min > t_max:
            x_err = 4 * ulp(max(abs(x1), abs(x2), abs(xlim[0]), abs(xlim[1])))
            y_err = 4 * ulp(max(abs(y1), abs(y2), abs(ylim[0]), abs(ylim[1])))
            tolerance = ((x_err / abs(dx) if dx else 0.0)
                         + (y_err / abs(dy) if dy else 0.0))

            if t_min - t_max > tolerance:
                return None

        # I due estremi dell'intervallo vengono riportati sulla retta
        # parametrica; un estremo ricalcolato viene tenuto dentro l'area.
        # Un estremo non modificato dal clipping resta quello originale,
        # senza errori di arrotondamento.
        x_low, x_high = sorted(xlim)
        y_low, y_high = sorted(ylim)

        if t_min == 0.0:
            _p1 = p1
        else:
            _p1 = (min(max(x1 + t_min * dx, x_low), x_high),
                   min(max(y1 + t_min * dy, y_low), y_high))

        if t_max == 1.0:
            _p2 = p2
        else:
            _p2 = (min(max(x1 + t_max * dx, x_low), x_high),
                   min(max(y1 + t_max * dy, y_low), y_high))

        return _p1, _p2

    @staticmethod
    def _clip_rectangle(p1: FloatCoordinates,
                        p2: FloatCoordinates,
                        xlim: tuple[float, float],
                        ylim: tuple[float, float],
                        border: bool,
                        pixel_size: tuple[float, float]
                        ) -> FloatGeometry | None:
        """Clip a rectangle to the drawing area.

        The result is the intersection of the rectangle with the drawing area.
        If ``border`` is ``False``, the intersection is computed with the
        drawing area widened by one pixel on each side. Where the rectangle is
        cut, the layer of pixels kept beyond the drawing area is the border of
        the rectangle obtained by the clipping, which is left out later: no
        pixel inside the drawing area is lost.

        Parameters
        ----------
        p1 : tuple[float, float]
            A vertex of the rectangle, in world coordinates.
        p2 : tuple[float, float]
            The opposite vertex, in world coordinates.
        xlim : tuple[float, float]
            Limits of the drawing area along ``x``, in either order.
        ylim : tuple[float, float]
            Limits of the drawing area along ``y``, in either order.
        border : bool
            Whether the rectangles of the collection are drawn with their
            border.
        pixel_size : tuple[float, float]
            Width and height of a pixel, in world units.

        Returns
        -------
        tuple[tuple[float, float], tuple[float, float]] or None
            The two opposite vertices of the intersection, first the one with
            the smallest coordinates and then the one with the largest, or
            ``None`` if the intersection has no area.

        Examples
        --------
        >>> Figure._clip_rectangle((-1.0, -1.0), (0.5, 2.0), (0.0, 1.0),
        ...                        (0.0, 1.0), True, (0.1, 0.1))
        ((0.0, 0.0), (0.5, 1.0))
        >>> Figure._clip_rectangle((-1.0, -1.0), (0.5, 2.0), (0.0, 1.0),
        ...                        (0.0, 1.0), False, (0.1, 0.1))
        ((-0.1, -0.1), (0.5, 1.1))
        """

        # In tal modo si adatta anche con l'inversione degli assi
        xlim_min, xlim_max = min(xlim), max(xlim)
        ylim_min, ylim_max = min(ylim), max(ylim)

        if not border:
            # Estendo l'intervallo xlim e ylim di ampiezza pari
            # all'ampiezza di un pixel (rispetto coordinate world)
            # per ciascun estremo, quindi ricalcolo le nuove coordinate world
            # degli estremi degli intervalli.
            xlim_min -= pixel_size[0]
            xlim_max += pixel_size[0]
            ylim_min -= pixel_size[1]
            ylim_max += pixel_size[1]

        x_min = max(min(p1[0], p2[0]), xlim_min)
        x_max = min(max(p1[0], p2[0]), xlim_max)

        y_min = max(min(p1[1], p2[1]), ylim_min)
        y_max = min(max(p1[1], p2[1]), ylim_max)

        # [x_rect_min, x_rect_max] ∩ [xlim_min, xlim_max] = ∅  ∨
        # [y_rect_min, y_rect_max] ∩ [ylim_min, ylim_max] = ∅
        if x_min >= x_max or y_min >= y_max:
            return None

        # [x_rect_min, x_rect_max] ∩ [xlim_min, xlim_max]
        # [y_rect_min, y_rect_max] ∩ [ylim_min, ylim_max]
        return ((x_min, y_min), (x_max, y_max))

    def _clear(self) -> None:
        """Clear the terminal screen and its scrollback buffer.

        The cursor is moved to the top left corner beforehand and stays there.
        """

        #     \033[H → porta il cursore alla posizione home (1, 1)
        #     \033ESC[2J  → cancella lo schermo
        #     \033ESC[3J  → cancella lo scrollback
        sys.stdout.write("\033[H\033[2J\033[3J")
        sys.stdout.flush()

    @staticmethod
    def _check_terminal_size(required_columns: int) -> None:
        """Check that the terminal is wide enough for a figure.

        Parameters
        ----------
        required_columns : int
            Number of columns occupied by the pixels of the canvas.

        Raises
        ------
        TerminalSizeError
            If the terminal does not have more than five columns in addition to
            ``required_columns``.

        Notes
        -----
        Only the columns are checked: while a figure is on the screen, a
        terminal that is too short just scrolls, whereas one that is too narrow
        wraps the rows of the canvas and distorts the image. The lines are
        checked when the figure is drawn.
        """

        terminal_columns = shutil.get_terminal_size()[0]

        if (required_columns + 5 >= terminal_columns):
            raise TerminalSizeError(
                f"Terminal too small: "
                f"available {terminal_columns} columns, "
                f"required min {required_columns + 6} columns.")

    def _check_canvas_fits(self, dpi: int) -> None:
        """Check that a canvas of a given resolution can fit the terminal.

        The canvas is not created. The columns that it will occupy are not
        known before it exists, so they are estimated with the minimal
        ``pixel_unit``: the check fails only if the canvas would not fit in any
        case, and a canvas that cannot fit is never allocated.

        Parameters
        ----------
        dpi : int
            Resolution that the canvas would have.

        Raises
        ------
        TerminalSizeError
            If the terminal is too small for the canvas, as described in the
            notes of the class.
        """

        # Sia d = dpi: width = floor(figsize_x * d) e
        # height = floor(figsize_y * d) dipendono dal solo d (v. _set_canvas).
        # Per ogni Canvas, pixel_unit è di 2, 3, 4 o 5 caratteri: assumendo
        # il minimo (2), required_columns è un minorante di quello richiesto
        # dopo l'allocazione. Se il controllo fallisce qui, fallirebbe anche
        # dopo: non si scarta mai ciò che il controllo successivo
        # accetterebbe, e non si alloca Canvas inutilmente.
        required_columns = floor(self._figsize[0] * dpi) * 2
        required_lines = floor(self._figsize[1] * dpi)

        terminal_columns, terminal_lines = shutil.get_terminal_size()
        if (required_columns + 5 >= terminal_columns
                or required_lines + 5 >= terminal_lines):
            raise TerminalSizeError(
                f"Terminal too small: "
                f"available {terminal_columns}x{terminal_lines}, "
                f"required min {required_columns + 6}x{required_lines + 6}.")

    # ------------------------------------------------------------------------
    # 1.0 Derivazione di scale_min
    #
    # Siano x_0, x_1 due coordinate distinte nel sistema world e
    #
    #     d_w = |x_1 - x_0|
    #
    # la loro distanza.
    #
    # La trasformazione associa a ogni coordinata world x una coordinata
    # continua X(x) sul Canvas:
    #
    #     x ∈ R  ->  X(x) ∈ R
    #
    # Il Canvas viene successivamente discretizzato in pixel. A ogni
    # coordinata continua X(x) corrisponde il pixel di indice
    #
    #     i_x = floor(X(x)),    i_x ∈ Z
    #
    # rappresentato dall'intervallo continuo
    #
    #     I_i_x = [i_x, i_x + 1).
    #
    # Consideriamo inizialmente coordinate world intere, per le quali
    # la minima distanza non nulla è
    #
    #     d_w_min = |x_1 - x_0| = 1.
    #
    # Poiché x_0 != x_1, l'intervallo aperto compreso tra i due estremi
    # è non vuoto:
    #
    #     (x_0, x_1) != ∅.
    #
    # La discretizzazione deve preservare non soltanto la distinzione
    # tra x_0 e x_1, ma anche l'esistenza di punti interni distinti
    # da entrambi gli estremi.
    #
    # Se i_0 e i_1 sono gli indici dei pixel corrispondenti agli
    # estremi, deve quindi esistere almeno un indice i ∈ Z tale che
    #
    #     i_0 < i < i_1
    #
    # assumendo, senza perdita di generalità, i_0 < i_1.
    #
    # Per i_0, i_1 ∈ Z tale indice esiste se e solo se
    #
    #     i_1 - i_0 >= 2.
    #
    # Con aspect="equal", la trasformazione lungo l'asse x è
    #
    #     X(x) = width / 2 + (x - center_x) * scale * direction_x,
    #
    # dove direction_x vale 1 se xmax > xmin e -1 se xmax < xmin.
    # Poiché |direction_x| = 1, per
    #
    #     d_w_min = |x_1 - x_0| = 1
    #
    # si ha:
    #
    #     d_c_min = |X(x_1) - X(x_0)|
    #             = |x_1 - x_0| * scale * |direction_x|
    #             = |x_1 - x_0| * scale
    #             = scale.
    #
    # Assumendo X(x_1) > X(x_0):
    #
    #     X(x_1) = X(x_0) + scale.
    #
    # Poiché scale ∈ N e
    #
    #     floor(a + n) = floor(a) + n,    a ∈ R, n ∈ N,
    #
    # segue
    #
    #     i_1 = floor(X(x_1))
    #         = floor(X(x_0) + scale)
    #         = floor(X(x_0)) + scale
    #         = i_0 + scale.
    #
    # Pertanto
    #
    #     |i_1 - i_0| = scale.
    #
    # Quindi la condizione necessaria a preservare almeno un pixel
    # corrispondente all'intervallo world (x_0, x_1) è
    #
    #     scale >= 2,
    #
    # da cui
    #
    #     scale_min = 2.          (1)
    #
    #
    #
    # 1.1 Derivazione del DPI minimo
    #
    # Le dimensioni del Canvas sono definite da
    #
    #     width  = floor(figsize_x * dpi)
    #     height = floor(figsize_y * dpi).
    #
    # Per definizione di floor:
    #
    #     floor(z) <= z < floor(z) + 1.
    #
    # Pertanto:
    #
    #     width <= figsize_x * dpi < width + 1.
    #
    # Con aspect="equal", si ha
    #
    #     scale_x = width  / |xmax - xmin|
    #     scale_y = height / |ymax - ymin|
    #
    #     scale = floor(min(scale_x, scale_y)).
    #
    # Sostituendo width e height con le rispettive definizioni:
    #
    #     scale = floor(min(floor(figsize_x * dpi) / |xmax - xmin|,
    #                       floor(figsize_y * dpi) / |ymax - ymin|)).
    #
    # Sia scale_min il minimo fattore di scala intero ammissibile,
    # ricavato in (1). Deve valere:
    #
    #     scale >= scale_min.
    #
    # Per n ∈ Z:
    #
    #     floor(z) >= n  <=>  z >= n.         (2)
    #
    # Poiché scale_min ∈ N:
    #
    #     min(floor(figsize_x * dpi) / |xmax - xmin|,
    #         floor(figsize_y * dpi) / |ymax - ymin|) >= scale_min.
    #
    # Per definizione di minimo:
    #
    #     min(a, b) >= c  <=>  a >= c ∧ b >= c.
    #
    # Ne deriva che:
    #
    #     floor(figsize_x * dpi) / |xmax - xmin| >= scale_min ∧
    #     floor(figsize_y * dpi) / |ymax - ymin| >= scale_min.
    #
    # Considerando il solo asse x e poiché xmin != xmax:
    #
    #     |xmax - xmin| > 0,
    #
    # si ha:
    #
    #     floor(figsize_x * dpi) >= scale_min * |xmax - xmin|.
    #
    # Il membro sinistro è intero.
    # Per n ∈ Z:
    #
    #     n >= z  <=>  n >= ceil(z).            (3)
    #
    # Pertanto:
    #
    #     floor(figsize_x * dpi) >= ceil(scale_min * |xmax - xmin|).
    #
    # Si definisce quindi:
    #
    #     min_width = ceil(scale_min * |xmax - xmin|).
    #
    # ottenendo:
    #
    #     floor(figsize_x * dpi) >= min_width.
    #
    # Poiché min_width ∈ N e (2) segue:
    #
    #     figsize_x * dpi >= min_width.
    #
    # Poiché figsize_x > 0:
    #
    #     dpi >= min_width / figsize_x.
    #
    # Il DPI deve essere intero, quindi per la (3):
    #
    #     dpi >= ceil(min_width / figsize_x).
    #
    # Il minimo DPI che soddisfa la condizione sull'asse x è quindi:
    #
    #     dpi_x = ceil(min_width / figsize_x).
    #
    # Analogamente, per l'asse y:
    #
    #     min_height = ceil(scale_min * |ymax - ymin|)
    #
    #     dpi_y = ceil(min_height / figsize_y).
    #
    # Poiché devono essere soddisfatte entrambe le condizioni:
    #
    #     dpi >= dpi_x
    #     dpi >= dpi_y.
    #
    # Per definizione di massimo:
    #
    #     z >= a ∧ z >= b  <=>  z >= max(a, b).
    #
    # Ne consegue che:
    #
    #     dpi >= max(dpi_x, dpi_y).
    #
    # Il minimo valore che soddisfa contemporaneamente entrambe
    # le condizioni è quindi:
    #
    #     dpi_min = max(dpi_x, dpi_y).              c.v.d.
    #
    # ------------------------------------------------------------------------
    # Nota: con aspect="auto", lungo l'asse x si ha
    #
    #     X(x) = (x - xmin) / (xmax - xmin) * width.
    #
    # Pertanto, per due coordinate world x_0, x_1:
    #
    #     |X(x_1) - X(x_0)| = |x_1 - x_0| * width / |xmax - xmin|.
    #
    # Definendo
    #
    #     scale_x = width / |xmax - xmin|,
    #
    # si ottiene:
    #
    #     |X(x_1) - X(x_0)| = |x_1 - x_0| * scale_x.
    #
    # Analogamente, lungo l'asse y:
    #
    #     scale_y = height / |ymax - ymin|.
    #
    # Applicando separatamente ai due assi la (1), si ottiene:
    #
    #     scale_x >= 2
    #     scale_y >= 2.
    #
    # Da queste due condizioni la derivazione in (1.1) procede
    # analogamente al caso aspect="equal", conducendo allo stesso dpi_min.
