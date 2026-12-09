# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Collection: groups of segments or of rectangles that share a colour.

``LineCollection`` groups segments and ``RectangleCollection`` groups
rectangles: an ``Axes`` holds them in its drawing area, and a ``Figure``
implements that drawing area in its canvas. Each segment or rectangle is
a geometry, a pair of coordinate pairs ``((x1, y1), (x2, y2))`` in world
coordinates: the two extremes of a segment, or two opposite vertices of
a rectangle. ``IntGeometry`` and ``FloatGeometry`` are the type aliases
of a geometry whose coordinates are all ``int`` or all ``float``,
respectively. The coordinates of a collection must all have the same
type, which can be stated in advance by subscripting the class, as in
``LineCollection[IntGeometry]``.
"""

from abc import ABC, abstractmethod, update_abstractmethods
from typing import TypeVar, Generic, TYPE_CHECKING, Any
from types import GenericAlias
from collections.abc import Callable
from .graphics_exceptions import (GraphicsTypeError, GraphicsValueError,
                                  GraphicsRestrictValueError)


try:
    from graphics_utils.presets import StrokeWidth, Color, Size

    _RESTRICT_AVAILABLE = True
except ImportError:
    _RESTRICT_AVAILABLE = False


IntCoordinates = tuple[int, int]
FloatCoordinates = tuple[float, float]

# Additional geometry type aliases can be defined for more specific
# combinations of int and float coordinates.
IntGeometry = tuple[IntCoordinates, IntCoordinates]
FloatGeometry = tuple[FloatCoordinates, FloatCoordinates]

TGeometry = TypeVar("TGeometry", bound=FloatGeometry)
TClass = TypeVar("TClass", bound=type)


def _geometry_setter(name: str) -> Callable[[TClass], TClass]:
    """Return a decorator that sets the implementation of ``_set_geometry``.

    The decorated class gains the internal method ``_set_geometry``, an alias
    of its method called ``name``, and its set of abstract methods is then
    updated. Since the alias implements the abstract method
    ``Collection._set_geometry``, the class is no longer abstract and can be
    instantiated.

    Parameters
    ----------
    name : str
        Name of the method of the decorated class that implements
        ``_set_geometry``.

    Returns
    -------
    Callable[[TClass], TClass]
        The class decorator, which modifies the class in place and returns it.
    """

    def decorator(cls: TClass) -> TClass:

        setattr(cls, "_set_geometry", getattr(cls, name))
        update_abstractmethods(cls)

        return cls

    return decorator


class _GeometryAlias(GenericAlias):
    """Collection class subscripted with a geometry type.

    For example ``LineCollection[IntGeometry]`` or
    ``RectangleCollection[FloatGeometry]``. Calling it, as in
    ``LineCollection[IntGeometry](segments)``, builds the collection as the
    class would if it were not parameterized and then checks that the type of
    the coordinates agrees with the type argument. Nothing is checked if it is
    only used as a type annotation. If the collection holds no coordinates yet,
    the type argument fixes the type that the coordinates added later must
    have.
    """

    # ridefinizione da GenericAlias: classe pubblica implementata in C
    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        """Build the collection and check the type of its coordinates.

        Parameters
        ----------
        *args : Any
            Positional arguments passed to the constructor of the subclass of
            ``Collection`` that is instantiated.
        **kwargs : Any
            Keyword arguments passed to the constructor of the subclass of
            ``Collection`` that is instantiated.

        Returns
        -------
        Collection
            An instance of the subclass of ``Collection`` that was subscripted,
            for example ``LineCollection``.

        Raises
        ------
        GraphicsTypeError
            If the type argument is neither ``IntGeometry`` nor
            ``FloatGeometry``, or if the coordinates of the collection are not
            of the type that the type argument states.

        Notes
        -----
        The exceptions raised by the constructor of the class that is
        instantiated are propagated.
        """

        geometry_type = self.__args__[0]
        if geometry_type not in (IntGeometry, FloatGeometry):
            raise GraphicsTypeError("Invalid geometry type.")

        instance: Collection[Any] = getattr(super(), "__call__")(*args,
                                                                 **kwargs)
        coordinate_type = instance._coordinate_type

        if coordinate_type is not None:
            if geometry_type == IntGeometry and coordinate_type is not int:
                raise GraphicsTypeError("Geometry coordinates must be int.")

            if geometry_type == FloatGeometry and coordinate_type is not float:
                raise GraphicsTypeError("Geometry coordinates must be float.")
        else:
            instance._coordinate_type = (int if geometry_type == IntGeometry
                                         else float)

        return instance


class Collection(ABC, Generic[TGeometry]):
    """Base class of the collections of geometries.

    It manages the colour that its geometries share, the restrict mode and the
    type of their coordinates. The class is abstract and cannot be
    instantiated: the concrete subclasses are ``LineCollection`` and
    ``RectangleCollection``, which add the geometries and the parameter that
    simulates their thickness or their size.

    Parameters
    ----------
    color : tuple[int, int, int], default (255, 255, 255)
        Colour of the collection, as the RGB channels, each in the range
        [0, 255].
    restrict : tuple[bool, bool], default (False, False)
        Flags of the restrict mode. If the first is ``True``, the parameter
        that a subclass defines for the thickness or the size of its geometries
        must be a value of the corresponding preset of
        ``graphics_utils.presets``. If the second is ``True``, ``color`` must
        be a value of ``graphics_utils.presets.Color``.

    Attributes
    ----------
    color : tuple[int, int, int]
        Colour of the collection.

    Raises
    ------
    GraphicsTypeError
        If ``color`` or ``restrict`` has an invalid type. The channels of
        ``color`` are checked by their exact type, so a ``bool`` is rejected
        where an ``int`` is required.
    GraphicsValueError
        If a channel of ``color`` is outside [0, 255].
    GraphicsRestrictValueError
        If ``color`` does not satisfy the restrict mode, or if a flag of
        ``restrict`` is ``True`` and ``graphics_utils`` is not installed.

    Notes
    -----
    The coordinates of the geometries of a collection all have the same type,
    ``int`` or ``float``. The type is fixed by the first coordinates that the
    collection stores, and it never changes afterwards, even if the collection
    is emptied. If the class is subscripted, the subscript must agree with the
    type of the coordinates passed to the constructor; if none are passed, the
    subscript fixes the type before the collection stores any.

    The restrict mode is passed to the constructor and cannot be changed
    afterwards: it applies to the colour and to the parameter that simulates
    the thickness or the size, also when they are set later.

    If an invalid argument makes a method raise an exception, the collection
    is left unchanged.
    """

    def __init__(self,
                 color: tuple[int, int, int] = (255, 255, 255),
                 restrict: tuple[bool, bool] = (False, False)) -> None:
        """Initialise the instance; see the class documentation."""

        self._set_restrict(restrict)
        self.set_color(color)
        self._coordinate_type: type | None = None

    @property
    def color(self) -> tuple[int, int, int]:
        """Colour of the collection, as the RGB channels."""

        return self._color

    # ridefinizione da Generic
    @classmethod
    def __class_getitem__(cls, geometry_type: object) -> GenericAlias:
        """Return the class subscripted with a geometry type.

        Parameters
        ----------
        geometry_type : object
            The type argument: the type alias of the geometry, ``IntGeometry``
            or ``FloatGeometry``. It is validated when the subscripted class is
            called, not here: a subscripted class that is only used as a type
            annotation is never validated.

        Returns
        -------
        GenericAlias
            The subscripted class. Calling it builds an instance of the class
            that was subscripted and checks that the type of its coordinates
            agrees with the type argument.

        Examples
        --------
        >>> from graphics import FloatGeometry, LineCollection
        >>> LineCollection[FloatGeometry]([((0.0, 0.0), (3.5, 0.0))]).segments
        [((0.0, 0.0), (3.5, 0.0))]
        """

        # For example:
        # alias: _GeometryAlias = LineCollection[IntGeometry]
        # alias.__origin__     # LineCollection
        # alias.__args__[0]    # (IntGeometry,)
        return _GeometryAlias(cls, geometry_type)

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

    def set_color(self, color: tuple[int, int, int]) -> None:
        """Set the colour of the collection.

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

        self._color = color

    @abstractmethod
    def _set_geometry(self, geometry: list[TGeometry], /, msg: str) -> None:
        """Check a list of geometries and the type of its coordinates.

        The list may be empty. The coordinates must be all ``int`` or all
        ``float``, of the type of the collection if it has one; numbers are
        checked by their exact type, so a ``bool`` is rejected. If the
        collection has no coordinate type yet, the type of the coordinates of a
        valid list becomes the type of the collection.

        The method is abstract: every subclass implements it with its public
        setter, which calls this one and then stores the list.

        Parameters
        ----------
        geometry : list[TGeometry]
            The geometries to check.
        msg : str
            Text that begins the error message, for example ``"Segments"``.

        Raises
        ------
        GraphicsTypeError
            If ``geometry`` is not a list of geometries whose coordinates all
            have the type described above.

        Notes
        -----
        If ``geometry`` is not valid, the collection is left unchanged: in
        particular, its coordinate type is not modified.
        """

        def f(k: object) -> bool:
            return isinstance(k, tuple) and len(k) == 2

        coordinate_type = self._coordinate_type

        def check_type(x: object) -> bool:
            nonlocal coordinate_type

            if type(x) not in (int, float):
                return False

            if coordinate_type is None:
                coordinate_type = type(x)

            return type(x) is coordinate_type

        # geometry può essere una lista vuota
        if not (isinstance(geometry, list) and all(
                map(lambda p: f(p) and all(map(lambda xy: f(xy) and all(
                    map(check_type, xy)), p)), geometry))):

            raise GraphicsTypeError(f"{msg} must be a list of segments "
                                    "defined by two coordinate pairs, with "
                                    "all coordinate values having the same "
                                    "type (int or float).")

        self._coordinate_type = coordinate_type


@_geometry_setter("set_segments")
class LineCollection(Collection[TGeometry]):
    """Collection of segments.

    The segments share the colour and the ``linewidths`` of the collection.

    Parameters
    ----------
    segments : list[TGeometry]
        The segments, each a pair of extremes ``((x1, y1), (x2, y2))`` in world
        coordinates. The list may be empty. The collection stores it without
        copying it.
    linewidths : int, default 1
        Parameter that simulates the thickness of the segments, an integer
        greater than or equal to 1. The segments are always drawn one pixel
        wide: a larger value makes them look thinner with respect to the space
        around them, as described in the notes of ``Figure``.
    color : tuple[int, int, int], default (255, 255, 255)
        Colour of the segments, as the RGB channels.
    restrict : tuple[bool, bool], default (False, False)
        Flags of the restrict mode. If the first is ``True``, ``linewidths``
        must be a value of ``graphics_utils.presets.StrokeWidth``. If the
        second is ``True``, ``color`` must be a value of
        ``graphics_utils.presets.Color``.

    Attributes
    ----------
    segments : list[TGeometry]
        The segments of the collection.
    linewidths : int
        Parameter that simulates the thickness of the segments.
    color : tuple[int, int, int]
        Colour of the segments.

    Raises
    ------
    GraphicsTypeError
        If an argument has an invalid type, or if the coordinates of the
        segments are not all of the same type. Numbers are checked by their
        exact type, so a ``bool`` is rejected where an ``int`` or a ``float``
        is required.
    GraphicsValueError
        If ``linewidths`` is less than 1, or a colour channel is outside
        [0, 255].
    GraphicsRestrictValueError
        If ``linewidths`` or ``color`` does not satisfy the restrict mode, or
        if a flag of ``restrict`` is ``True`` and ``graphics_utils`` is not
        installed.

    Examples
    --------
    >>> from graphics import FloatGeometry, LineCollection
    >>> lines = LineCollection[FloatGeometry](
    ...     [((0.0, 0.0), (4.0, 0.0)), ((0.0, 0.0), (0.0, 3.0))],
    ...     linewidths=3, color=(255, 0, 0))
    >>> lines.linewidths, lines.color
    (3, (255, 0, 0))
    >>> lines.segments
    [((0.0, 0.0), (4.0, 0.0)), ((0.0, 0.0), (0.0, 3.0))]
    """

    def __init__(self,
                 segments: list[TGeometry],
                 linewidths: int = 1,
                 color: tuple[int, int, int] = (255, 255, 255),
                 restrict: tuple[bool, bool] = (False, False)) -> None:
        """Initialise the instance; see the class documentation."""

        super().__init__(color, restrict)
        self.set_segments(segments)
        self.set_linewidths(linewidths)

    @property
    def segments(self) -> list[TGeometry]:
        """A copy of the list of segments.

        The copy is shallow: the list is new, the segments are the same
        objects.
        """

        return self._segments.copy()

    @property
    def linewidths(self) -> int:
        """Parameter that simulates the thickness of the segments."""

        return self._linewidths

    def set_linewidths(self, linewidths: int) -> None:
        """Set the parameter that simulates the thickness of the segments.

        Parameters
        ----------
        linewidths : int
            An integer greater than or equal to 1. See the class documentation
            for its effect.

        Raises
        ------
        GraphicsTypeError
            If ``linewidths`` is not an ``int`` (``bool`` is rejected).
        GraphicsValueError
            If ``linewidths`` is less than 1.
        GraphicsRestrictValueError
            If the first flag of ``restrict`` is ``True`` and ``linewidths`` is
            not a value of ``graphics_utils.presets.StrokeWidth``.
        """

        if type(linewidths) is not int:
            raise GraphicsTypeError("Linewidths must be an integer.")

        if linewidths < 1:
            raise GraphicsValueError("Linewidths must be "
                                     "greater than or equal to 1.")

        # poiché: StrokeWidth.__members__ dà:
        # {
        #     "ST_1": StrokeWidth.ST_1,
        #     "ST_3": StrokeWidth.ST_3,
        #     ...
        # }
        # la riga sotto è equivalente a:
        # (member.value for member in StrokeWidth.__members__.values())
        if self._restrict[0] and linewidths not in (member.value for member
                                                    in StrokeWidth):
            raise GraphicsRestrictValueError("Linewidths does not belong "
                                             "to the restricted dataset.")

        self._linewidths = linewidths

    def set_segments(self, segments: list[TGeometry],
                     msg: str = "Segments") -> None:
        """Replace the segments of the collection.

        The list is stored as it is, without copying it: a later change to the
        list of the caller changes the collection. ``remove_segment`` and
        ``toggle_segment`` modify this same list.

        Parameters
        ----------
        segments : list[TGeometry]
            The new segments. The list may be empty.
        msg : str, default "Segments"
            Text that begins the error message.

        See Also
        --------
        Collection._set_geometry :
            Raises ``GraphicsTypeError`` if ``segments`` is not a list of
            segments, or if their coordinates do not have the type described
            in the notes of ``Collection``.
        """

        super()._set_geometry(segments, msg)
        self._segments: list[TGeometry] = segments

    if TYPE_CHECKING:
        _set_geometry = set_segments

    def remove_segment(self, segment: TGeometry) -> None:
        """Remove a segment from the collection, if present.

        The segment is compared by value, and only its first occurrence is
        removed. Nothing happens if the collection does not contain it.

        Parameters
        ----------
        segment : TGeometry
            The segment to remove.

        See Also
        --------
        Collection._set_geometry :
            Raises ``GraphicsTypeError`` if ``segment`` is not a segment, or
            if its coordinates do not have the type described in the notes of
            ``Collection``.
        """

        coordinate_type = self._coordinate_type
        super()._set_geometry([segment], "Segments")

        try:
            self._segments.remove(segment)
        except ValueError:
            self._coordinate_type = coordinate_type

    def toggle_segment(self, segment: TGeometry) -> None:
        """Remove a segment if it is present, add it otherwise.

        The segment is compared by value. If it is present, only its first
        occurrence is removed; otherwise it is added at the end of the list.

        Parameters
        ----------
        segment : TGeometry
            The segment to remove or to add.

        See Also
        --------
        Collection._set_geometry :
            Raises ``GraphicsTypeError`` if ``segment`` is not a segment, or
            if its coordinates do not have the type described in the notes of
            ``Collection``.
        """

        super()._set_geometry([segment], "Segments")

        try:
            self._segments.remove(segment)
        except ValueError:
            self._segments.append(segment)


# RectangleCollection._set_geometry = RectangleCollection.set_rectangles
@_geometry_setter("set_rectangles")
class RectangleCollection(Collection[TGeometry]):
    """Collection of filled rectangles.

    The rectangles share the colour, the ``sizes`` and the ``border`` of the
    collection.

    Each rectangle is given by two opposite vertices, in any order. Rectangles
    that touch or overlap merge into one figure.

    Parameters
    ----------
    rectangles : list[TGeometry]
        The rectangles, each a pair of opposite vertices
        ``((x1, y1), (x2, y2))`` in world coordinates, with ``x1 != x2`` and
        ``y1 != y2``. The list may be empty. The collection stores it without
        copying it.
    border : bool
        Whether to draw the border of the group of rectangles of the
        collection. The border consists of the covered pixels that are adjacent
        to an uncovered one, so it is one pixel wide.
    sizes : int, default 1
        Parameter that simulates the size of the rectangles, an integer greater
        than or equal to 1: a larger value makes them look smaller with respect
        to the space around them, as described in the notes of ``Figure``.
    color : tuple[int, int, int], default (255, 255, 255)
        Colour of the rectangles, as the RGB channels.
    restrict : tuple[bool, bool], default (False, False)
        Flags of the restrict mode. If the first is ``True``, ``sizes`` must be
        a value of ``graphics_utils.presets.Size``. If the second is ``True``,
        ``color`` must be a value of ``graphics_utils.presets.Color``.

    Attributes
    ----------
    rectangles : list[TGeometry]
        The rectangles of the collection.
    border : bool
        Whether the border of the group of rectangles is drawn.
    sizes : int
        Parameter that simulates the size of the rectangles.
    color : tuple[int, int, int]
        Colour of the rectangles.

    Raises
    ------
    GraphicsTypeError
        If an argument has an invalid type, or if the coordinates of the
        rectangles are not all of the same type. Numbers are checked by their
        exact type, so a ``bool`` is rejected where an ``int`` or a ``float``
        is required.
    GraphicsValueError
        If ``sizes`` is less than 1, a colour channel is outside [0, 255], or a
        rectangle has zero area.
    GraphicsRestrictValueError
        If ``sizes`` or ``color`` does not satisfy the restrict mode, or if a
        flag of ``restrict`` is ``True`` and ``graphics_utils`` is not
        installed.

    Examples
    --------
    >>> from graphics import IntGeometry, RectangleCollection
    >>> boxes = RectangleCollection[IntGeometry](
    ...     [((0, 0), (2, 3)), ((1, 1), (4, 2))],
    ...     border=True, sizes=3, color=(0, 255, 0))
    >>> boxes.border, boxes.sizes, boxes.color
    (True, 3, (0, 255, 0))
    >>> boxes.rectangles
    [((0, 0), (2, 3)), ((1, 1), (4, 2))]
    """

    def __init__(self,
                 rectangles: list[TGeometry],
                 border: bool,
                 sizes: int = 1,
                 color: tuple[int, int, int] = (255, 255, 255),
                 restrict: tuple[bool, bool] = (False, False)) -> None:
        """Initialise the instance; see the class documentation."""

        super().__init__(color, restrict)
        self.set_rectangles(rectangles)
        self.set_border(border)
        self.set_sizes(sizes)

    @property
    def border(self) -> bool:
        """Whether the border of the group of rectangles is drawn."""

        return self._border

    @property
    def rectangles(self) -> list[TGeometry]:
        """A copy of the list of rectangles.

        The copy is shallow: the list is new, the rectangles are the same
        objects.
        """

        return self._rectangles.copy()

    @property
    def sizes(self) -> int:
        """Parameter that simulates the size of the rectangles."""

        return self._sizes

    def set_border(self, border: bool) -> None:
        """Set whether the border of the group of rectangles is drawn.

        Parameters
        ----------
        border : bool
            ``True`` to draw the border.

        Raises
        ------
        GraphicsTypeError
            If ``border`` is not a ``bool``.
        """

        if not isinstance(border, bool):
            raise GraphicsTypeError("Border must be a boolean.")

        self._border = border

    def set_sizes(self, sizes: int) -> None:
        """Set the parameter that simulates the size of the rectangles.

        Parameters
        ----------
        sizes : int
            An integer greater than or equal to 1. See the class documentation
            for its effect.

        Raises
        ------
        GraphicsTypeError
            If ``sizes`` is not an ``int`` (``bool`` is rejected).
        GraphicsValueError
            If ``sizes`` is less than 1.
        GraphicsRestrictValueError
            If the first flag of ``restrict`` is ``True`` and ``sizes`` is not
            a value of ``graphics_utils.presets.Size``.
        """

        if type(sizes) is not int:
            raise GraphicsTypeError("Sizes must be an integer.")

        if sizes < 1:
            raise GraphicsValueError("Sizes must be "
                                     "greater than or equal to 1.")

        if self._restrict[0] and sizes not in (member.value for member
                                               in Size):
            raise GraphicsRestrictValueError("Sizes does not belong "
                                             "to the restricted dataset.")

        self._sizes = sizes

    def set_rectangles(self, rectangles: list[TGeometry],
                       msg: str = "Rectangles") -> None:
        """Replace the rectangles of the collection.

        The list is stored as it is, without copying it: a later change to the
        list of the caller changes the collection. ``remove_rectangle`` and
        ``toggle_rectangle`` modify this same list.

        Parameters
        ----------
        rectangles : list[TGeometry]
            The new rectangles. The list may be empty.
        msg : str, default "Rectangles"
            Text that begins the error message.

        Raises
        ------
        GraphicsValueError
            If a rectangle has zero area, that is, if its two vertices have the
            same ``x`` or the same ``y``.

        See Also
        --------
        Collection._set_geometry :
            Raises ``GraphicsTypeError`` if ``rectangles`` is not a list of
            rectangles, or if their coordinates do not have the type
            described in the notes of ``Collection``.
        """

        coordinate_type = self._coordinate_type
        super()._set_geometry(rectangles, msg)

        if any(x1 == x2 or y1 == y2 for ((x1, y1), (x2, y2)) in rectangles):
            self._coordinate_type = coordinate_type
            raise GraphicsValueError("Rectangle vertices must define "
                                     "a non-zero area.")

        self._rectangles: list[TGeometry] = rectangles

    if TYPE_CHECKING:
        _set_geometry = set_rectangles

    def _validate_rectangle(self, rectangle: TGeometry) -> type | None:
        """Check that a rectangle is valid for the collection.

        The check is the one that ``set_rectangles`` makes on each rectangle.

        Parameters
        ----------
        rectangle : TGeometry
            The rectangle to check.

        Returns
        -------
        type or None
            The coordinate type that the collection had before the check, or
            ``None`` if it had none.

        Raises
        ------
        GraphicsValueError
            If the rectangle has zero area.

        See Also
        --------
        Collection._set_geometry :
            Raises ``GraphicsTypeError`` if ``rectangle`` is not a rectangle,
            or if its coordinates do not have the type described in the notes
            of ``Collection``.
        """

        coordinate_type = self._coordinate_type
        super()._set_geometry([rectangle], "Rectangles")

        (x1, y1), (x2, y2) = rectangle

        if x1 == x2 or y1 == y2:
            self._coordinate_type = coordinate_type
            raise GraphicsValueError("Rectangle vertices must define "
                                     "a non-zero area.")
        return coordinate_type

    def remove_rectangle(self, rectangle: TGeometry) -> None:
        """Remove a rectangle from the collection, if present.

        The rectangle is compared by value, and only its first occurrence is
        removed. Nothing happens if the collection does not contain it.

        Parameters
        ----------
        rectangle : TGeometry
            The rectangle to remove.

        See Also
        --------
        _validate_rectangle :
            Raises ``GraphicsTypeError`` if ``rectangle`` is not a rectangle,
            or if its coordinates do not have the type described in the notes
            of ``Collection``, and ``GraphicsValueError`` if the rectangle
            has zero area.
        """

        coordinate_type = self._validate_rectangle(rectangle)

        try:
            self._rectangles.remove(rectangle)
        except ValueError:
            self._coordinate_type = coordinate_type

    def toggle_rectangle(self, rectangle: TGeometry) -> None:
        """Remove a rectangle if it is present, add it otherwise.

        The rectangle is compared by value. If it is present, only its first
        occurrence is removed; otherwise it is added at the end of the list.

        Parameters
        ----------
        rectangle : TGeometry
            The rectangle to remove or to add.

        See Also
        --------
        _validate_rectangle :
            Raises ``GraphicsTypeError`` if ``rectangle`` is not a rectangle,
            or if its coordinates do not have the type described in the notes
            of ``Collection``, and ``GraphicsValueError`` if the rectangle
            has zero area.
        """

        self._validate_rectangle(rectangle)

        try:
            self._rectangles.remove(rectangle)
        except ValueError:
            self._rectangles.append(rectangle)
