# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Axes: the region of a figure where collections are drawn.

The collections are given in *world* coordinates, which the ``Axes`` maps to
the canvas coordinates.
"""

from math import floor
from ._point import Point
from .collection import Collection, IntGeometry, FloatGeometry
from .graphics_exceptions import (GraphicsTypeError, GraphicsValueError,
                                  GraphicsRestrictValueError)


try:
    from graphics_utils.presets import Padding

    _RESTRICT_AVAILABLE = True
except ImportError:
    _RESTRICT_AVAILABLE = False


CollectionType = Collection[IntGeometry] | Collection[FloatGeometry]


class Axes:
    """Region of a figure where collections are drawn.

    The ``Axes`` holds the collections, in drawing order, and the limits of the
    drawing area, which the caller gives in world coordinates. A ``Figure`` may
    have several ``Axes``, each of which maps its drawing area inside the whole
    canvas.

    The limits ``xlim`` and ``ylim`` are both ``(0.0, 1.0)`` at the beginning,
    and the aspect is ``"auto"``.

    Attributes
    ----------
    collections : list[Collection]
        The collections, in the order in which they are drawn.
    xlim : tuple[float, float]
        Limits ``(xmin, xmax)`` of the drawing area along ``x``, in world
        coordinates.
    ylim : tuple[float, float]
        Limits ``(ymin, ymax)`` of the drawing area along ``y``, in world
        coordinates.

    Notes
    -----
    In the drawing, ``x`` increases towards the right if ``xmin`` is less than
    ``xmax``, and towards the left otherwise: the axis is then inverted.
    Likewise ``y`` increases upwards if ``ymin`` is less than ``ymax``, and
    downwards otherwise.

    With the aspect ``"auto"`` the drawing area fills the whole canvas along
    both axes, so an increment of one unit in ``x`` and an increment of one
    unit in ``y`` may correspond to different numbers of pixels, and then the
    drawing is stretched along one axis with respect to the other.

    With the aspect ``"equal"`` an increment of one unit corresponds to the
    same whole number of pixels along both axes. That number is the largest for
    which the drawing area fits in the canvas along both axes, so it is set by
    the axis that leaves less room. Along the other axis the drawing area does
    not fill the canvas, and the remaining space is split into two equal
    margins, one on each side, so that the drawing is centred.

    Examples
    --------
    >>> from graphics import Axes
    >>> ax = Axes()
    >>> ax.set_xlim(0, 10)
    >>> ax.set_ylim(10, 0)
    >>> ax.set_xlim_padding(1, 1)
    >>> ax.xlim
    (-1, 11)
    >>> ax.set_ylim_padding(0.5, 0.5)
    >>> ax.ylim
    (10.5, -0.5)
    """

    def __init__(self) -> None:
        """Initialise the instance; see the class documentation."""

        self._collections: list[CollectionType] = []
        self._xlim: tuple[float, float] = (0.0, 1.0)
        self._ylim: tuple[float, float] = (0.0, 1.0)
        self._aspect = "auto"

    @property
    def collections(self) -> list[CollectionType]:
        """The collections of the axes, in drawing order.

        The list itself is returned, not a copy.
        """

        return self._collections

    @property
    def xlim(self) -> tuple[float, float]:
        """Limits ``(xmin, xmax)`` of the drawing area along ``x``."""

        return self._xlim

    @property
    def ylim(self) -> tuple[float, float]:
        """Limits ``(ymin, ymax)`` of the drawing area along ``y``."""

        return self._ylim

    def add_collection(self, collection: CollectionType) -> None:
        """Add a collection to the axes.

        The collection is drawn after the ones already present, so it covers
        them where they overlap.

        Parameters
        ----------
        collection : Collection
            The collection to add.

        Raises
        ------
        GraphicsTypeError
            If ``collection`` is not an instance of ``Collection``.
        """

        if not isinstance(collection, Collection):
            raise GraphicsTypeError("Collection must be an instance "
                                    "of Collection.")

        self._collections.append(collection)

    def set_xlim(self, xmin: float, xmax: float) -> None:
        """Set the limits of the drawing area along ``x``.

        Parameters
        ----------
        xmin : float
            World ``x`` coordinate of the left limit of the drawing area.
        xmax : float
            World ``x`` coordinate of the right limit of the drawing area. It
            may be less than ``xmin``, which inverts the axis.

        Raises
        ------
        GraphicsTypeError
            If ``xmin`` or ``xmax`` is neither an ``int`` nor a ``float``.
        GraphicsValueError
            If ``xmin`` and ``xmax`` are equal.
        """

        def f(x: object) -> bool:
            return type(x) in (int, float)

        if not (f(xmin) and f(xmax)):
            raise GraphicsTypeError("Xmin and xmax must be "
                                    "integers or floats.")

        if xmin == xmax:
            raise GraphicsValueError("X limits cannot be equal.")

        self._xlim = (xmin, xmax)

    def set_ylim(self, ymin: float, ymax: float) -> None:
        """Set the limits of the drawing area along ``y``.

        Parameters
        ----------
        ymin : float
            World ``y`` coordinate of the bottom limit of the drawing area.
        ymax : float
            World ``y`` coordinate of the top limit of the drawing area. It
            may be less than ``ymin``, which inverts the axis.

        Raises
        ------
        GraphicsTypeError
            If ``ymin`` or ``ymax`` is neither an ``int`` nor a ``float``.
        GraphicsValueError
            If ``ymin`` and ``ymax`` are equal.
        """

        def f(x: object) -> bool:
            return type(x) in (int, float)

        if not (f(ymin) and f(ymax)):
            raise GraphicsTypeError("Ymin and ymax must be "
                                    "integers or floats.")

        if ymin == ymax:
            raise GraphicsValueError("Y limits cannot be equal.")

        self._ylim = (ymin, ymax)

    @staticmethod
    def _set_restrict(restrict: bool) -> None:
        """Validate the flag that requests the restrict mode of a padding.

        Parameters
        ----------
        restrict : bool
            The flag.

        Raises
        ------
        GraphicsTypeError
            If ``restrict`` is not a ``bool``.
        GraphicsRestrictValueError
            If ``restrict`` is ``True`` and ``graphics_utils`` is not
            installed.
        """

        if not isinstance(restrict, bool):
            raise GraphicsTypeError("Restrict must be a boolean.")

        if restrict and not _RESTRICT_AVAILABLE:
            raise GraphicsRestrictValueError(
                "Restrict mode requires the optional graphics_utils package.")

    def set_xlim_padding(self, padding_left: float,
                         padding_right: float,
                         restrict: bool = False) -> None:
        """Widen the limits along ``x`` by a padding on each side.

        The left limit is moved outwards by ``padding_left`` and the right
        limit by ``padding_right``, also when the axis is inverted.

        Parameters
        ----------
        padding_left : float
            Amount by which the left limit is moved outwards, in world units. A
            negative value moves it inwards.
        padding_right : float
            Amount by which the right limit is moved outwards, in world units.
            A negative value moves it inwards.
        restrict : bool, default False
            If ``True``, both values must belong to
            ``graphics_utils.presets.Padding``.

        Raises
        ------
        GraphicsTypeError
            If a padding is neither an ``int`` nor a ``float``.
        GraphicsRestrictValueError
            If ``restrict`` is ``True`` and a padding does not belong to
            ``graphics_utils.presets.Padding``.

        See Also
        --------
        _set_restrict :
            Raises ``GraphicsTypeError`` if ``restrict`` is not a ``bool``,
            and ``GraphicsRestrictValueError`` if ``restrict`` is ``True``
            and ``graphics_utils`` is not installed.
        set_xlim :
            Raises ``GraphicsValueError`` if the new limits are equal, which
            happens only with negative paddings.
        """

        def f(x: object) -> bool:
            return type(x) in (int, float)

        Axes._set_restrict(restrict)

        if not (f(padding_left) and f(padding_right)):
            raise GraphicsTypeError("Left and right padding must be "
                                    "integers or floats.")

        if restrict and (padding_left not in (
                member.value for member in Padding)
                or padding_right not in (member.value for member in Padding)):
            raise GraphicsRestrictValueError("Left and right padding must "
                                             "belong to the restricted "
                                             "dataset.")
        xmin, xmax = self._xlim

        if xmin < xmax:
            self.set_xlim(xmin - padding_left, xmax + padding_right)
        else:
            self.set_xlim(xmin + padding_left, xmax - padding_right)

    def set_ylim_padding(self, padding_bottom: float,
                         padding_top: float,
                         restrict: bool = False) -> None:
        """Widen the limits along ``y`` by a padding on each side.

        The bottom limit is moved outwards by ``padding_bottom`` and the top
        limit by ``padding_top``, also when the axis is inverted.

        Parameters
        ----------
        padding_bottom : float
            Amount by which the bottom limit is moved outwards, in world units.
            A negative value moves it inwards.
        padding_top : float
            Amount by which the top limit is moved outwards, in world units. A
            negative value moves it inwards.
        restrict : bool, default False
            If ``True``, both values must belong to
            ``graphics_utils.presets.Padding``.

        Raises
        ------
        GraphicsTypeError
            If a padding is neither an ``int`` nor a ``float``.
        GraphicsRestrictValueError
            If ``restrict`` is ``True`` and a padding does not belong to
            ``graphics_utils.presets.Padding``.

        See Also
        --------
        _set_restrict :
            Raises ``GraphicsTypeError`` if ``restrict`` is not a ``bool``,
            and ``GraphicsRestrictValueError`` if ``restrict`` is ``True``
            and ``graphics_utils`` is not installed.
        set_ylim :
            Raises ``GraphicsValueError`` if the new limits are equal, which
            happens only with negative paddings.
        """

        def f(x: object) -> bool:
            return type(x) in (int, float)

        Axes._set_restrict(restrict)

        if not (f(padding_bottom) and f(padding_top)):
            raise GraphicsTypeError("Bottom and top padding must be "
                                    "integers or floats.")

        if restrict and (padding_bottom not in (
                member.value for member in Padding)
                or padding_top not in (member.value for member in Padding)):
            raise GraphicsRestrictValueError("Bottom and top padding must "
                                             "belong to the restricted "
                                             "dataset.")
        ymin, ymax = self._ylim

        if ymin < ymax:
            self.set_ylim(ymin - padding_bottom, ymax + padding_top)
        else:
            self.set_ylim(ymin + padding_bottom, ymax - padding_top)

    def set_aspect(self, aspect: str) -> None:
        """Set the aspect of the axes.

        Parameters
        ----------
        aspect : {"auto", "equal"}
            With ``"auto"`` the drawing area fills the whole canvas along both
            axes, so an increment of one unit in ``x`` and one in ``y`` may
            correspond to different numbers of pixels. With ``"equal"`` they
            correspond to the same whole number of pixels, so along one axis
            the drawing area may not fill the canvas, and is centred between
            two margins. See the class documentation.

        Raises
        ------
        GraphicsTypeError
            If ``aspect`` is not a ``str``.
        GraphicsValueError
            If ``aspect`` is neither ``"auto"`` nor ``"equal"``.
        """

        if not isinstance(aspect, str):
            raise GraphicsTypeError("Aspect must be a string.")

        if aspect not in ("auto", "equal"):
            raise GraphicsValueError("Aspect must be 'auto' or 'equal'.")

        self._aspect = aspect

    def _transform(self, x: float, y: float, width: int, height: int) -> Point:
        """Map a point from world coordinates to canvas coordinates.

        The point is the same: only the coordinates that describe it change. In
        the result ``y`` increases downwards, as the row indices of the canvas,
        whereas in world coordinates it increases upwards, unless ``ylim`` is
        inverted.

        This transformation, T, depends on the limits and on the aspect (see
        the class documentation). The drawing area is mapped inside the canvas:
        the points within the limits have canvas coordinates between 0 and
        ``width`` along ``x`` and between 0 and ``height`` along ``y``.

        Parameters
        ----------
        x : float
            World ``x`` coordinate of the point.
        y : float
            World ``y`` coordinate of the point.
        width : int
            Largest ``x`` coordinate of the canvas.
        height : int
            Largest ``y`` coordinate of the canvas.

        Returns
        -------
        Point
            The point in canvas coordinates, T(x, y).

        Notes
        -----
        The derivation of the transformation with the aspect ``"equal"`` is
        given in the comments of the source code.

        Examples
        --------
        >>> ax = Axes()
        >>> ax.set_xlim(0, 4)
        >>> ax.set_ylim(0, 2)
        >>> ax._transform(1, 1, 8, 4)
        Point(x=2.0, y=2.0)
        """

        xmin, xmax = self.xlim
        ymin, ymax = self.ylim

        if self._aspect == "equal":

            #  L'uso del valore assoluto rende l'ampiezza indipendente
            #  dall'orientamento dell'asse: invertire i limiti modifica
            #  il verso della trasformazione, ma non l'estensione
            #  dell'intervallo.
            scale_x = width / abs(xmax - xmin)
            scale_y = height / abs(ymax - ymin)
            scale = floor(min(scale_x, scale_y))

            direction_x = 1 if xmax > xmin else -1
            direction_y = 1 if ymax > ymin else -1

            # A possible explicit implementation of aspect="equal"
            # in Python is:
            #
            #     delta_x = (x - xmin) / (xmax - xmin)          (1)
            #     delta_y = (ymax - y) / (ymax - ymin)
            #
            #     old_width = width                             (2)
            #     old_height = height
            #
            #     width = abs(xmax - xmin) * scale              (3)
            #     height = abs(ymax - ymin) * scale
            #
            #     offset_x = (old_width - width) / 2            (4)
            #     offset_y = (old_height - height) / 2
            #
            #     x = offset_x + delta_x * width                (5)
            #     y = offset_y + delta_y * height
            #
            # --
            # An algebraically equivalent implementation avoids unnecessary
            # intermediate computations and their associated numerical errors.
            # The equivalence is demonstrated below:
            #
            #     but (5), (4) =>
            #
            #     x = (old_width - width) / 2 + delta_x * width, (3) =>
            #
            #     x = (old_width - |xmax - xmin| * scale) / 2 +
            #           delta_x * |xmax - xmin| * scale,         (1) =>
            #
            #     x = (old_width - |xmax - xmin| * scale) / 2 +
            #         (x - xmin) / (xmax - xmin) * |xmax - xmin| * scale
            #
            # Since:
            #
            #     xmax - xmin = |xmax - xmin| * direction_x
            #
            # and direction_x ∈ {-1, 1} =>
            #
            #     1 / direction_x = direction_x.
            #
            # Therefore:
            #
            #     x = old_width / 2 -
            #         (xmax - xmin) * direction_x * scale / 2 +
            #         (x - xmin) * direction_x * scale
            #
            #       = old_width / 2 +
            #         (x - xmin - (xmax - xmin) / 2) * direction_x * scale
            #
            #       = old_width / 2 +
            #         (2x - xmin - xmax) / 2 * direction_x * scale
            #
            #       = old_width / 2 +
            #         (x - (xmin + xmax) / 2) * direction_x * scale
            #
            #       = old_width / 2 + (x - center_x) * direction_x * scale  =>
            #
            #     x = width / 2 + (x - center_x) * scale    with
            #
            #     center_x = (xmin + xmax) / 2.
            #
            # Similarly for y it follows that:
            center_x = (xmin + xmax) / 2
            center_y = (ymin + ymax) / 2

            x = width / 2 + (x - center_x) * scale * direction_x
            y = height / 2 - (y - center_y) * scale * direction_y

        else:
            # dove si trova percentualmente x su xlim
            # dove si trova percentualmente y su ylim
            delta_x = (x - xmin) / (xmax - xmin)
            delta_y = (ymax - y) / (ymax - ymin)

            # coordinate di un punto del grafico all'interno della figura
            x = delta_x * width
            y = delta_y * height

        return Point(x, y)

    # Dato:
    #
    #   X(x1) = X(x0) + scale,  con x1 = x0 + 1,
    #
    # si ha:
    #
    #   Δx = 1  =>  ΔX = scale,
    #
    # da cui, per proporzionalità:
    #
    #   ΔX / Δx = scale / 1.                         (1)
    #
    # Dalla (1):
    #
    #   ΔX * 1 = scale * Δx  =>
    #   ΔX = scale * Δx.                             (2)
    #
    # Per determinare la dimensione world Δx corrispondente a un pixel,
    # si pone:
    #
    #   ΔX = 1  (1 pixel).
    #
    # Sostituendo nella (2):
    #
    #   1 = scale * Δx  =>
    #   Δx = 1 / scale.
    def _pixel_size(self, width: int, height: int) -> tuple[float, float]:
        """Return the world increments that correspond to one pixel.

        Parameters
        ----------
        width : int
            Largest ``x`` coordinate of the canvas. It is a positive value.
        height : int
            Largest ``y`` coordinate of the canvas. It is a positive value.

        Returns
        -------
        tuple[float, float]
            The increments of the world ``x`` and ``y`` coordinates that
            correspond to one pixel.

        Notes
        -----
        The derivation with the aspect ``"equal"`` is given in the comments of
        the source code.
        """

        xmin, xmax = self.xlim
        ymin, ymax = self.ylim

        if self._aspect == "equal":
            scale = floor(min(width / abs(xmax - xmin),
                              height / abs(ymax - ymin)))
            return (1 / scale, 1 / scale)

        # _get_min_dpi() guarantees positive canvas dimensions.
        return (abs(xmax - xmin) / width,
                abs(ymax - ymin) / height)
