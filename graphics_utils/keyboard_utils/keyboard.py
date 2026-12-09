# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Keyboard input.

The module defines ``Keyboard`` in two versions, which have the same
interface: one for POSIX systems, which reads the terminal, and one for
Windows, which uses the module ``msvcrt``. The keys that ``Keyboard``
recognises are those of ``Key``, an enumeration meant to be extended; at
present they are the space bar and the arrow keys.
"""

from collections.abc import Callable
from .key_dataset import Key
from .keyboard_exceptions import (KeyboardTypeError, KeyboardError,
                                  KeyboardValueError)
import os
import sys


# os.name:
# "nt"    -> Windows
# "posix" -> macOS / Linux
# if os.name == "posix":
#
# tuttavia per mypy si preferisce:
if sys.platform != "win32":
    import select
    import sys
    import termios
    import tty

    class Keyboard:
        """Reader of the keys that ``Key`` names.

        A key that ``Key`` does not name is read as ``Key.NONE``. The reader
        does not wait for a key to be pressed, so it can be polled repeatedly,
        for instance in a loop.

        Raises
        ------
        KeyboardError
            On POSIX systems, if standard input is not a terminal.

        Notes
        -----
        ``start`` must be called before reading the keys and ``stop`` when the
        reading is over, to restore the terminal. Without ``start``, the keys
        reach the program only after Enter is pressed, and they are echoed.

        Examples
        --------
        Keys that control an animation of ``graphics``, where ``fig``,
        ``frames`` and ``update`` are the arguments of ``FuncAnimation``::

            from graphics import FuncAnimation
            from graphics_utils.keyboard_utils import Key, Keyboard

            keyboard = Keyboard()
            keyboard.start()
            try:
                event = keyboard.keyboard_event({Key.SPACE: "play_pause",
                                                 Key.RIGHT: "finish",
                                                 Key.LEFT: "close"})
                FuncAnimation(fig, frames, update, event=event)
            finally:
                keyboard.stop()
        """

        def __init__(self) -> None:
            """Initialise the instance; see the class documentation.

            Raises
            ------
            KeyboardError
                If standard input is not a terminal.
            """

            if not (sys.stdin and sys.stdin.isatty()):
                raise KeyboardError("Standard input must be a terminal.")

            self._fd = sys.stdin.fileno()
            self._old: list[int | list[bytes | int]] | None = None

        def start(self) -> None:
            """Prepare the terminal for reading single keys.

            The keys become available as soon as they are pressed, and they are
            not echoed. Calling the method again before ``stop`` has no effect.
            """

            if self._old is not None:
                return

            self._old = termios.tcgetattr(self._fd)
            tty.setcbreak(self._fd)

        def get_key(self) -> Key:
            """Read a key, if one has been pressed.

            At most one key is read for each call. If no key is waiting to be
            read, or if the key read is not one that ``Key`` names, the result
            is ``Key.NONE``; an unrecognised key is discarded.

            Returns
            -------
            Key
                The key read, or ``Key.NONE``.
            """

            ready, _, _ = select.select([sys.stdin], [], [], 0)

            if not ready:
                return Key.NONE

            sequence = os.read(self._fd, 1)

            if sequence == b" ":
                return Key.SPACE

            # su POSIX una freccia arriva come una sequenza ANSI di 3 byte
            # se non comincia con ESC, ossia b"\x1b", allora return
            if sequence != b"\x1b":
                return Key.NONE

            while len(sequence) < 3:
                ready, _, _ = select.select([sys.stdin], [], [], 0.01)
                if not ready:
                    return Key.NONE

                sequence += os.read(self._fd, 1)

            match sequence:
                case b"\x1b[A":
                    return Key.UP
                case b"\x1b[B":
                    return Key.DOWN
                case b"\x1b[C":
                    return Key.RIGHT
                case b"\x1b[D":
                    return Key.LEFT
            return Key.NONE

        def stop(self) -> None:
            """Restore the terminal.

            It restores the settings that were in force before ``start``. It
            does nothing if ``start`` has not been called, or if ``stop`` has
            already been called after it.
            """

            if self._old is not None:
                termios.tcsetattr(self._fd, termios.TCSANOW, self._old)
                self._old = None

        def keyboard_event(self, events: dict[Key, str]
                           ) -> Callable[[], str | None]:
            """Build the function that turns a key into an event string.

            The method returns a function without arguments. Each time the
            function is called, it reads a key, as ``get_key`` does, and
            returns the string that the dictionary ``events`` associates with
            that key, or ``None`` if the key is not in it. In normal use the
            method is called once, and the function that it returns is called
            repeatedly; it can be used, for instance, as the argument ``event``
            of ``pyplot.show`` or of ``FuncAnimation``.

            Parameters
            ----------
            events : dict[Key, str]
                Dictionary that associates an event string with each key.

            Returns
            -------
            callable
                Function without arguments that returns a ``str`` or ``None``.

            Raises
            ------
            KeyboardTypeError
                If ``events`` is not a ``dict`` whose keys are ``Key`` and
                whose values are ``str``.
            KeyboardValueError
                If ``Key.NONE`` is a key of ``events``.
            """

            if not (isinstance(events, dict)
                    and all(isinstance(key, Key) and isinstance(value, str)
                            for key, value in events.items())):
                raise KeyboardTypeError("Event must be a dict[Key, str].")

            if Key.NONE in events:
                raise KeyboardValueError("Event cannot contain Key.NONE"
                                         " as a key.")

            def key_press() -> str | None:
                return events.get(self.get_key())

            return key_press

else:
    import msvcrt

    class Keyboard:
        """Reader of the keys that ``Key`` names.

        A key that ``Key`` does not name is read as ``Key.NONE``. The reader
        does not wait for a key to be pressed, so it can be polled repeatedly,
        for instance in a loop.

        Notes
        -----
        ``start`` and ``stop`` do nothing: they exist so that the interface is
        the same as that of the POSIX version.

        Examples
        --------
        Keys that control an animation of ``graphics``, where ``fig``,
        ``frames`` and ``update`` are the arguments of ``FuncAnimation``::

            from graphics import FuncAnimation
            from graphics_utils.keyboard_utils import Key, Keyboard

            keyboard = Keyboard()
            keyboard.start()
            try:
                event = keyboard.keyboard_event({Key.SPACE: "play_pause",
                                                 Key.RIGHT: "finish",
                                                 Key.LEFT: "close"})
                FuncAnimation(fig, frames, update, event=event)
            finally:
                keyboard.stop()
        """

        def start(self) -> None:
            """Do nothing."""

            pass

        def get_key(self) -> Key:
            """Read a key, if one has been pressed.

            At most one key is read for each call. If no key is waiting to be
            read, or if the key read is not one that ``Key`` names, the result
            is ``Key.NONE``; an unrecognised key is discarded.

            Returns
            -------
            Key
                The key read, or ``Key.NONE``.
            """

            if not msvcrt.kbhit():
                return Key.NONE

            # restituisce un oggetto bytes di lunghezza 1
            key = msvcrt.getch()

            if key == b" ":
                return Key.SPACE

            # b"\xe0" b"\xe0" oppure indica un tasto speciale
            if key == b"\x00" or key == b"\xe0":
                key = msvcrt.getch()

                match key:
                    case b"H":
                        return Key.UP
                    case b"P":
                        return Key.DOWN
                    case b"M":
                        return Key.RIGHT
                    case b"K":
                        return Key.LEFT
            return Key.NONE

        def stop(self) -> None:
            """Do nothing."""

            pass

        def keyboard_event(self, events: dict[Key, str]
                           ) -> Callable[[], str | None]:
            """Build the function that turns a key into an event string.

            The method returns a function without arguments. Each time the
            function is called, it reads a key, as ``get_key`` does, and
            returns the string that the dictionary ``events`` associates with
            that key, or ``None`` if the key is not in it. In normal use the
            method is called once, and the function that it returns is called
            repeatedly; it can be used, for instance, as the argument ``event``
            of ``pyplot.show`` or of ``FuncAnimation``.

            Parameters
            ----------
            events : dict[Key, str]
                Dictionary that associates an event string with each key.

            Returns
            -------
            callable
                Function without arguments that returns a ``str`` or ``None``.

            Raises
            ------
            KeyboardTypeError
                If ``events`` is not a ``dict`` whose keys are ``Key`` and
                whose values are ``str``.
            KeyboardValueError
                If ``Key.NONE`` is a key of ``events``.
            """

            if not (isinstance(events, dict)
                    and all(isinstance(key, Key) and isinstance(value, str)
                            for key, value in events.items())):
                raise KeyboardTypeError("Event must be a dict[Key, str].")

            if Key.NONE in events:
                raise KeyboardValueError("Event cannot contain Key.NONE"
                                         " as a key.")

            def key_press() -> str | None:
                return events.get(self.get_key())

            return key_press
