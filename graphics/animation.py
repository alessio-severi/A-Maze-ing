# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Animation: generates an animation by applying a sequence of frames."""

from collections.abc import Iterable, Callable
from time import perf_counter, sleep
import sys
from typing import TYPE_CHECKING, cast, TypeVar
from .graphics_exceptions import (TerminalSizeError, GraphicsTypeError,
                                  GraphicsValueError,
                                  GraphicsRestrictValueError)
from .figure import Figure
from ._canvas import Canvas


try:
    from graphics_utils.presets import AnimationSpeed

    _RESTRICT_AVAILABLE = True
except ImportError:
    _RESTRICT_AVAILABLE = False


# Geometry validation is intentionally skipped for performance.
# Providing valid Geometry frames is the caller's responsibility.
FloatCoordinates = tuple[float, float]
FloatGeometry = tuple[FloatCoordinates, FloatCoordinates]

TGeometry = TypeVar("TGeometry", bound=FloatGeometry)


class FuncAnimation:
    """Generates an animation by applying a sequence of frames.

    The animation applies the function ``update`` to each frame, in order, and
    shows the figure on the terminal as the frames are applied, as described
    for ``speed``. The function ``update`` modifies the state of one or more
    collections of the figure; the frames, when ``update`` uses them, indicate
    the geometry on which it acts: a segment for a ``LineCollection`` and a
    rectangle for a ``RectangleCollection``. For instance, ``update`` may
    remove the geometry of each frame from a collection, or only change the
    colour of a collection, without using the frames. The animation is run by
    the constructor, which returns when it ends.

    Parameters
    ----------
    fig : Figure
        The figure shown by the animation.
    frames : Iterable[TGeometry]
        The frames, in the order in which they are applied: any iterable, such
        as a list or a generator.
    update : Callable[[TGeometry], None]
        Function applied to each frame, which modifies the collections of the
        figure.
    fps : int, default 40
        Target rate of the animation, in images per second, greater than 0. If
        showing an image takes longer than ``1 / fps`` seconds, the animation
        runs at the highest rate attainable, which is the inverse of that time.
    speed : int, default 1
        Number of frames applied between two consecutive displays, greater than
        0. The figure is displayed after the first frame and then after every
        further ``speed`` frames, that is, after frames
        ``1, 1 + speed, 1 + 2 * speed, ...``; the frames that remain after the
        last of these, if any, are followed by a final display. The frames
        between two displays are processed without being shown; since the
        displays are paced by ``fps``, the animation advances by at most
        ``speed * fps`` frames per second.
    event : callable or None, default None
        Function without arguments, which returns a ``str`` or ``None``. It is
        called before each display, except the final one that follows the
        remaining frames (see ``speed``), and the string that it returns
        selects an action: ``"close"`` stops the animation immediately;
        ``"finish"`` applies all the remaining frames and makes only the final
        display; ``"play_pause"`` pauses the animation until the next
        ``"play_pause"``. While the animation is paused, ``event`` is called
        repeatedly: ``"close"`` stops the animation, and ``"finish"`` applies
        the remaining frames and makes the final display, but the animation
        stays paused. Any other value is ignored.
    persistent : bool, default True
        If ``True``, the figure stays on the screen when the animation ends. If
        ``False``, ``event`` is required: after the last frame the animation
        waits until ``event`` returns ``"close"``, and the screen is cleared
        when the animation ends.
    restrict : bool, default False
        If ``True``, ``speed`` must be a value of
        ``graphics_utils.presets.AnimationSpeed``.

    Raises
    ------
    GraphicsTypeError
        If an argument has an invalid type. ``fps`` and ``speed`` are checked
        by their exact type, so a ``bool`` is rejected. Also if ``axes`` of
        ``fig`` is not a list of ``Axes``, or if an ``Axes`` contains an object
        that is neither a ``LineCollection`` nor a ``RectangleCollection``.
    GraphicsValueError
        If ``fps`` or ``speed`` is not greater than 0, if ``persistent`` is
        ``False`` and ``event`` is ``None``, or if ``axes`` of ``fig`` is
        empty.
    GraphicsRestrictValueError
        If ``speed`` does not satisfy the restrict mode, or if ``restrict`` is
        ``True`` and ``graphics_utils`` is not installed.
    TerminalSizeError
        If the terminal is too small for the figure, as described in the notes
        of ``Figure``. The size is checked at each display and while the
        animation waits for ``event``.

    Warnings
    --------
    The frames are not validated, for performance. The caller must provide
    frames that are valid for ``update``.

    Notes
    -----
    At the beginning the screen and its scrollback buffer are cleared, and the
    cursor is hidden. Whatever happens, the cursor is shown again when the
    animation ends. If ``TerminalSizeError`` is raised, the screen is cleared
    also when ``persistent`` is ``True``. If ``frames`` is empty, the figure is
    shown once.

    Examples
    --------
    An animation where the vertical segments of a ``LineCollection`` disappear
    one by one: each frame is a segment, and ``update`` removes it from the
    collection::

        from graphics import (FuncAnimation, IntGeometry, LineCollection,
                              pyplot as plt)

        segments = [((x, 0), (x, 5)) for x in range(1, 10)]
        fig, ax = plt.subplots(figsize=(4.0, 3.0))
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 5)
        # The collection gets a copy: the frames must not change.
        lines = LineCollection[IntGeometry](segments.copy(), color=(255, 0, 0))
        ax.add_collection(lines)

        FuncAnimation(fig, segments, lines.remove_segment)
    """

    def __init__(self, fig: Figure,
                 frames: Iterable[TGeometry],
                 update: Callable[[TGeometry], None],
                 fps: int = 40, speed: int = 1,
                 event: Callable[[], str | None] | None = None,
                 persistent: bool = True,
                 restrict: bool = False) -> None:
        """Initialise the instance; see the class documentation."""

        self._validate(fig, frames, update, fps, speed, event,
                       persistent, restrict)

        self._fig = fig
        self._rows: list[str] = []
        self._animate(frames, update, fps, speed, event, persistent)

    @staticmethod
    def _set_restrict(restrict: bool) -> None:
        """Validate the flag that requests the restrict mode.

        Parameters
        ----------
        restrict : bool
            Whether the restrict mode is requested.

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

    @staticmethod
    def _validate(fig: Figure, frames: Iterable[TGeometry],
                  update: Callable[[TGeometry], None],
                  fps: int, speed: int,
                  event: Callable[[], str | None] | None,
                  persistent: bool,
                  restrict: bool) -> None:
        """Validate the arguments of the constructor.

        Parameters
        ----------
        fig : Figure
            The figure shown by the animation.
        frames : Iterable[TGeometry]
            The frames, in the order in which they are applied.
        update : Callable[[TGeometry], None]
            Function applied to each frame.
        fps : int
            Target rate of the animation, in images per second.
        speed : int
            Number of frames applied between two consecutive displays.
        event : callable or None
            Function that selects an action.
        persistent : bool
            Whether the figure stays on the screen when the animation ends.
        restrict : bool
            Whether the restrict mode is requested.

        Raises
        ------
        GraphicsTypeError
            If an argument has an invalid type. ``fps`` and ``speed`` are
            checked by their exact type, so a ``bool`` is rejected. ``frames``
            must be iterable.
        GraphicsValueError
            If ``fps`` or ``speed`` is not greater than 0, or ``persistent`` is
            ``False`` and ``event`` is ``None``.
        GraphicsRestrictValueError
            If ``speed`` does not satisfy the restrict mode.

        See Also
        --------
        _set_restrict :
            Raises ``GraphicsTypeError`` if ``restrict`` is not a ``bool``,
            and ``GraphicsRestrictValueError`` if ``restrict`` is ``True``
            and ``graphics_utils`` is not installed.
        """

        FuncAnimation._set_restrict(restrict)

        if not isinstance(fig, Figure):
            raise GraphicsTypeError("Figure must be a Figure.")

        if not isinstance(frames, Iterable):
            raise GraphicsTypeError("Frames must be iterable.")

        if not callable(update):
            raise GraphicsTypeError("Update must be callable.")

        if type(fps) is not int:
            raise GraphicsTypeError("Fps must be an int.")

        if type(speed) is not int:
            raise GraphicsTypeError("Speed must be an int.")

        if event is not None and not callable(event):
            raise GraphicsTypeError("Event must be callable or None.")

        if not isinstance(persistent, bool):
            raise GraphicsTypeError("Persistent must be a bool.")

        if fps <= 0:
            raise GraphicsValueError("Fps must be greater than 0.")

        if speed <= 0:
            raise GraphicsValueError("Speed must be greater than 0.")

        if restrict and speed not in (member.value for member
                                      in AnimationSpeed):
            raise GraphicsRestrictValueError("Speed does not belong "
                                             "to the restricted dataset.")

        if not persistent and event is None:
            raise GraphicsValueError("Event cannot be None when "
                                     "persistent is False.")

    def _animate(self, frames: Iterable[TGeometry],
                 update: Callable[[TGeometry], None],
                 fps: int, speed: int,
                 event: Callable[[], str | None] | None,
                 persistent: bool) -> None:
        """Run the animation.

        See the class documentation for the frames and the actions of
        ``event``.

        Parameters
        ----------
        frames : Iterable[TGeometry]
            The frames, in the order in which they are applied.
        update : Callable[[TGeometry], None]
            Function applied to each frame.
        fps : int
            Target rate of the animation, in images per second.
        speed : int
            Number of frames applied between two consecutive displays.
        event : callable or None
            Function that selects an action.
        persistent : bool
            Whether the figure stays on the screen when the animation ends.

        Raises
        ------
        TerminalSizeError
            If the terminal is too small for the figure, as described in the
            notes of ``Figure``. The screen is cleared before the error
            propagates.

        See Also
        --------
        _show_frame :
            Method that shows the figure; see its documentation for the
            exceptions that can be raised while showing it.
        """

        # nasconde il cursore
        sys.stdout.write("\033[?25l")

        # cancella lo schermo e lo scrollback
        sys.stdout.write("\033[2J\033[3J")
        sys.stdout.flush()

        # frames può essere un qualsiasi iterabile, anche una lista: con
        # iter() il ciclo principale e quello di "finish" condividono lo
        # stesso iteratore e non si rileggono i frame già applicati.
        frames = iter(frames)
        flag_except = False
        draw = True
        # iterabile vuoto
        i = -1
        try:
            for i, frame in enumerate(frames):
                update(frame)

                if i % speed:
                    continue

                if event:
                    action = event()

                    if action == "close":
                        return
                    elif action == "finish":
                        for frame in frames:
                            update(frame)

                        self._show_frame()
                        draw = False

                    #  i > 0 => self._fig._canvas is not None
                    elif self._fig._canvas and action == "play_pause":
                        required_columns = self._fig._canvas.width * len(
                            self._fig._canvas.pixel_unit)

                        while True:
                            action = event()

                            if action == "play_pause":
                                break
                            elif action == "close":
                                return
                            elif action == "finish":
                                for frame in frames:
                                    update(frame)

                                if draw:
                                    self._show_frame()
                                    draw = False
                                continue

                            Figure._check_terminal_size(required_columns)
                            sleep(0.02)

                if draw:
                    start = perf_counter()
                    self._show_frame()
                    sleep(max(0, 1 / fps - (perf_counter() - start)))

            if draw and (i == -1 or i % speed):
                self._show_frame()

            # if not persistent: tuttavia, per mypy si esplicita in
            if not persistent and event and self._fig._canvas:
                required_columns = self._fig._canvas.width * len(
                    self._fig._canvas.pixel_unit)

                while event() != "close":
                    Figure._check_terminal_size(required_columns)
                    sleep(0.02)

        except TerminalSizeError:
            sys.stdout.write("\033[2J\033[3J\033[H")
            flag_except = True
            raise

        finally:
            if not (persistent or flag_except):
                sys.stdout.write("\033[2J\033[3J\033[H")
            sys.stdout.write("\033[?25h")
            sys.stdout.flush()

    def _show_frame(self) -> None:
        """Show the figure on the terminal.

        The figure is drawn, but it is shown with an optimisation for
        performance: the rows equal to those of the previous display are not
        written again, so the terminal receives less data when only part of the
        image changes. The result on the screen is the same.

        See Also
        --------
        Figure._draw :
            Raises ``GraphicsTypeError`` if ``axes`` of the figure is not a
            list of ``Axes``, or if an ``Axes`` contains an object that is
            neither a ``LineCollection`` nor a ``RectangleCollection``;
            ``GraphicsValueError`` if ``axes`` of the figure is empty; and
            ``TerminalSizeError`` if the terminal is too small for the
            canvas, as described in the notes of ``Figure``.
        """

        sys.stdout.write("\033[H")
        self._fig._draw()
        if TYPE_CHECKING:
            self._fig._canvas = cast(Canvas, self._fig._canvas)

        rows = self._fig._canvas.render().split("\n")
        previous = self._rows or [""] * len(rows)
        self._rows = rows
        sys.stdout.write("\n".join(
            r if r != p else "" for r, p in zip(rows, previous)))

        # sys.stdout.write(self._fig._canvas.render())
        sys.stdout.flush()
