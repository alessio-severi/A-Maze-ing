# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Textual CSS of the menu.

This module provides ``CSS``, the stylesheet that ``MazeMenu`` assigns to its
class variable ``CSS``. It sets the style of the widgets of the menu, such as
colours, sizes and borders.
"""

CSS = """
    Screen {
        background: #1e1e1e 50%;
    }

    #layout {
        width: 100%;
        height: 100%;
        padding: 2;
        background: transparent;
        overflow-y: auto;
        overflow-x: auto;

        scrollbar-color: white 5%;
        scrollbar-color-hover: rgb(30, 120, 255);
        scrollbar-color-active: rgb(30, 120, 255);
        scrollbar-background: transparent;
        scrollbar-corner-color: rgb(24, 24, 24);
        scrollbar-background-hover: transparent;
        scrollbar-background-active: transparent;
        scrollbar-size-horizontal: 1;
        scrollbar-size-vertical: 1;
    }

    #menu {
        width: 72;
        min-width: 100%;
        height: auto;
        padding: 0 0 1 0;
        margin: 0 2 0 0;
        border: none;
        border-top: heavy rgb(30, 144, 255);
        background: transparent;
    }

    .title {
        text-style: bold;
        margin-bottom: 0;
        color: rgb(30, 144, 255);
    }

    Button {
        width: 21;
        height: 3;
        margin: 0 2;
        padding: 0;
        min-width: 0;

        text-style: bold;
        text-opacity: 100%;
        color: white;
        border: heavy transparent;
        background: transparent;
        background-tint: transparent;
        tint: transparent;
    }

    Button:hover {
        /*border-left: none;
        border-right: none;*/
        border-bottom: heavy rgb(30, 144, 255);
        color: white 60%;
    }

    Button:focus {
       color: white 60%;
    }

    #settings {
        width: 1fr;
        height: auto;
        padding: 0;
        margin: 0 4 0 3;
        min-width: 65;
    }

    .row {
        height: 3;
        align: left middle;
    }

    .label {
        width: 1fr;
        padding-top: 1;
        margin: 0 8 0 0;
    }

    Select {
        width: 30;
    }

    SelectOverlay {
        border: round rgb(30, 144, 255);
        background: #1e1e1e 70%;
    }

    SelectCurrent {
        border: round rgb(30, 144, 255);
        background: #1e1e1e 70%;
    }

    OptionList > .option-list--option-highlighted {
        background: rgb(30, 120, 255);
        color: #1e1e1e;
        padding: 0;
        margin: 0;
    }

    SelectOverlay > .option-list--option-hover {
        background: transparent;
        color: white;
    }

    TextArea {
        width: 100%;
        min-width: 65;
        height: 10;
        border: double rgb(30, 120, 255);
        background: transparent;
        margin: 2 4 2 2;
        padding: 1;
    }

    TextArea .text-area--cursor {
        background: $boost;
    }

    TextArea {
        pointer: default;
    }

    SelectCurrent {
        pointer: default;
    }

    """

__all__ = ["CSS"]
