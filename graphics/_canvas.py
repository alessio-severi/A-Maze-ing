# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Canvas of pixels that is rendered as coloured text.

Each pixel of a ``Canvas`` is printed as a run of spaces, with the
colour of the pixel as ANSI background.
"""

import os
import sys
import select
import re
from ._pixel import Pixel
from .graphics_exceptions import TerminalError

# "win32"  -> Windows
# "darwin" -> macOS
# "linux"  -> Linux
if sys.platform != "win32":
    import termios
    import tty


class Canvas:
    """Canvas of coloured pixels that is rendered as text for a terminal.

    The canvas has ``height + 1`` rows and ``width + 1`` columns of pixels, so
    that a point whose coordinate is exactly ``width`` or ``height`` still
    belongs to a pixel. The pixel in column ``x`` and row ``y`` is
    ``pixels[y][x]``, with ``x`` increasing to the right and ``y`` downwards.

    Parameters
    ----------
    width : int
        Largest ``x`` coordinate of the canvas, in pixels; the columns have
        indices from 0 to ``width``.
    height : int
        Largest ``y`` coordinate of the canvas, in pixels; the rows have
        indices from 0 to ``height``.
    facecolor : tuple[int, int, int]
        Background colour, as the RGB channels.

    Attributes
    ----------
    width : int
        Largest valid column index.
    height : int
        Largest valid row index.
    pixels : list[list[Pixel]]
        Matrix of the pixels, indexed as ``pixels[y][x]``.
    facecolor : tuple[int, int, int]
        Background colour.

    Raises
    ------
    TerminalError
        On POSIX systems, if standard input is not a terminal.

    Notes
    -----
    Each pixel is printed as ``pixel_unit``, a run of two to five spaces. On
    POSIX systems the length of the run is chosen when the canvas is created,
    from the aspect ratio of a character cell of the terminal, so that a pixel
    looks square. If the ratio cannot be determined, and on Windows, the unit
    is two spaces.
    """

    def __init__(self, width: int, height: int,
                 facecolor: tuple[int, int, int]) -> None:
        """Initialise the instance; see the class documentation."""

        self._pixel_unit = " " * 2
        if sys.platform != "win32":
            self._set_pixel_width()

        self.width = width
        self.height = height
        self.pixels = [[Pixel(color=facecolor) for _ in range(width + 1)]
                       for _ in range(height + 1)]
        self.facecolor = facecolor

    @property
    def pixel_unit(self) -> str:
        """String that represents one pixel in the rendered text.

        It is a run of two to five spaces (see the class documentation).
        """

        return self._pixel_unit

    def set_pixel(self, x: int, y: int, intensity: float = 1.0,
                  color: tuple[int, int, int] = (255, 255, 255)) -> None:
        """Set the pixel of column ``x`` and row ``y``.

        The pixel is replaced by a new one with the given intensity and colour.
        Indices outside the canvas are ignored: no error is raised.

        Parameters
        ----------
        x : int
            Column index.
        y : int
            Row index.
        intensity : float, default 1.0
            Intensity of the new pixel.
        color : tuple[int, int, int], default (255, 255, 255)
            Colour of the new pixel, as the RGB channels.
        """

        if 0 <= x <= self.width and 0 <= y <= self.height:
            self.pixels[y][x] = Pixel(intensity, color)

    # \033     carattere ESC, scritto in ottale
    # [        carattere [
    # 48;2;    comando ANSI per background RGB
    # 255;0;0  valori RGB
    # m        termina la sequenza SGR
    def render(self) -> str:
        """Return the text that draws the canvas on a terminal.

        The text has one line for each row of pixels, from the top row. Every
        pixel is written as ``pixel_unit``, with its colour as ANSI background:
        the sequence that sets the colour is written at the beginning of each
        line and then only where the colour changes. Each line ends with the
        sequence that restores the default colours of the terminal, so the
        lines are independent of one another and any of them can be written
        alone.

        Returns
        -------
        str
            The text, which ends with a newline.
        """

        output = []

        for row in self.pixels:
            color = None

            for pixel in row:
                if pixel.color != color:
                    color = pixel.color
                    output.append(
                        f"\033[48;2;{color[0]};{color[1]};{color[2]}m")

                output.append(self._pixel_unit)
            output.append("\033[0m\n")

        return "".join(output)

    def clear(self) -> None:
        """Reset every pixel to the background.

        All the pixels are replaced by a pixel with intensity 0.0 and the
        colour ``facecolor``. The matrix ``pixels`` is replaced by a new one
        whose pixels are all the same object, so a pixel must be changed with
        ``set_pixel`` and not modified in place.
        """

        background = Pixel(color=self.facecolor)
        self.pixels = [[background] * (self.width + 1)
                       for _ in range(self.height + 1)]

    if sys.platform != "win32":
        def _set_pixel_width(self) -> None:
            """Choose ``pixel_unit`` from the aspect ratio of a character cell.

            The unit is 3, 4 or 5 spaces if the ratio between the height and
            the width of a character cell lies in [2.55, 3.55], (3.55, 4.55]
            or (4.55, 5.55] respectively, and two spaces otherwise. It also
            stays at two spaces if the terminal does not report its size in
            pixels within 0.1 seconds, or if standard input is closed.

            Raises
            ------
            TerminalError
                If standard input is not a terminal.

            Notes
            -----
            The method exists only on POSIX systems.
            """

            if not (sys.stdin and sys.stdin.isatty()):
                raise TerminalError("Standard input must be a terminal.")

            # File descriptor dello standard input del terminale.
            # fileno() restituisce l'intero usato dal sistema operativo per
            # identificarlo.
            fd = sys.stdin.fileno()

            # Salva la configurazione attuale del terminale perché tra
            # poco la modifichiamo temporaneamente e alla fine dobbiamo
            # ripristinarla.
            old = termios.tcgetattr(fd)

            try:
                # Mette il terminale in modalità cbreak:
                # i caratteri ricevuti diventano disponibili immediatamente,
                # senza aspettare Invio.
                tty.setcbreak(fd)

                # richiesta per la dimensione dell’area di testo della
                # finestra in pixel
                sys.stdout.write("\033[14t")
                sys.stdout.flush()

                # risposta: "\033[4;<altezza>;<larghezza>t"
                response = ""
                match = None

                # Legge un carattere alla volta finché nella risposta non
                # viene trovata la sequenza completa restituita dalla
                # query CSI 14t.
                while match is None:
                    # Controlla e attende per max 0.1 secondi l'arrivo di
                    # almeno un carattere su stdin.
                    # Se il terminale risponde alla query, comparirà in ready.
                    # Gli altri due valori riguardano scrittura ed errori.
                    ready, _, _ = select.select([sys.stdin], [], [], 0.1)

                    # Se dopo 0.1 secondi stdin non contiene nulla da leggere,
                    # il terminale probabilmente non supporta la query:
                    # usciamo lasciando _pixel_width al valore di default (2).
                    if not ready:
                        return
                    # os.read  → legge direttamente dal file descriptor
                    # e restituisce byte, non una str.
                    data = os.read(fd, 1)

                    # EOF: stdin è stato chiuso, nessuna risposta possibile
                    if not data:
                        return

                    # errors="ignore": un tasto premuto proprio ora potrebbe
                    # immettere un byte non UTF-8 prima della risposta
                    # del terminale, in tal caso quel byte viene scartato.
                    response += data.decode(errors="ignore")

                    match = re.search(r"\x1b\[4;(\d+);(\d+)t", response)

            finally:
                # Ripristina esattamente e subito la configurazione originale
                # del terminale.
                termios.tcsetattr(fd, termios.TCSANOW, old)

            # print(repr(response))
            px_height = int(match.group(1))
            px_width = int(match.group(2))

            columns, rows = os.get_terminal_size()
            char_width = px_width / columns
            char_height = px_height / rows

            pixel_width = char_height / char_width

            if pixel_width >= 2.55 and pixel_width <= 3.55:
                self._pixel_unit = " " * 3
            elif pixel_width > 3.55 and pixel_width <= 4.55:
                self._pixel_unit = " " * 4
            elif pixel_width > 4.55 and pixel_width <= 5.55:
                self._pixel_unit = " " * 5
