# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Menu of the project, shown in the terminal.

This module provides ``MazeMenu``, the ``textual`` app that implements the
menu; ``settings``, the dictionary of the values of the settings, whose type
is ``MenuSettings``; and ``Message``, the type of the messages that the menu
displays.

In the menu the user can interact by choosing the settings and the action to
perform, and ``MazeMenu`` returns that action.
"""

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Static, Select, Button, TextArea
from textual.widgets.text_area import TextAreaTheme, Selection
from textual import events
from rich.text import Text
from rich.style import Style
from typing import TypedDict, Literal, overload, Any
from dataclasses import replace
from ._styles import CSS


SettingValue = str | bool | int
Setting = tuple[str, list[tuple[str, SettingValue]], SettingValue]
Message = tuple[str, bool] | tuple[()]


settings: "MenuSettings" = {
    "algorithm": "algebraic_traversal",
    "algorithm_path": "a_star",
    "show_path": True,
    "theme": "galaxy",
    "walls_width": 5,
    "pattern_texture": "vintage",
    "animation": 3,
    "animation_speed": 2,
}


class MenuSettings(TypedDict):
    """Settings chosen in the menu.

    Attributes
    ----------
    algorithm : str
        Generation algorithm of the maze: ``"algebraic_traversal"`` or
        ``"wilson"``.
    algorithm_path : str
        Search algorithm of the shortest path: ``"a_star"`` or ``"bfs"``.
    show_path : bool
        Whether the button "Generate Maze" renders the maze with its shortest
        path.
    theme : str
        The theme of the colours. It is a value of ``Theme``, where
        ``"custom"`` is the theme defined by the configuration file.
    walls_width : int
        Width of the walls. It is a value of ``StrokeWidth``.
    pattern_texture : str
        ``"vintage"`` or ``"futuristic"``, as in ``DisplaySettings``.
    animation : int
        Kind of animation of the button "Run Animation", as in
        ``manage_rendering``.
    animation_speed : int
        Speed of the animation. It is a value of ``AnimationSpeed``.
    """

    algorithm: str
    algorithm_path: str
    show_path: bool
    theme: str
    walls_width: int
    pattern_texture: str
    animation: int
    animation_speed: int


class MazeMenu(App[str]):
    """Menu to choose the settings and the action to perform.

    The menu shows the settings of ``MenuSettings``, the messages and three
    buttons: "Generate Maze" (key ``g``), "Run Animation" (key ``a``) and
    "Quit" (key ``q``). ``MazeMenu.run`` returns:

    * ``"show_path"`` after "Generate Maze", if the setting ``show_path`` is
      ``True``, and ``"show_maze"`` otherwise;
    * ``"run_animation"`` after "Run Animation";
    * ``"quit"`` after "Quit".

    The menu can be used with the mouse or with the keyboard: Tab moves the
    focus between the buttons, the settings and the messages; Enter presses
    the button in focus or opens the options of the setting in focus; the
    arrow keys move through the options, Enter chooses one and Escape closes
    the list without choosing.

    Parameters
    ----------
    message : list[Message]
        The messages to show, in order. Each is a pair of a text and a
        ``bool``: the text is shown without its ANSI escape sequences, in
        green if the ``bool`` is ``True`` (a success) and in red if it is
        ``False`` (an error). An empty tuple, or a pair with an empty text,
        is skipped.

    Notes
    -----
    The settings start from the values of ``settings``. "Generate Maze" and
    "Run Animation" store the chosen values in ``settings``, while "Quit"
    leaves it unchanged.
    """

    CSS = CSS

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("g", "generate", "Gen"),
        ("a", "animation", "Animate"),
    ]

    def __init__(self, message: list[Message]) -> None:
        self._message = message
        super().__init__()

    def compose(self) -> ComposeResult:
        """Yield the widgets of the menu.

        Yields
        ------
        Widget
            The widgets of the menu: the title, the buttons, the settings
            and the messages.
        """

        with Vertical(id="layout"):

            yield Static("A-MAZE-ING", classes="title")
            with Horizontal(classes="row", id="menu"):

                yield Button("Generate Maze", id="generate")
                yield Button("Run Animation", id="animation")
                yield Button("Quit", id="quit")

            with Vertical(id="settings"):

                _settings: list[Setting] = [
                    (
                        "Algorithm for the Maze",
                        [("Wilson", "wilson"),
                         ("Algebraic Traversal", "algebraic_traversal")],
                        settings["algorithm"],
                    ),
                    (
                        "Algorithm for the Solver",
                        [("A*", "a_star"), ("BFS", "bfs")],
                        settings["algorithm_path"],
                    ),
                    (
                        "Show Shortest Path in 'Generate Maze'",
                        [("Yes", True), ("No", False)],
                        settings["show_path"],
                    ),
                    (
                        "Maze Theme",
                        [("Galaxy", "galaxy"),
                         ("Cyberpunk", "cyberpunk"),
                         ("Ariadne", "ariadne"),
                         ("Nova", "nova"),
                         ("Giverny", "giverny"),
                         ("Atlantis", "atlantis"),
                         ("Neurodiktyon", "neurodiktyon"),
                         ("Custom", "custom")
                         ],
                        settings["theme"],
                    ),
                    (
                        "Wall Width",
                        [("1:" + str(n), n) for n in (1, 3, 5, 7, 9)],
                        settings["walls_width"],
                    ),
                    (
                        "42 Pattern Texture",
                        [("Vintage", "vintage"),
                         ("Futuristic", "futuristic")],
                        settings["pattern_texture"],
                    ),
                    (
                        "Animation Mode in 'Run Animation'",
                        [(str(n), n) for n in range(1, 4)],
                        settings["animation"],
                    ),
                    (
                        "Animation Speed",
                        [(str(n), n) for n in range(1, 6)],
                        settings["animation_speed"],
                    ),
                ]

                for index, (label, options, value) in enumerate(_settings):
                    with Horizontal(classes="row"):
                        yield Static(label, classes="label")
                        yield Select(
                            options,
                            value=value,
                            allow_blank=False,
                            id=f"setting_{index}",
                        )

            yield Messages(
                theme="css",
                read_only=True,
                show_line_numbers=True,
                soft_wrap=True,
                id="messages"
            )

    def on_mount(self) -> None:
        """Insert the messages in ``Messages`` and highlight them.

        The method registers and sets the ``TextAreaTheme`` that gives the
        highlights of the successes and of the errors their colours.
        """

        messages = self.query_one("#messages", TextArea)

        # base è l'oggetto TextAreaTheme a partire del tema "css" definito
        # nella 'TextArea'
        base = TextAreaTheme.get_builtin_theme("css")

        if base is not None:
            # viene registrato un nuovo oggetto 'TextAreaTheme' a partire dal
            # precedente 'base' tramite 'replace' di 'dataclasses'
            # (sostituendo i campi specificati con i nuovi valori), il quale
            # quindi avrà nome 'messages' e mappa 'syntax_styles' come segue:
            messages.register_theme(
                replace(base, name="messages", syntax_styles={
                    **base.syntax_styles,
                    "ok": Style(color="rgb(152, 255, 152)"),
                    "err": Style(color="rgb(255, 35, 65)")
                    }))

            # assegnazione del tema 'messages' precedentemente registrato
            messages.theme = "messages"

        spans = []
        for pair in self._message:
            if pair and pair[0]:

                # Restituisce la posizione della fine del testo associata
                # all'oggetto di tipo 'Document' relativo a 'messages' in
                # formato tuple[int, int], che rappresentano:
                # (indice dell'ultima riga, lunghezza dell'ultima riga
                # in caratteri).
                start = messages.document.end

                # Inserisce il testo in pair[0] nella TextArea 'message' e
                # restituisce la nuova posizione finale al termine della
                # modifica, relativa all'inserimento del testo, sempre in
                # formato:
                # (indice dell'ultima riga, lunghezza dell'ultima riga
                # in caratteri).
                end = messages.insert(Text.from_ansi(pair[0]).plain,
                                      location=start).end_location

                spans.append((start, end, "ok" if pair[1] else "err"))

        # applicazione degli highlights
        for (row0, len_row0), (row1, len_row1), name in spans:
            for row in range(row0, row1 + 1):

                line = messages.document[row]

                messages._highlights[row].append((
                    len(line[:len_row0].encode()) if row == row0 else 0,
                    (len(line[:len_row1].encode()) if row == row1
                     else len(line.encode())),
                    name,
                ))

        messages.refresh()

    def on_text_area_selection_changed(self, event: TextArea.SelectionChanged
                                       ) -> None:
        """Keep the cursor of the text area at the end of its text."""

        end = event.text_area.document.end
        if event.selection != Selection.cursor(end):
            event.text_area.move_cursor(end)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Exit the menu with the action of the button pressed."""

        match event.button.id:
            case "generate":
                self._update_settings()
                self.exit("show_path" if settings["show_path"]
                          else "show_maze")

            case "animation":
                self._update_settings()
                self.exit("run_animation")
            case "quit":
                self.exit("quit")

    @overload
    def _selected(self, index: Literal[0, 1, 3, 5]) -> str:
        ...

    @overload
    def _selected(self, index: Literal[2]) -> bool:
        ...

    @overload
    def _selected(self, index: Literal[4, 6, 7]) -> int:
        ...

    def _selected(self, index: int) -> Any:
        """Return the value selected in the setting at position ``index``.

        Returns
        -------
        str | bool | int
            The value of the selected option; its type depends on ``index``.
        """

        return self.query_one(f"#setting_{index}", Select).value

    def _update_settings(self) -> None:
        """Store the values selected in the menu in ``settings``."""

        settings.update({
            "algorithm": self._selected(0),
            "algorithm_path": self._selected(1),
            "show_path": self._selected(2),
            "theme": self._selected(3),
            "walls_width": self._selected(4),
            "pattern_texture": self._selected(5),
            "animation": self._selected(6),
            "animation_speed": self._selected(7),
        })

    async def action_quit(self) -> None:
        """Exit the menu as the button "Quit" does.

        It is bound to the key ``q``.
        """

        self.exit("quit")

    def action_generate(self) -> None:
        """Exit the menu as the button "Generate Maze" does.

        It is bound to the key ``g``.
        """

        self._update_settings()
        self.exit("show_path" if settings["show_path"] else "show_maze")

    def action_animation(self) -> None:
        """Exit the menu as the button "Run Animation" does.

        It is bound to the key ``a``.
        """

        self._update_settings()
        self.exit("run_animation")


class Messages(TextArea):
    """Text area that shows the messages of the menu, like a terminal log.

    ``MazeMenu`` creates it read-only. The cursor always stays at the end of
    the text, with no text selected: the mouse does not move it, and neither
    do the keys that move it by one character, one line or one page. The
    other movements are undone by ``MazeMenu.on_text_area_selection_changed``.

    Notes
    -----
    The parameter ``select`` of the actions is not used, but it must match
    the signature of ``TextArea``.
    """

    # 'Messages' estende 'TextArea' per disattivare la sua interazione
    # col mouse (spostamento del cursore, selezione).
    #
    # Textual consegna un evento a tutti i gestori definiti lungo la catena di
    # ereditarietà della classe dell'oggetto che lo riceve, dalla più specifica
    # alla più generale (ordine MRO, Method Resolution Order). Per un oggetto
    # di classe 'Messages' la catena è:
    #     Messages -> TextArea -> ScrollView -> ScrollableContainer -> Widget
    #     -> DOMNode -> MessagePump -> object
    # e i gestori di 'MouseDown' sono, in quest'ordine:
    # 'Messages.on_mouse_down', 'TextArea._on_mouse_down' e
    # 'Widget._on_mouse_down'.
    #
    # 'event.prevent_default()' imposta il flag '_no_default_action'
    # dell'evento.
    # Il dispatcher lo controlla prima di passare a ciascuna classe successiva
    # della catena e, se è attivo, la interrompe: i gestori delle classi base
    # (l'azione predefinita) non vengono eseguiti.
    #
    # Non impedisce invece la propagazione (bubbling) dell'evento dall'oggetto
    # ai suoi contenitori nell'albero dei widget (ad esempio 'Vertical',
    # 'Screen', 'App'), che si ottiene con 'event.stop()'.
    #
    # 'TextArea._on_mouse_down', qui soppresso, eseguirebbe:
    #   - calcolo della posizione (riga, colonna) del documento cliccata;
    #   - 'self.selection = Selection.cursor(target)': sposta il cursore,
    #      emette 'SelectionChanged' e ridisegna il widget;
    #   - 'self._selecting = True': abilita l'estensione della selezione in
    #     '_on_mouse_move' (trascinamento);
    #   - 'self.capture_mouse()': inoltra gli eventi del mouse al widget anche
    #     fuori dal suo bordo;
    #   - 'self._pause_blink(visible=False)': sospende il lampeggio del
    #     cursore;
    #   - 'self.history.checkpoint()': inserisce un punto nello storico (undo).
    #
    # 'Widget._on_mouse_down' inoltra l'evento ai link azione '@mouse.down' del
    # markup, non utilizzati in questo widget. Il focus non viene impedito.
    #
    # Verificato con Textual 8.2.8.
    def on_mouse_down(self, event: events.MouseDown) -> None:
        """Prevent the mouse from moving the cursor or selecting text."""

        event.prevent_default()

    # Invariante: in `Messages` il cursore occupa sempre la posizione
    # `document.end` e non esiste alcun testo selezionato.
    #
    # Le azioni di movimento del cursore (frecce e pagina su/giù, comprese
    # le varianti con Maiusc) sono ridefinite come operazioni nulle: i tasti
    # restano associati, ma la loro pressione non modifica lo stato. Di
    # conseguenza la selezione non cambia, `SelectionChanged` non viene
    # emesso e si evita la sequenza "spostamento del cursore + ripristino
    # in `on_text_area_selection_changed`", percepita come sfarfallio.
    #
    # Il parametro `select` non è utilizzato, ma deve restare: la firma deve
    # coincidere con quella di `TextArea`, e le varianti con Maiusc
    # richiamano la stessa azione con `select=True`.
    #
    # La copertura è volutamente parziale: sono ridefiniti solo i movimenti
    # più frequenti. Gli altri (ad esempio Ctrl+sinistra) possono ancora
    # modificare la selezione; vengono ricondotti all'invariante da
    # `on_text_area_selection_changed`, che resta come rete di sicurezza.
    # Per coprire un ulteriore movimento è sufficiente ridefinire la
    # corrispondente `action_*`.
    #
    # Verificato con Textual 8.2.8.
    def action_cursor_up(self, select: bool = False) -> None:
        """Do not move the cursor up."""

        ...

    def action_cursor_down(self, select: bool = False) -> None:
        """Do not move the cursor down."""

        ...

    def action_cursor_left(self, select: bool = False) -> None:
        """Do not move the cursor to the left."""

        ...

    def action_cursor_right(self, select: bool = False) -> None:
        """Do not move the cursor to the right."""

        ...

    def action_cursor_page_up(self) -> None:
        """Do not move the cursor up by a page."""

        ...

    def action_cursor_page_down(self) -> None:
        """Do not move the cursor down by a page."""

        ...
