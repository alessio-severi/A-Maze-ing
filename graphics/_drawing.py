# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Drawing of segments and rectangles on a canvas.

The functions work in canvas coordinates. The pixel in column ``i`` and
row ``j`` is the square ``[i, i + 1) x [j, j + 1)``.
"""

from math import floor, ulp, inf
from ._canvas import Canvas
from ._point import Point


# I float di Python sono rappresentati in formato binario IEEE-754 con
# precisione finita. Alcuni valori decimali, come 0.2, non hanno una
# rappresentazione binaria finita e vengono quindi approssimati al float
# rappresentabile più vicino.
#
# Le operazioni successive possono propagare questi piccoli errori di
# arrotondamento: una coordinata matematicamente intera, ad esempio 18,
# può quindi risultare 17.99999999999999 dopo le trasformazioni.
#
# ULP (Unit in the Last Place) rappresenta la distanza tra
# due valori float consecutivi rappresentabili dalla macchina nella
# zona del numero considerato, ossia:
# ulp(x) = distanza tra x e il float rappresentabile successivo verso +∞
# = x_successivo - x.
# Tuttavia, l'errore accumulato durante le trasformazioni può essere
# maggiore di una singola ULP. Si usa quindi una tolleranza di 4 ULP per
# includere tale errore con un piccolo margine, evitando quindi che floor()
# assegni la coordinata erroneamente al pixel precedente.
#
# Dopo questa correzione si applica la seguente formalizzazione del pixel:
# floor(x) = i sse i <= x < i + 1.
def _pixel_index(value: float) -> int:
    """Return the index of the pixel that contains a coordinate.

    The pixel of index ``i`` is the interval ``[i, i + 1)``, so the index is
    the greatest integer not exceeding the coordinate. A value that differs
    from an integer by at most four ULP (units in the last place) is regarded
    as that integer. Most decimal numbers, such as 0.2, cannot be represented
    exactly by a binary float, and the operations, such as the transformation
    from world to canvas coordinates, add rounding errors: a coordinate that is
    mathematically an integer can therefore end up slightly below it.

    Parameters
    ----------
    value : float
        Coordinate along one axis of the canvas.

    Returns
    -------
    int
        Index of the pixel.

    Notes
    -----
    The reasons for the tolerance are given in the comments of the source code.

    Examples
    --------
    >>> _pixel_index(17.99999999999999)
    18
    >>> _pixel_index(17.9)
    17
    """

    nearest = round(value)

    if abs(value - nearest) <= 4 * ulp(value):
        value = nearest

    return floor(value)


def draw_line(canvas: Canvas, p1: Point, p2: Point,
              color: tuple[int, int, int]) -> None:
    """Draw a segment on the canvas, setting the pixels that it crosses.

    Each pixel of the canvas that the segment crosses is replaced by a pixel
    with intensity 1.0 and the given colour, overwriting the previous one. The
    pixels that contain ``p1`` and ``p2`` are always included, and a segment
    that degenerates to a point sets a single pixel.

    Parameters
    ----------
    canvas : Canvas
        Canvas to draw on.
    p1 : Point
        First extreme of the segment, in canvas coordinates.
    p2 : Point
        Second extreme of the segment, in canvas coordinates.
    color : tuple[int, int, int]
        Colour of the pixels, as the RGB channels.

    Notes
    -----
    The cost is linear in the number of pixels that the segment crosses.
    """

    dx = p2.x - p1.x
    dy = p2.y - p1.y

    # il segmento degenera in un punto
    if dx == 0 and dy == 0:
        canvas.set_pixel(_pixel_index(p1.x), _pixel_index(p1.y), color=color)
        return

    # idex i(x) of the pixel: floor(p1.x) = i iff i <= p1.x < i + 1
    # idex j(y) of the pixel: floor(p1.y) = j iff j <= p1.y < j + 1
    pixel_x, pixel_end_x = _pixel_index(p1.x), _pixel_index(p2.x)
    pixel_y, pixel_end_y = _pixel_index(p1.y), _pixel_index(p2.y)

    pixel_step_x = 1 if dx > 0 else -1 if dx < 0 else 0
    pixel_step_y = 1 if dy > 0 else -1 if dy < 0 else 0

    if pixel_step_x != 0:
        # first_border_x, cioè la coordinata x del primo bordo del pixel
        # contenente P_1, nella direzione in cui procede il segmento
        first_border_x = (float(pixel_x + 1) if pixel_step_x > 0
                          else float(pixel_x))

        # P(t) = P_1 + t(P_2 - P_1) => P_x(t) = p_1.x + t(dx)
        # quale valore deve avere t affinché la coordinata x di P(t)
        # sia esattamente first_border_x
        t_x = (first_border_x - p1.x) / dx

        # P_x(t) = p1.x + t(dx)
        # now P_x(t_b) - P_x(t_a) = (p1.x + t_b(dx)) - (p1.x + t_a(dx))   =>
        #
        # P_x(t_b) - P_x(t_a) = (t_b - t_a)dx   =>
        #
        # pixel_step_x = delta_t_x(dx)  with
        # P_x(t_b) - P_x(t_a) = pixel_step_x,  delta_t_x := t_b - t_a  =>
        #
        # delta_t_x = pixel_step_x / (dx)
        # but pixel_step_x is +1 if dx > 0 and -1 if dx < 0     =>
        # delta_t_x = 1 / |dx|
        delta_t_x = 1 / abs(dx)

    if pixel_step_x == 0 or pixel_x == pixel_end_x:
        t_x = inf

    if pixel_step_y != 0:
        first_border_y = (float(pixel_y + 1) if pixel_step_y > 0
                          else float(pixel_y))
        t_y = (first_border_y - p1.y) / dy
        delta_t_y = 1 / abs(dy)

    if pixel_step_y == 0 or pixel_y == pixel_end_y:
        t_y = inf

    # Un asse che ha raggiunto il proprio pixel finale non ha più bordi da
    # attraversare: il suo prossimo t viene posto a inf, così non partecipa
    # più al confronto. In tal modo il bordo che il segmento raggiunge in
    # t = 1 non viene attraversato sull'asse che ha già concluso.
    while True:
        canvas.set_pixel(pixel_x, pixel_y, color=color)

        if pixel_x == pixel_end_x and pixel_y == pixel_end_y:
            break

        # raggiungiamo prima il prossimo bordo verticale che il
        # prossimo bordo orizzontale, quindi cambiamo solamente pixel X e
        # facciamo avanzare solamente t_x al prossimo bordo verticale
        if t_x < t_y:
            pixel_x += pixel_step_x
            t_x = inf if pixel_x == pixel_end_x else t_x + delta_t_x

        # raggiungiamo prima il prossimo bordo orizzontale che il
        # prossimo bordo verticale, quindi cambiamo solamente pixel Y e
        # facciamo avanzare solamente t_y al prossimo bordo orizzontale
        elif t_y < t_x:
            pixel_y += pixel_step_y
            t_y = inf if pixel_y == pixel_end_y else t_y + delta_t_y
        else:
            pixel_x += pixel_step_x
            pixel_y += pixel_step_y
            t_x = inf if pixel_x == pixel_end_x else t_x + delta_t_x
            t_y = inf if pixel_y == pixel_end_y else t_y + delta_t_y


def get_rectangle_pixels(p1: Point, p2: Point) -> set[tuple[int, int]]:
    """Return the indices of the pixels covered by a rectangle.

    The rectangle is given by two opposite vertices, in any order. The result
    is a set that contains every pixel covered by the rectangle.

    Parameters
    ----------
    p1 : Point
        A vertex of the rectangle, in canvas coordinates.
    p2 : Point
        The vertex opposite to ``p1``, in canvas coordinates.

    Returns
    -------
    set[tuple[int, int]]
        The indices ``(x, y)`` of the pixels.
    """

    x1 = _pixel_index(p1.x)
    y1 = _pixel_index(p1.y)
    x2 = _pixel_index(p2.x)
    y2 = _pixel_index(p2.y)

    # in tal modo si adatta anche con l'inversione degli assi
    x_min, x_max = min(x1, x2), max(x1, x2)
    y_min, y_max = min(y1, y2), max(y1, y2)

    return {(x, y) for y in range(y_min, y_max + 1)
            for x in range(x_min, x_max + 1)}


def draw_rectangles(canvas: Canvas,
                    pixels: set[tuple[int, int]],
                    color: tuple[int, int, int],
                    border: bool) -> None:
    """Draw a group of rectangles, with or without its border.

    The group is given by the pixels that it covers, and may consist of
    separate parts. These covered pixels are set with intensity 1.0 and the
    given colour, overwriting the previous ones. The border consists of the
    covered pixels that are adjacent to an uncovered one, so it is one pixel
    wide.

    Parameters
    ----------
    canvas : Canvas
        Canvas to draw on.
    pixels : set[tuple[int, int]]
        Indices ``(x, y)`` of the pixels covered by the group, typically the
        union of the sets returned by ``get_rectangle_pixels``.
    color : tuple[int, int, int]
        Colour of the pixels, as the RGB channels.
    border : bool
        If ``True``, all the covered pixels are set. If ``False``, the border
        is left out: only the covered pixels whose eight adjacent pixels are
        all covered are set.
    """

    for x, y in pixels:
        # se border = false allora setto solo i pixel che non appartengono
        # al bordo, ossia quelli interni alla figura, unione dei rettangoli
        # della RectangleCollection, rappresentata in pixel
        if border or all((x + dx, y + dy) in pixels for dy in (-1, 0, 1)
                         for dx in (-1, 0, 1) if dx or dy):

            canvas.set_pixel(x, y, color=color)
