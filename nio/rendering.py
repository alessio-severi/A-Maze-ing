# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Rendering of the maze on the terminal.

This module provides ``manage_rendering``, which draws a maze, with or
without a shortest path, or with an animation of its generation, of its
solution or of both, and ``DisplaySettings``, the type of the dictionary of
the settings that ``manage_rendering`` uses. The drawing is made with
``graphics``, and the keyboard is read with ``graphics_utils.keyboard_utils``.
"""

import graphics.pyplot as plt
from graphics import (LineCollection, RectangleCollection, GraphicsError,
                      FuncAnimation, IntGeometry, FloatGeometry, Figure)
from graphics_utils import Color, StrokeWidth, Size, AnimationSpeed, FigureSize
from graphics_utils.keyboard_utils import Keyboard, Key, KeyboardError
from mazegen import MazeGenerator
from nio import ConfigValueError
from theme import ThemeColors
from typing import cast, Any
from typing_extensions import TypedDict, Required
from collections.abc import Generator


RenderingComponents = tuple[Figure, LineCollection[IntGeometry],
                            LineCollection[FloatGeometry] | None]


class DisplaySettings(TypedDict, total=False):
    """Settings of the drawing of a maze.

    The values are not checked when the dictionary is built:
    ``manage_rendering`` reports the ones that are not valid.

    Attributes
    ----------
    FIGURE_SIZE : FigureSize or str
        Size of the figure. A ``str`` is rejected.
    colors : ThemeColors
        Colour of each element of the drawing: ``FIGURE_COLOR``,
        ``WALLS_COLOR``, ``PATTERN_42_COLOR``, ``PATH_COLOR``, ``ENTRY_COLOR``
        and ``EXIT_COLOR``. Each must be a ``Color``, and the colours of the
        elements drawn must all be different.
    PADDING_TOP : Any
        Top padding of the drawing area inside the figure, in world units. It
        must be a value of ``Padding``.
    PADDING_BOTTOM : Any
        Bottom padding of the drawing area inside the figure, in world
        units. It must be a value of ``Padding``.
    PADDING_RIGHT : Any
        Right padding of the drawing area inside the figure, in world
        units. It must be a value of ``Padding``.
    PADDING_LEFT : Any
        Left padding of the drawing area inside the figure, in world
        units. It must be a value of ``Padding``.
    pattern_texture : str
        ``"vintage"`` or ``"futuristic"``. In the first the walls cover the
        pattern; in the second the pattern covers the walls.
    pattern_sizes : Size
        Size of the group of rectangles that defines the pattern.
    entry_sizes : Size
        Size of the rectangle that defines the entry cell.
    exit_sizes : Size
        Size of the rectangle that defines the exit cell.
    walls_width : StrokeWidth
        Thickness of the walls.
    path_width : StrokeWidth
        Thickness of the path. It is used only if a path is drawn.
    animation_speed : AnimationSpeed
        Number of frames applied between two consecutive displays of an
        animation. It is used only in the animations.
    FPS : int
        Target rate of an animation, in images per second. It is used only in
        the animations.
    """

    FIGURE_SIZE: Required[FigureSize | str]
    colors: ThemeColors
    PADDING_TOP: Required[Any]
    PADDING_BOTTOM: Required[Any]
    PADDING_RIGHT: Required[Any]
    PADDING_LEFT: Required[Any]
    pattern_texture: str
    pattern_sizes: Size
    entry_sizes: Size
    exit_sizes: Size
    walls_width: StrokeWidth
    path_width: StrokeWidth
    animation_speed: AnimationSpeed
    FPS: Required[int]


def _check_different_colors(colors: list[Color]) -> None:
    """Check that the colours are all different.

    Parameters
    ----------
    colors : list[Color]
        The colours to compare.

    Raises
    ------
    ConfigValueError
        If a colour appears more than once.
    """

    if len({color.value for color in colors}) != len(colors):
        raise ConfigValueError("All colors in the 'Custom' theme "
                               "must be different.")


def _check_color(color: Color | str) -> Color:
    """Check that a colour is a ``Color``.

    Parameters
    ----------
    color : Color or str
        The colour to check. A ``str`` is rejected.

    Returns
    -------
    Color
        The colour, if it is a ``Color``.

    Raises
    ------
    ConfigValueError
        If ``color`` is not a ``Color``.
    """

    if not isinstance(color, Color):
        raise ConfigValueError(f"Color value '{color}' does not "
                               "belong to the restricted dataset."
                               "\nSee 'README.md' for the available "
                               "colors.")
    return color


def _check_figure_size(size: FigureSize | str) -> FigureSize:
    """Check that a figure size is a ``FigureSize``.

    Parameters
    ----------
    size : FigureSize or str
        The size to check. A ``str`` is rejected.

    Returns
    -------
    FigureSize
        The size, if it is a ``FigureSize``.

    Raises
    ------
    ConfigValueError
        If ``size`` is not a ``FigureSize``.
    """

    if not isinstance(size, FigureSize):
        raise ConfigValueError(f"Figure size value '{size}' does not "
                               "belong to the restricted dataset."
                               "\nSee 'README.md' for the available "
                               "figure sizes.")
    return size


def _building_rendering(gen: MazeGenerator,
                        display_settings: DisplaySettings,
                        path: list[FloatGeometry] | None = None,
                        ) -> RenderingComponents | str:
    """Build the figure of the maze, with the path if one is given.

    The function creates a ``Figure`` with the size and the background colour
    given by ``display_settings``, and adds to its axes the collections of the
    walls, of the pattern, of the entry and of the exit of ``gen`` and, if
    ``path`` is not ``None``, of the shortest path from the entry to the exit
    of the maze. The walls reflect the current state of the maze, as in
    ``MazeGenerator.get_segments``.

    The aspect of the axes is ``"equal"``. The limits of the drawing area are
    those of the maze, from 0 to the number of columns along ``x`` and from 0
    to the number of rows along ``y``, widened by the paddings of
    ``display_settings``.

    Parameters
    ----------
    gen : MazeGenerator
        The ``MazeGenerator`` instance that provides the maze to represent.
    display_settings : DisplaySettings
        The settings of the drawing.
    path : list[FloatGeometry] or None, default None
        The segments of the shortest path from the entry to the exit. The
        function adds the collection of the path to the axes with these
        segments. An empty list gives a collection without segments, in which
        an animation can then toggle segments. With ``None`` the function
        adds no collection of the path.

    Returns
    -------
    RenderingComponents or str
        On success, the tuple of the ``Figure``, of the ``LineCollection`` of
        the walls and of the ``LineCollection`` of the path, which is ``None``
        if ``path`` is ``None``. If a ``GraphicsError`` or a
        ``ConfigValueError`` occurs, the message of the error, coloured with
        ANSI escape sequences.

    Notes
    -----
    Where two collections overlap, the one added later covers the other. The
    path is added before the entry and the exit if ``path_width`` is 1, and
    after them otherwise: in the first case they cover it, in the second it
    covers them. The pattern and the walls are added in the order given by
    ``pattern_texture`` (see ``DisplaySettings``).
    """

    color_list: list[Color] = []
    try:

        # crea la figura (area di disegno interna destinata ai contenuti
        # grafici, 8x8 pollici per es.) e il piano cartesiano su cui vine
        # disegnato il labirinto)
        fig, ax = plt.subplots(
            _check_figure_size(display_settings["FIGURE_SIZE"]).value,
            restrict=(True, True)
            )

        fig.set_facecolor((fig_color := _check_color(
            display_settings["colors"]["FIGURE_COLOR"])).value)

        rc_pattern = RectangleCollection[IntGeometry](
            gen.get_pattern(), border=False,
            sizes=display_settings["pattern_sizes"].value,
            color=((patter_color := _check_color(
                display_settings["colors"]["PATTERN_42_COLOR"])).value),
            restrict=(True, True)
            )

        rc_entry = RectangleCollection[IntGeometry](
            [gen.get_entry()], border=False,
            sizes=display_settings["entry_sizes"].value,
            color=((entry_color := _check_color(
                display_settings["colors"]["ENTRY_COLOR"])).value),
            restrict=(True, True)
            )

        rc_exit = RectangleCollection[IntGeometry](
            [gen.get_exit()], border=False,
            sizes=display_settings["exit_sizes"].value,
            color=((exit_color := _check_color(
                display_settings["colors"]["EXIT_COLOR"])).value),
            restrict=(True, True)
            )

        lc_walls = LineCollection[IntGeometry](
            gen.get_segments(),
            linewidths=display_settings["walls_width"].value,
            color=((walls_color := _check_color(
                display_settings["colors"]["WALLS_COLOR"])).value),
            restrict=(True, True)
            )

        if path is not None:
            lc_path = LineCollection[FloatGeometry](
                path, linewidths=display_settings["path_width"].value,
                color=((path_color := _check_color(
                    display_settings["colors"]["PATH_COLOR"])).value),
                restrict=(True, True)
                )

            color_list.append(path_color)
        color_list.extend((fig_color, patter_color, entry_color,
                           exit_color, walls_color))

        _check_different_colors(color_list)

        # aggiunge ad ax
        if path is not None:
            if display_settings["path_width"].value == 1:
                ax.add_collection(lc_path)
                ax.add_collection(rc_entry)
                ax.add_collection(rc_exit)
            else:
                ax.add_collection(rc_entry)
                ax.add_collection(rc_exit)
                ax.add_collection(lc_path)
        else:
            ax.add_collection(rc_entry)
            ax.add_collection(rc_exit)

        if display_settings["pattern_texture"] == "vintage":
            ax.add_collection(rc_pattern)
            ax.add_collection(lc_walls)
        elif display_settings["pattern_texture"] == "futuristic":
            ax.add_collection(lc_walls)
            ax.add_collection(rc_pattern)

        # imposta le proporzioni
        ax.set_aspect("equal")

        # imposta i limiti
        ax.set_xlim(0, gen.columns)
        ax.set_ylim(0, gen.rows)

        # # imposta i padding
        ax.set_xlim_padding(display_settings["PADDING_LEFT"],
                            display_settings["PADDING_RIGHT"],
                            restrict=True)
        ax.set_ylim_padding(display_settings["PADDING_BOTTOM"],
                            display_settings["PADDING_TOP"],
                            restrict=True)

        return fig, lc_walls, (lc_path if path is not None else None)

    except (GraphicsError, ConfigValueError) as error:
        return f"\033[91m{error.__class__.__name__}: {error}\n\033[0m"


# rendering del reticolo
def _rendering(fig: Figure,
               display_settings: DisplaySettings,
               walls: LineCollection[IntGeometry] | None = None,
               path: LineCollection[FloatGeometry] | None = None,
               frames: Generator[FloatGeometry, None, None] | None = None
               ) -> str:
    """Show the figure, or animate it, and read the keys that control it.

    Without ``frames`` the figure is shown, and the left arrow closes it. With
    ``frames`` the figure is animated: each frame is a segment that is toggled
    in ``walls`` or in ``path``. The space bar pauses and resumes the
    animation; the right arrow makes it finish and the left arrow closes the
    figure, whether the animation is running or paused. After the last frame
    the figure stays on the screen until the left arrow is pressed.

    Parameters
    ----------
    fig : Figure
        The figure to show or to animate. It is the one created by the last
        call to ``pyplot.subplots``.
    display_settings : DisplaySettings
        The settings of the drawing. For the animation, ``FPS`` and
        ``animation_speed`` give its rate and its speed.
    walls : LineCollection[IntGeometry] or None, default None
        The collection of the walls in the axes of ``fig``. It is used only
        for the animation.
    path : LineCollection[FloatGeometry] or None, default None
        The collection of the path in the axes of ``fig``. It is used only
        for the animation.
    frames : Generator[FloatGeometry, None, None] or None, default None
        The segments to toggle, one for each frame. ``None`` shows the figure
        without the animation. If both ``walls`` and ``path`` are given, the
        segments with integer coordinates belong to the walls and the others
        to the path.

    Returns
    -------
    str
        An empty string if no error occurs; otherwise the message of the
        ``GraphicsError`` or of the ``KeyboardError``, coloured with ANSI
        escape sequences.

    Notes
    -----
    The terminal is restored before the function returns, also if an error
    occurs.
    """

    keyboard = Keyboard()

    try:
        keyboard.start()

        if frames is not None:

            event = keyboard.keyboard_event({
                    Key.RIGHT: "finish",
                    Key.LEFT: "close",
                    Key.SPACE: "play_pause"})

            if path is not None and walls is not None:
                def update(x: FloatGeometry) -> None:
                    if type(x[0][0]) is int:
                        walls.toggle_segment(cast(IntGeometry, x))
                    else:
                        path.toggle_segment(x)

                FuncAnimation(
                        fig, frames,
                        update=update,
                        fps=display_settings["FPS"],
                        speed=display_settings["animation_speed"].value,
                        event=event, persistent=False,
                        restrict=True
                )

            elif walls is not None:
                FuncAnimation(
                        fig, cast(Generator[IntGeometry, None, None], frames),
                        update=lambda x: walls.toggle_segment(x),
                        fps=display_settings["FPS"],
                        speed=display_settings["animation_speed"].value,
                        event=event, persistent=False,
                        restrict=True
                )

            elif path is not None:
                FuncAnimation(
                        fig, frames,
                        update=lambda x: path.toggle_segment(x),
                        fps=display_settings["FPS"],
                        speed=display_settings["animation_speed"].value,
                        event=event, persistent=False,
                        restrict=True
                )

        else:
            event = keyboard.keyboard_event({Key.LEFT: "close"})
            plt.show(event, persistent=False)

    except (GraphicsError, KeyboardError) as error:
        return f"\033[91m{error.__class__.__name__}: {error}\n\033[0m"
    else:
        return ""
    finally:
        keyboard.stop()


def manage_rendering(gen: MazeGenerator, algorithm: str, algorithm_path: str,
                     display_settings: DisplaySettings, action: str,
                     animation: int = 0) -> str:
    """Generate a maze and render it on the terminal.

    The maze of ``gen`` is generated with ``algorithm`` and rendered as
    specified by ``action``. The keys that control the rendering are described
    in ``_rendering``.

    Parameters
    ----------
    gen : MazeGenerator
        The ``MazeGenerator`` instance that generates the maze to render.
    algorithm : str
        Generation algorithm, as in ``MazeGenerator.generate``.
    algorithm_path : str
        Search algorithm of the shortest path, as in
        ``MazeGenerator.solve``.
    display_settings : DisplaySettings
        The settings of the drawing.
    action : {"show_maze", "show_path", "run_animation"}
        How to render the maze: without an animation, alone or with the
        shortest path, or with an animation.
    animation : int, default 0
        Kind of animation, used only if ``action`` is ``"run_animation"``: 1
        for the generation of the maze, 2 for the shortest path, after the
        generation without animation, and 3 for both, one after the other.

    Returns
    -------
    str
        An empty string if no error occurs; otherwise the message of the
        error, coloured with ANSI escape sequences. An ``action`` or an
        ``animation`` that is not valid is reported in the same way.

    See Also
    --------
    MazeGenerator.generate :
        Raises ``MazeTypeError`` if ``algorithm`` is not a ``str``, and
        ``MazeValueError`` if it is not a supported name.
    MazeGenerator.solve :
        Raises ``MazeTypeError`` if ``algorithm_path`` is not a ``str``, and
        ``MazeValueError`` if it is not a supported name.
    """

    if action == "show_maze":
        gen.generate(algorithm)

        if not isinstance(arg := _building_rendering(
                gen, display_settings), str):

            fig = arg[0]
            return _rendering(fig, display_settings)

    elif action == "show_path":
        gen.generate(algorithm)
        path = gen.solve(algorithm_path)

        if not isinstance(arg := _building_rendering(
                gen, display_settings, path=path), str):

            fig = arg[0]
            return _rendering(fig, display_settings)

    elif action == "run_animation":
        if animation == 1:
            frames_1: Generator[IntGeometry, None, None] = gen.generate(
                algorithm, animation=True)

            if not isinstance(arg := _building_rendering(
                    gen, display_settings), str):

                fig, lc_walls, _ = arg
                return _rendering(fig, display_settings, walls=lc_walls,
                                  frames=frames_1)

        elif animation == 2:
            gen.generate(algorithm)
            frames_2: Generator[FloatGeometry, None, None] = gen.solve(
                algorithm_path, animation=True)

            if not isinstance(arg := _building_rendering(
                    gen, display_settings, path=[]), str):

                fig, _, lc_path = arg
                return _rendering(fig, display_settings, path=lc_path,
                                  frames=frames_2)

        elif animation == 3:
            frames_1 = gen.generate(algorithm, animation=True)
            frames_2 = gen.solve(algorithm_path, animation=True)

            def union_frame() -> Generator[FloatGeometry, None, None]:
                yield from frames_1
                yield from frames_2

            if not isinstance(arg := _building_rendering(
                    gen, display_settings, path=[]), str):

                fig, lc_walls, lc_path = arg
                return _rendering(fig, display_settings, walls=lc_walls,
                                  path=lc_path, frames=union_frame())
        else:
            return "\033[91mInvalid animation mode.\n\033[0m"
    else:
        return "\033[91mInvalid rendering action.\n\033[0m"

    return arg
