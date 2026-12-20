![Score](https://img.shields.io/badge/Score-125%2F100-brightgreen)

*Questo progetto è stato creato nell'ambito del curriculum di 42 da aseveri,
elvigonz.*

# A-Maze-ing

A-Maze-ing è un progetto del curriculum di 42. Il subject richiede un programma
Python che legga un file di configurazione con alcune chiavi obbligatorie e
generi un labirinto casuale, riproducibile tramite un seed, con un ingresso
e un'uscita che siano celle diverse e con un pattern "42" formato da celle
chiuse non visitabili. Se `PERFECT=True` il labirinto deve essere perfetto
(con un solo cammino tra l'ingresso e l'uscita); se `PERFECT=False` (il valore
predefinito), deve essere una tavola utilizzabile direttamente da un gioco
in stile Pac-Man.

Il programma deve scrivere il labirinto in un file con una rappresentazione
esadecimale dei muri, seguita dall'ingresso, dall'uscita e da un cammino
minimo dall'ingresso all'uscita. Deve inoltre visualizzare il labirinto, con
un rendering ASCII nel terminale o con una visualizzazione grafica che usa
la libreria MiniLibX (MLX), e con interazioni dell'utente: almeno per generare
un nuovo labirinto, mostrare o nascondere il cammino minimo dall'ingresso
all'uscita, cambiare i colori dei muri e, come nell'esempio del subject, uscire
dal programma con un comando proprio, senza interromperlo.

La generazione del labirinto deve essere una classe (per esempio
`MazeGenerator`) di un modulo standalone che si possa importare in progetti
futuri e installare con pip da un unico file, di nome `mazegen-*`, nella radice
del repository. Il modulo deve dare accesso alla struttura del labirinto e
ad almeno una soluzione.

## Indice

* [Descrizione](#descrizione)
* [Istruzioni](#istruzioni)
* [File di configurazione](#file-di-configurazione)
* [Uso del programma](#uso-del-programma)
* [Gestione degli errori](#gestione-degli-errori)
* [Struttura del progetto](#struttura-del-progetto)
* [Algoritmi](#algoritmi)
* [File di output](#file-di-output)
* [Codice riutilizzabile](#codice-riutilizzabile)
* [Il pacchetto mazegen](#il-pacchetto-mazegen)
* [Controlli di qualità del progetto](#controlli-di-qualità-del-progetto)
* [Gestione del team e del progetto](#gestione-del-team-e-del-progetto)
* [Risorse](#risorse)
* [Licenza del progetto](#licenza-del-progetto)

## Descrizione

A-Maze-ing è un'applicazione completa per il terminale, scritta in Python,
che legge un file di configurazione, genera, risolve e visualizza labirinti,
e li scrive in un file di output. È organizzata in componenti riutilizzabili:
tre pacchetti standalone, `mazegen`, per la generazione e la risoluzione dei
labirinti, `graphics`, per creare figure nel terminale, e `graphics_utils`, un
pacchetto che aggiunge funzionalità a `graphics`. I labirinti sono casuali, ma
lo stesso seed dà sempre la stessa sequenza di labirinti.

![Quattro labirinti disegnati nel terminale](docs/examples.png)

*Schermate di quattro labirinti disegnati nel terminale, con i temi Galaxy e
Cyberpunk (in alto) e Atlantis e Ariadne (in basso). Anche la larghezza dei
muri e la trama del pattern "42" si scelgono dal menu.*

### Funzionalità

* File di configurazione con le sei chiavi del subject e chiavi aggiuntive per
  il disegno e l'animazione; un file non valido produce un messaggio di errore
  e lo stato di uscita 1 (vedere
  [File di configurazione](#file-di-configurazione)).
* Menu interattivo e responsive, usato con il mouse o con la tastiera, per
  avviare le azioni e scegliere le impostazioni; si adatta alle dimensioni del
  terminale (vedere [Uso del programma](#uso-del-programma)).
* Due algoritmi di generazione, scelti dal menu: l'*Algebraic Traversal*, un
  algoritmo personale, e l'algoritmo di Wilson (vedere
  [Generazione](#generazione)).
* Labirinti perfetti (`PERFECT=True`: un solo cammino tra ingresso e uscita) e
  imperfetti (`PERFECT=False`: una tavola per un gioco in stile Pac-Man, con
  cicli, senza aree aperte 3 x 3 e senza vicoli ciechi tranne quelli del
  pattern). Vedere
  [Labirinti perfetti e imperfetti](#labirinti-perfetti-e-imperfetti).
* Il pattern "42", disegnato con celle chiuse non visitabili al centro del
  labirinto (vedere [Il pattern 42](#il-pattern-42)).
* Due algoritmi di risoluzione, scelti dal menu: ricerca in ampiezza e A*
  (vedere [Risoluzione](#risoluzione)).
* Visualizzazione nel terminale, senza alcuna libreria grafica: il labirinto è
  disegnato in una figura da `graphics`, un pacchetto standalone del progetto
  per creare figure statiche, animate e interattive nel terminale (vedere
  [Codice riutilizzabile](#codice-riutilizzabile) e
  [Dimensione del terminale](#dimensione-del-terminale)).
* Tre tipi di animazione, scelti dal menu: la generazione del labirinto, la
  ricerca del cammino minimo dall'ingresso all'uscita, o entrambe (vedere
  [Impostazioni del menu](#impostazioni-del-menu)); interattive tramite comandi
  da tastiera: pausa, ripresa e visualizzazione dell'ultimo frame (vedere
  [Comandi da tastiera mentre un labirinto è
  visualizzato](#comandi-da-tastiera-mentre-un-labirinto-è-visualizzato)); con
  cinque velocità, scelte dal menu, e un numero di immagini al secondo target,
  impostato nel file di configurazione (vedere [Impostazioni del
  menu](#impostazioni-del-menu) e [Chiavi](#chiavi)).
* Otto temi di colore, sette predefiniti e uno definito nel file di
  configurazione (vedere [Temi](#temi)).
* Impostazioni di disegno: cinque spessori dei muri e due texture del pattern
  "42", scelti dal menu (vedere
  [Impostazioni del menu](#impostazioni-del-menu)), e il formato della figura e
  i padding, impostati nel file di configurazione (vedere
  [Modalità restrict: i valori ammessi](#restrict-mode)).
* File di output nel formato del subject, con l'ingresso, l'uscita e un cammino
  minimo dall'ingresso all'uscita (vedere [File di output](#file-di-output)).

Le funzionalità sono qui solo presentate: il codice è documentato tramite
docstring in stile NumPy, che descrivono in dettaglio l'implementazione e il
funzionamento dei componenti. Sono controllate con Ruff (vedere
[Controlli di qualità del progetto](#controlli-di-qualità-del-progetto)).

## Istruzioni

### Requisiti

* Python 3.10 o successivo. Il Makefile crea gli ambienti virtuali con
  `python3`, nelle regole `install`, `build-package`, `test-package` e
  `run-with-package`; le altre regole usano gli ambienti già creati. Per
  usare un'altra versione, aggiungere `PYTHON=python3.13` (per esempio) al
  comando:

  ```sh
  make install PYTHON=python3.13
  ```

  oppure impostarla una sola volta per tutta la sessione del terminale:

  ```sh
  export PYTHON=python3.13
  ```
* `make` e `bash`, per usare il Makefile (macOS e Linux; su Windows usare WSL
  o i comandi manuali qui sotto).
* Un terminale che supporti i colori a 24 bit e sia abbastanza grande per il
  labirinto: vedere [Dimensione del terminale](#dimensione-del-terminale).
* Le librerie elencate in `requirements.txt` (`textual`, `rich` e
  `typing_extensions`), installate in un ambiente virtuale da `make install`.

### Installare ed eseguire

```sh
make install     # crea .venv e installa le librerie e gli strumenti
make run         # esegue l'applicazione con config.txt
```

`make run` è una forma abbreviata di `python a_maze_ing.py config.txt`
nell'ambiente virtuale `.venv`. Per usare un altro file di configurazione (un
percorso relativo viene risolto dalla cartella radice del progetto):

```sh
make run CONFIG=altro.txt
```

Lo stesso, senza `make`:

```sh
python3 -m venv .venv
source .venv/bin/activate        # su Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python a_maze_ing.py config.txt
```

Le altre regole del Makefile sono elencate da `make`, senza argomenti.

<table>
  <tr><th>Regola</th><th>Cosa fa</th></tr>
  <tr><td><code>make install</code></td>
      <td>Crea <code>.venv</code> e installa le librerie dell'applicazione e
          gli strumenti di sviluppo.</td></tr>
  <tr><td><code>make run</code></td>
      <td>Esegue l'applicazione con <code>CONFIG</code> (predefinito
          <code>config.txt</code>).</td></tr>
  <tr><td><code>make debug</code></td>
      <td>Esegue l'applicazione sotto <code>pdb</code>, ferma alla prima
          riga.</td></tr>
  <tr><td><code>make lint</code></td>
      <td>flake8 e mypy con le opzioni che chiede il subject.</td></tr>
  <tr><td><code>make lint-strict</code></td>
      <td>flake8 e <code>mypy --strict</code>.</td></tr>
  <tr><td><code>make check</code></td>
      <td><code>lint-strict</code>, poi Ruff sui docstring e pytest (che
          esegue anche gli esempi nei docstring).</td></tr>
  <tr><td><code>make build-package</code></td>
      <td>Costruisce <code>mazegen-1.2.0.tar.gz</code> in
          <code>dist/</code>, in un ambiente a parte,
          <code>.venv-mazegen</code>.</td></tr>
  <tr><td><code>make test-package</code></td>
      <td>Costruisce l'archivio, lo installa ed esegue i controlli sulla
          cartella estratta.</td></tr>
  <tr><td><code>make run-with-package</code></td>
      <td>Costruisce l'archivio ed esegue l'applicazione con il pacchetto
          installato (vedere sotto).</td></tr>
  <tr><td><code>make clean</code>, <code>make fclean</code></td>
      <td>Eliminano le cache; <code>fclean</code> elimina anche ogni ambiente
          virtuale.</td></tr>
</table>

### Eseguire l'applicazione con il pacchetto installato

Nel repository l'applicazione importa la cartella `mazegen` dalla cartella
radice del progetto. Per verificare che funzioni anche con `mazegen` installato
dall'archivio, come lo avrebbe chi usa il pacchetto, si usano due ambienti
virtuali: uno per costruire l'archivio e uno, nuovo, per installarlo insieme
alle librerie dell'applicazione ed eseguire l'applicazione da una copia che
non contiene la cartella `mazegen`. Il Makefile esegue tutti i passi con un
comando:

```sh
make run-with-package
```

Lo stesso, passo per passo, dalla cartella radice del progetto:

```sh
# 1. Costruire l'archivio mazegen-1.2.0.tar.gz in dist/
python3 -m venv .venv-mazegen
source .venv-mazegen/bin/activate
pip install build==1.6.1
python -m build --sdist
rm -rf mazegen.egg-info
deactivate

# 2. Una copia dell'applicazione SENZA la cartella mazegen
mkdir -p run/app
cp -R a_maze_ing.py theme.py graphics graphics_utils menu nio config.txt \
   run/app

# 3. Un secondo ambiente, nuovo: l'archivio e le librerie insieme
python3 -m venv run/.venv
source run/.venv/bin/activate
pip install dist/mazegen-1.2.0.tar.gz -r requirements.txt

# 4. Controllare da dove Python importa mazegen, poi eseguire l'applicazione
cd run/app
python -I -c "import mazegen; print(mazegen.__file__)"
python a_maze_ing.py config.txt
```

Il percorso stampato dal controllo deve trovarsi all'interno di `run/.venv`, in
`site-packages`: la copia in `run/app` non ha la cartella `mazegen`, quindi
Python può trovare solo il pacchetto installato. Alla fine si elimina la
cartella `run`.

Per costruire e controllare solo il pacchetto, senza
l'applicazione, si usa `make test-package`; i dettagli sono in
[Il pacchetto mazegen](#il-pacchetto-mazegen).

## File di configurazione

L'applicazione legge un file di configurazione indicato sulla riga di comando
(`python a_maze_ing.py config.txt`). Un file predefinito, `config.txt`, è
nella cartella radice del repository. Un percorso relativo viene risolto a
partire dalla cartella radice del progetto, non dalla directory corrente.

### Formato

* Una coppia `CHIAVE=VALORE` per riga, con un solo `=`: non sono ammessi spazi
  subito prima o subito dopo il `=`, perché diventerebbero parte della chiave
  o del valore. Gli spazi prima della chiave e dopo il valore sono ignorati,
  quindi una riga può essere indentata o terminare con spazi.
* Un `#` inizia un commento, che arriva fino a fine riga (può seguire una
  coppia). Le righe vuote sono ignorate.
* Ogni chiave elencata sotto è **obbligatoria**: una chiave mancante è un
  errore. Anche una chiave sconosciuta è un errore. Se una chiave compare più
  volte, si usa l'ultimo valore.
* Chiavi e valori distinguono maiuscole e minuscole.
* Se il file non è valido, l'applicazione scrive l'errore sullo standard
  error, in rosso, e termina con stato di uscita 1.

Le sei chiavi del subject descrivono il labirinto; le altre sono chiavi
aggiuntive per il disegno e l'animazione.

### Chiavi

<table>
  <tr><th>Chiave</th><th>Significato</th><th>Valori ammessi</th>
      <th>In <code>config.txt</code></th></tr>
  <tr><th colspan="4">Labirinto (chiavi del subject)</th></tr>
  <tr><td><code>WIDTH</code></td><td>Larghezza del labirinto, in celle.</td>
      <td>Un intero da 1 a 500.</td><td><code>45</code></td></tr>
  <tr><td><code>HEIGHT</code></td><td>Altezza del labirinto, in celle.</td>
      <td>Un intero da 1 a 500.</td><td><code>25</code></td></tr>
  <tr><td><code>ENTRY</code></td>
      <td>Cella dell'ingresso, come <code>x,y</code>: <code>x</code> conta le
          colonne da sinistra e <code>y</code> le righe dall'alto, entrambe
          da 0.</td>
      <td>Due interi separati da una virgola, dentro il labirinto, diversi
          da <code>EXIT</code> e non su una cella del pattern 42.</td>
      <td><code>4,20</code></td></tr>
  <tr><td><code>EXIT</code></td><td>Cella dell'uscita, allo stesso modo.</td>
      <td>Come <code>ENTRY</code>.</td><td><code>39,2</code></td></tr>
  <tr><td><code>OUTPUT_FILE</code></td>
      <td>File in cui si salva il labirinto (vedere
          <a href="#file-di-output">File di output</a>). Un percorso relativo
          viene risolto dalla cartella radice del progetto; un file esistente
          viene sovrascritto e la sua cartella deve esistere.</td>
      <td>Un percorso che termina con <code>.txt</code>.</td>
      <td><code>maze.txt</code></td></tr>
  <tr><td><code>PERFECT</code></td>
      <td>Tipo di labirinto: perfetto (un solo cammino tra due celle) o
          imperfetto (con cicli, vedere
          <a href="#labirinti-perfetti-e-imperfetti">Labirinti perfetti e
          imperfetti</a>).</td>
      <td><code>True</code> o <code>False</code>. Un labirinto imperfetto
          richiede almeno 2 righe, 2 colonne e 6 celle.</td>
      <td><code>False</code></td></tr>
  <tr><th colspan="4">Chiavi aggiuntive: generazione e animazione</th></tr>
  <tr><td><code>SEED</code></td>
      <td>Seed dei numeri casuali: lo stesso seed e le stesse azioni danno la
          stessa sequenza di labirinti.</td>
      <td>Un intero.</td><td><code>42</code></td></tr>
  <tr><td><code>FPS</code></td>
      <td>Numero di immagini al secondo a cui puntano le animazioni (il
          numero di immagini al secondo effettivamente raggiunto dipende da
          questo obiettivo e dalla velocità di esecuzione del programma).</td>
      <td>Un intero maggiore di 0.</td><td><code>50</code></td></tr>
  <tr><th colspan="4">Chiavi aggiuntive: disegno (modalità restrict, vedere
      sotto)</th></tr>
  <tr><td><code>FIGURE_SIZE</code></td>
      <td>Formato della figura: il rapporto tra la sua larghezza e la sua
          altezza.</td>
      <td>Un nome della <a href="#figure_size">tabella sotto</a>.</td>
      <td><code>LARGE</code></td></tr>
  <tr><td><code>PADDING_TOP</code>, <code>PADDING_BOTTOM</code>,
          <code>PADDING_LEFT</code>, <code>PADDING_RIGHT</code></td>
      <td>Padding dell'area di disegno, in unità del lato di una cella.</td>
      <td>Uno dei <a href="#padding_">valori sotto</a>.</td>
      <td><code>0.2</code></td></tr>
  <tr><td><code>FIGURE_COLOR</code></td><td>Colore dello sfondo.</td>
      <td rowspan="6">Un nome della <a href="#colors">tabella dei colori</a>. I
          colori degli elementi disegnati devono essere tutti diversi
          (vedere <a href="#colors">Colori</a>).</td>
      <td><code>GT_DARK</code></td></tr>
  <tr><td><code>WALLS_COLOR</code></td><td>Colore dei muri.</td>
      <td><code>GT_GREEN</code></td></tr>
  <tr><td><code>PATTERN_42_COLOR</code></td><td>Colore del pattern 42.</td>
      <td><code>IVORY</code></td></tr>
  <tr><td><code>PATH_COLOR</code></td><td>Colore del cammino minimo.</td>
      <td><code>GT_LIME</code></td></tr>
  <tr><td><code>ENTRY_COLOR</code></td><td>Colore della cella d'ingresso.</td>
      <td><code>GOLD</code></td></tr>
  <tr><td><code>EXIT_COLOR</code></td><td>Colore della cella d'uscita.</td>
      <td><code>CORAL</code></td></tr>
</table>

I sei colori definiscono il tema *Custom* della figura che contiene il
labirinto; gli altri sette temi hanno colori predefiniti (vedere
[Temi](#temi)).

### Il pattern 42

Il labirinto contiene un "42" costituito da celle chiuse, posto al centro.
Serve un labirinto di almeno 11 colonne e 7 righe: in uno più piccolo
l'applicazione scrive un messaggio di errore, aspetta tre secondi e prosegue
senza il pattern. L'ingresso e l'uscita non possono trovarsi sulle celle del
pattern.

![Altri tre labirinti disegnati nel terminale](docs/examples_2.png)

*Schermate di altri tre labirinti disegnati nel terminale, con i temi Nova e
Giverny (in alto) e Neurodiktyon (in basso). Il labirinto dell'ultimo è largo
il doppio degli altri e il suo "Wall Width" è 1:1.*

### Esempio

Il file di configurazione predefinito, `config.txt`:

```
# A-Maze-ing configuration file.
#
# One KEY=VALUE pair per line, with a single "=" and no space immediately
# before or after it. Spaces at the start and at the end of a line are
# ignored. A "#" starts a comment, which runs to the end of the line. Every
# key below is mandatory. The keys and their accepted values are described in
# README.md.

# [BASIC_CONFIG]

# Size of the maze, in cells: integers from 1 to 500.
WIDTH=45
HEIGHT=25

# Entry and exit as x,y: x counts the columns from the left and y the rows
# from the top, both from 0. They must be different, inside the maze and not
# on a cell of the 42 pattern.
ENTRY=4,20
EXIT=39,2

# Output file: a path that ends in .txt. An existing file is overwritten.
OUTPUT_FILE=maze.txt

# True: perfect maze (one path between two cells). False: maze with cycles,
# usable as a board for a Pac-Man-like game.
PERFECT=False

# Seed of the random numbers (integer): the same seed and the same actions
# give the same sequence of mazes.
SEED=42

# Target number of images per second of the animations (integer above 0; the
# number of images per second actually reached depends on this target and on
# the speed of execution of the program).
FPS=50

# Format of the figure and padding of the drawing area: the accepted values
# are listed in README.md.
FIGURE_SIZE=LARGE
PADDING_TOP=0.2
PADDING_BOTTOM=0.2
PADDING_LEFT=0.2
PADDING_RIGHT=0.2

# Example of a maze too small for the 42 pattern, which needs at least 11
# columns and 7 rows: the application reports it and goes on without the
# pattern. To try it, replace the keys above with:
#   WIDTH=3
#   HEIGHT=2
#   ENTRY=0,1
#   EXIT=0,0

# [CUSTOM_THEME]

# Colours of the theme "Custom" of the figure: names of the colour table in
# README.md. The colours of the elements drawn must be all different.
FIGURE_COLOR=GT_DARK
WALLS_COLOR=GT_GREEN
PATTERN_42_COLOR=IVORY
PATH_COLOR=GT_LIME
ENTRY_COLOR=GOLD
EXIT_COLOR=CORAL
```

<a id="restrict-mode"></a>

### Modalità restrict: i valori ammessi

Le chiavi del disegno sono controllate nella *modalità restrict* del
pacchetto `graphics`: le dimensioni, i colori e gli altri parametri del
disegno devono appartenere a elenchi fissi (i preset di `graphics_utils`) e
ogni altro valore è un errore. L'errore compare nel menu quando si disegna il
labirinto; il file di output viene scritto comunque. Questi sono gli elenchi,
con un campione di ogni colore.

<a id="figure_size"></a>

#### `FIGURE_SIZE`

`FIGURE_SIZE` fissa il formato della figura, cioè il rapporto tra
la sua larghezza e la sua altezza, per esempio 8:5 per `LARGE`.
La dimensione con cui la figura viene disegnata non è fissata da
`FIGURE_SIZE`: è determinata dal labirinto e da "Wall Width" (vedere
[Dimensione del terminale](#dimensione-del-terminale)).

<table>
  <tr><th colspan="2">Orizzontali</th><th colspan="2">Verticali</th>
      <th colspan="2">Quadrate</th></tr>
  <tr><th>Valore</th><th>Rapporto</th><th>Valore</th><th>Rapporto</th>
      <th>Valore</th><th>Rapporto</th></tr>
  <tr><td><code>SMALL</code></td><td align="center">4:3</td>
      <td><code>PORTRAIT_SMALL</code></td><td align="center">3:4</td>
      <td><code>SQUARE_SMALL</code></td><td align="center">4:4</td></tr>
  <tr><td><code>MEDIUM</code></td><td align="center">6:4</td>
      <td><code>PORTRAIT_MEDIUM</code></td><td align="center">4:6</td>
      <td><code>SQUARE_MEDIUM</code></td><td align="center">6:6</td></tr>
  <tr><td><code>LARGE</code></td><td align="center">8:5</td>
      <td><code>PORTRAIT_LARGE</code></td><td align="center">5:8</td>
      <td><code>SQUARE_LARGE</code></td><td align="center">8:8</td></tr>
  <tr><td><code>EXTRA_LARGE</code></td><td align="center">10:6</td>
      <td><code>PORTRAIT_EXTRA_LARGE</code></td><td align="center">6:10</td>
      <td></td><td></td></tr>
</table>

Le proporzioni del labirinto si mantengono qualunque sia il formato della
figura. Se il formato della figura non coincide con quello del labirinto con
i suoi padding, `(WIDTH + PADDING_LEFT + PADDING_RIGHT) :
(HEIGHT + PADDING_TOP + PADDING_BOTTOM)`,
lungo un asse il labirinto non riempie la figura e lo spazio rimanente è
distribuito tramite due margini uguali, uno per lato, grazie al settaggio
interno dell'aspetto `equal` di `Axes` in `graphics` che l'applicazione usa.
Non ci sono margini se i due formati coincidono; altrimenti crescono con
la differenza tra i formati. Per un dato labirinto, è dunque `FIGURE_SIZE` a
determinare i margini.

<a id="padding_"></a>

#### `PADDING_TOP`, `PADDING_BOTTOM`, `PADDING_LEFT`, `PADDING_RIGHT`

Il padding dell'area di disegno: la distanza tra il labirinto e ciascun bordo
dell'area di disegno, in unità del lato di una cella. I valori ammessi sono i
multipli di `0.2` da `0` a `2`:

<table>
  <tr><td><code>0</code></td><td><code>0.2</code></td><td><code>0.4</code></td>
      <td><code>0.6</code></td><td><code>0.8</code></td><td><code>1</code></td>
      <td><code>1.2</code></td><td><code>1.4</code></td>
      <td><code>1.6</code></td><td><code>1.8</code></td><td><code>2</code></td>
      </tr>
</table>

<a id="colors"></a>

#### Colori

Nel file di configurazione i valori delle sei chiavi `*_COLOR` devono essere
uno dei nomi della tabella seguente, ossia un alias che facilita la scrittura
del colore: i valori RGB ed esadecimale della tabella sono dati solo a titolo
informativo e non sono valori validi per le chiavi.

Oltre all'appartenenza a questa tabella, richiesta dalla modalità restrict, i
colori sono soggetti a un vincolo del progetto, estraneo alla modalità
restrict: i colori degli elementi disegnati devono essere a due a due
distinti, in modo che ogni elemento del labirinto sia distinguibile dagli
altri. Se il vincolo non è soddisfatto, il labirinto non viene disegnato e il
menu segnala un errore. Il colore del cammino è considerato solo quando il
cammino viene disegnato. La somiglianza delle tonalità non viene verificata:
la scelta di colori ben distinguibili è a discrezione dell'utente.

<table>
  <tr><th>Gruppo</th><th>Campione</th><th>Nome</th><th>RGB</th>
      <th>Esadecimale</th></tr>
  <tr><td rowspan="8">Colori base</td>
      <td><img src="docs/colors/WHITE.svg" alt=""></td>
      <td><code>WHITE</code></td><td>255, 255, 255</td><td>#FFFFFF</td></tr>
  <tr><td><img src="docs/colors/BLACK.svg" alt=""></td>
      <td><code>BLACK</code></td><td>0, 0, 0</td><td>#000000</td></tr>
  <tr><td><img src="docs/colors/RED.svg" alt=""></td><td><code>RED</code></td>
      <td>255, 0, 0</td><td>#FF0000</td></tr>
  <tr><td><img src="docs/colors/GREEN.svg" alt=""></td>
      <td><code>GREEN</code></td><td>0, 255, 0</td><td>#00FF00</td></tr>
  <tr><td><img src="docs/colors/BLUE.svg" alt=""></td>
      <td><code>BLUE</code></td><td>0, 0, 255</td><td>#0000FF</td></tr>
  <tr><td><img src="docs/colors/YELLOW.svg" alt=""></td>
      <td><code>YELLOW</code></td><td>255, 255, 0</td><td>#FFFF00</td></tr>
  <tr><td><img src="docs/colors/CYAN.svg" alt=""></td>
      <td><code>CYAN</code></td><td>0, 255, 255</td><td>#00FFFF</td></tr>
  <tr><td><img src="docs/colors/MAGENTA.svg" alt=""></td>
      <td><code>MAGENTA</code></td><td>255, 0, 255</td><td>#FF00FF</td></tr>
  <tr><td rowspan="5">Blu</td>
      <td><img src="docs/colors/SKY_BLUE.svg" alt=""></td>
      <td><code>SKY_BLUE</code></td><td>135, 206, 235</td><td>#87CEEB</td></tr>
  <tr><td><img src="docs/colors/ROYAL_BLUE.svg" alt=""></td>
      <td><code>ROYAL_BLUE</code></td><td>65, 105, 225</td><td>#4169E1</td>
      </tr>
  <tr><td><img src="docs/colors/DEEP_BLUE.svg" alt=""></td>
      <td><code>DEEP_BLUE</code></td><td>0, 70, 180</td><td>#0046B4</td></tr>
  <tr><td><img src="docs/colors/MIDNIGHT_BLUE.svg" alt=""></td>
      <td><code>MIDNIGHT_BLUE</code></td><td>25, 25, 112</td><td>#191970</td>
      </tr>
  <tr><td><img src="docs/colors/DARK_SLATE.svg" alt=""></td>
      <td><code>DARK_SLATE</code></td><td>58, 80, 125</td><td>#3A507D</td></tr>
  <tr><td rowspan="8">Verdi</td>
      <td><img src="docs/colors/LIME.svg" alt=""></td>
      <td><code>LIME</code></td><td>50, 205, 50</td><td>#32CD32</td></tr>
  <tr><td><img src="docs/colors/EMERALD.svg" alt=""></td>
      <td><code>EMERALD</code></td><td>80, 200, 120</td><td>#50C878</td></tr>
  <tr><td><img src="docs/colors/SEA_GREEN.svg" alt=""></td>
      <td><code>SEA_GREEN</code></td><td>46, 139, 87</td><td>#2E8B57</td></tr>
  <tr><td><img src="docs/colors/TEAL.svg" alt=""></td>
      <td><code>TEAL</code></td><td>0, 128, 128</td><td>#008080</td></tr>
  <tr><td><img src="docs/colors/MINT.svg" alt=""></td>
      <td><code>MINT</code></td><td>152, 255, 152</td><td>#98FF98</td></tr>
  <tr><td><img src="docs/colors/LEAF_GREEN.svg" alt=""></td>
      <td><code>LEAF_GREEN</code></td><td>62, 104, 54</td><td>#3E6836</td></tr>
  <tr><td><img src="docs/colors/GT_GREEN.svg" alt=""></td>
      <td><code>GT_GREEN</code></td><td>92, 145, 85</td><td>#5C9155</td></tr>
  <tr><td><img src="docs/colors/GT_LIME.svg" alt=""></td>
      <td><code>GT_LIME</code></td><td>178, 211, 108</td><td>#B2D36C</td></tr>
  <tr><td rowspan="5">Altri colori vivaci</td>
      <td><img src="docs/colors/ORANGE.svg" alt=""></td>
      <td><code>ORANGE</code></td><td>255, 165, 0</td><td>#FFA500</td></tr>
  <tr><td><img src="docs/colors/CORAL.svg" alt=""></td>
      <td><code>CORAL</code></td><td>255, 127, 80</td><td>#FF7F50</td></tr>
  <tr><td><img src="docs/colors/GOLD.svg" alt=""></td>
      <td><code>GOLD</code></td><td>255, 215, 0</td><td>#FFD700</td></tr>
  <tr><td><img src="docs/colors/VIOLET.svg" alt=""></td>
      <td><code>VIOLET</code></td><td>138, 43, 226</td><td>#8A2BE2</td></tr>
  <tr><td><img src="docs/colors/PINK.svg" alt=""></td>
      <td><code>PINK</code></td><td>255, 105, 180</td><td>#FF69B4</td></tr>
  <tr><td rowspan="14">Neon</td>
      <td><img src="docs/colors/ELECTRIC_CYAN.svg" alt=""></td>
      <td><code>ELECTRIC_CYAN</code></td><td>0, 245, 255</td><td>#00F5FF</td>
      </tr>
  <tr><td><img src="docs/colors/ELECTRIC_BLUE.svg" alt=""></td>
      <td><code>ELECTRIC_BLUE</code></td><td>0, 140, 255</td><td>#008CFF</td>
      </tr>
  <tr><td><img src="docs/colors/ICE_BLUE.svg" alt=""></td>
      <td><code>ICE_BLUE</code></td><td>165, 243, 252</td><td>#A5F3FC</td></tr>
  <tr><td><img src="docs/colors/NEON_PINK.svg" alt=""></td>
      <td><code>NEON_PINK</code></td><td>255, 0, 168</td><td>#FF00A8</td></tr>
  <tr><td><img src="docs/colors/NEON_PURPLE.svg" alt=""></td>
      <td><code>NEON_PURPLE</code></td><td>161, 0, 255</td><td>#A100FF</td>
      </tr>
  <tr><td><img src="docs/colors/NEON_GREEN.svg" alt=""></td>
      <td><code>NEON_GREEN</code></td><td>57, 255, 20</td><td>#39FF14</td></tr>
  <tr><td><img src="docs/colors/NEON_ORANGE.svg" alt=""></td>
      <td><code>NEON_ORANGE</code></td><td>255, 107, 0</td><td>#FF6B00</td>
      </tr>
  <tr><td><img src="docs/colors/ACID_YELLOW.svg" alt=""></td>
      <td><code>ACID_YELLOW</code></td><td>239, 255, 0</td><td>#EFFF00</td>
      </tr>
  <tr><td><img src="docs/colors/MATRIX_GREEN.svg" alt=""></td>
      <td><code>MATRIX_GREEN</code></td><td>0, 255, 65</td><td>#00FF41</td>
      </tr>
  <tr><td><img src="docs/colors/ELECTRIC_ORANGE.svg" alt=""></td>
      <td><code>ELECTRIC_ORANGE</code></td><td>255, 85, 0</td><td>#FF5500</td>
      </tr>
  <tr><td><img src="docs/colors/PLASMA_PURPLE.svg" alt=""></td>
      <td><code>PLASMA_PURPLE</code></td><td>190, 75, 255</td><td>#BE4BFF</td>
      </tr>
  <tr><td><img src="docs/colors/LASER_RED.svg" alt=""></td>
      <td><code>LASER_RED</code></td><td>255, 35, 65</td><td>#FF2341</td></tr>
  <tr><td><img src="docs/colors/HOLOGRAM_CYAN.svg" alt=""></td>
      <td><code>HOLOGRAM_CYAN</code></td><td>0, 255, 200</td><td>#00FFC8</td>
      </tr>
  <tr><td><img src="docs/colors/NEON_WHITE.svg" alt=""></td>
      <td><code>NEON_WHITE</code></td><td>235, 250, 255</td><td>#EBFAFF</td>
      </tr>
  <tr><td rowspan="7">Toni scuri</td>
      <td><img src="docs/colors/OBSIDIAN.svg" alt=""></td>
      <td><code>OBSIDIAN</code></td><td>5, 5, 16</td><td>#050510</td></tr>
  <tr><td><img src="docs/colors/GT_DARK.svg" alt=""></td>
      <td><code>GT_DARK</code></td><td>18, 27, 23</td><td>#121B17</td></tr>
  <tr><td><img src="docs/colors/DEEP_PURPLE.svg" alt=""></td>
      <td><code>DEEP_PURPLE</code></td><td>22, 0, 43</td><td>#16002B</td></tr>
  <tr><td><img src="docs/colors/DARK_UMBER.svg" alt=""></td>
      <td><code>DARK_UMBER</code></td><td>26, 15, 10</td><td>#1A0F0A</td></tr>
  <tr><td><img src="docs/colors/DEEP_SEA.svg" alt=""></td>
      <td><code>DEEP_SEA</code></td><td>0, 38, 56</td><td>#002638</td></tr>
  <tr><td><img src="docs/colors/DEEP_JADE.svg" alt=""></td>
      <td><code>DEEP_JADE</code></td><td>4, 30, 24</td><td>#041E18</td></tr>
  <tr><td><img src="docs/colors/MAROON.svg" alt=""></td>
      <td><code>MAROON</code></td><td>90, 25, 25</td><td>#5A1919</td></tr>
  <tr><td rowspan="6">Toni caldi e terrosi</td>
      <td><img src="docs/colors/SANDSTONE.svg" alt=""></td>
      <td><code>SANDSTONE</code></td><td>210, 170, 115</td><td>#D2AA73</td>
      </tr>
  <tr><td><img src="docs/colors/ORICHALCUM.svg" alt=""></td>
      <td><code>ORICHALCUM</code></td><td>232, 152, 60</td><td>#E8983C</td>
      </tr>
  <tr><td><img src="docs/colors/GILT.svg" alt=""></td>
      <td><code>GILT</code></td><td>203, 164, 68</td><td>#CBA444</td></tr>
  <tr><td><img src="docs/colors/RUST.svg" alt=""></td>
      <td><code>RUST</code></td><td>158, 55, 32</td><td>#9E3720</td></tr>
  <tr><td><img src="docs/colors/IVORY.svg" alt=""></td>
      <td><code>IVORY</code></td><td>255, 248, 225</td><td>#FFF8E1</td></tr>
  <tr><td><img src="docs/colors/LEMON.svg" alt=""></td>
      <td><code>LEMON</code></td><td>255, 228, 120</td><td>#FFE478</td></tr>
</table>

> **Nota.** Su GitHub e nell'anteprima di VS Code i campioni sono piccole
> immagini (`docs/colors/NOME.svg`, una per ogni colore). Nel terminale il
> colore è dipinto come sfondo di uno spazio, esattamente come fa
> l'applicazione quando disegna il labirinto.

<a id="temi"></a>

#### Temi

Il menu sceglie uno di questi temi (voce "Maze Theme"). Usano solo i colori
qui sopra; il tema *Custom* usa i sei colori del file di configurazione, qui
quelli di `config.txt`.

<table>
  <tr><th>Tema</th><th>Sfondo</th><th>Muri</th><th>Pattern 42</th>
      <th>Cammino</th><th>Ingresso</th><th>Uscita</th></tr>
  <tr><td>Galaxy</td>
      <td><img src="docs/colors/OBSIDIAN.svg" alt=""><br><code>OBSIDIAN</code></td>
      <td><img src="docs/colors/ELECTRIC_BLUE.svg" alt=""><br><code>ELECTRIC_BLUE</code></td>
      <td><img src="docs/colors/ICE_BLUE.svg" alt=""><br><code>ICE_BLUE</code></td>
      <td><img src="docs/colors/NEON_WHITE.svg" alt=""><br><code>NEON_WHITE</code></td>
      <td><img src="docs/colors/NEON_GREEN.svg" alt=""><br><code>NEON_GREEN</code></td>
      <td><img src="docs/colors/NEON_PINK.svg" alt=""><br><code>NEON_PINK</code></td>
      </tr>
  <tr><td>Cyberpunk</td>
      <td><img src="docs/colors/DEEP_PURPLE.svg" alt=""><br><code>DEEP_PURPLE</code></td>
      <td><img src="docs/colors/NEON_PURPLE.svg" alt=""><br><code>NEON_PURPLE</code></td>
      <td><img src="docs/colors/NEON_PINK.svg" alt=""><br><code>NEON_PINK</code></td>
      <td><img src="docs/colors/ELECTRIC_CYAN.svg" alt=""><br><code>ELECTRIC_CYAN</code></td>
      <td><img src="docs/colors/NEON_GREEN.svg" alt=""><br><code>NEON_GREEN</code></td>
      <td><img src="docs/colors/ACID_YELLOW.svg" alt=""><br><code>ACID_YELLOW</code></td>
      </tr>
  <tr><td>Ariadne</td>
      <td><img src="docs/colors/DARK_UMBER.svg" alt=""><br><code>DARK_UMBER</code></td>
      <td><img src="docs/colors/SANDSTONE.svg" alt=""><br><code>SANDSTONE</code></td>
      <td><img src="docs/colors/IVORY.svg" alt=""><br><code>IVORY</code></td>
      <td><img src="docs/colors/LASER_RED.svg" alt=""><br><code>LASER_RED</code></td>
      <td><img src="docs/colors/DARK_SLATE.svg" alt=""><br><code>DARK_SLATE</code></td>
      <td><img src="docs/colors/GOLD.svg" alt=""><br><code>GOLD</code></td>
      </tr>
  <tr><td>Nova</td>
      <td><img src="docs/colors/OBSIDIAN.svg" alt=""><br><code>OBSIDIAN</code></td>
      <td><img src="docs/colors/IVORY.svg" alt=""><br><code>IVORY</code></td>
      <td><img src="docs/colors/LEMON.svg" alt=""><br><code>LEMON</code></td>
      <td><img src="docs/colors/SKY_BLUE.svg" alt=""><br><code>SKY_BLUE</code></td>
      <td><img src="docs/colors/LASER_RED.svg" alt=""><br><code>LASER_RED</code></td>
      <td><img src="docs/colors/CORAL.svg" alt=""><br><code>CORAL</code></td>
      </tr>
  <tr><td>Giverny</td>
      <td><img src="docs/colors/DEEP_JADE.svg" alt=""><br><code>DEEP_JADE</code></td>
      <td><img src="docs/colors/EMERALD.svg" alt=""><br><code>EMERALD</code></td>
      <td><img src="docs/colors/IVORY.svg" alt=""><br><code>IVORY</code></td>
      <td><img src="docs/colors/GOLD.svg" alt=""><br><code>GOLD</code></td>
      <td><img src="docs/colors/SKY_BLUE.svg" alt=""><br><code>SKY_BLUE</code></td>
      <td><img src="docs/colors/PLASMA_PURPLE.svg" alt=""><br><code>PLASMA_PURPLE</code></td>
      </tr>
  <tr><td>Atlantis</td>
      <td><img src="docs/colors/DEEP_SEA.svg" alt=""><br><code>DEEP_SEA</code></td>
      <td><img src="docs/colors/TEAL.svg" alt=""><br><code>TEAL</code></td>
      <td><img src="docs/colors/ORICHALCUM.svg" alt=""><br><code>ORICHALCUM</code></td>
      <td><img src="docs/colors/HOLOGRAM_CYAN.svg" alt=""><br><code>HOLOGRAM_CYAN</code></td>
      <td><img src="docs/colors/IVORY.svg" alt=""><br><code>IVORY</code></td>
      <td><img src="docs/colors/CORAL.svg" alt=""><br><code>CORAL</code></td>
      </tr>
  <tr><td>Neurodiktyon</td>
      <td><img src="docs/colors/OBSIDIAN.svg" alt=""><br><code>OBSIDIAN</code></td>
      <td><img src="docs/colors/MATRIX_GREEN.svg" alt=""><br><code>MATRIX_GREEN</code></td>
      <td><img src="docs/colors/ELECTRIC_CYAN.svg" alt=""><br><code>ELECTRIC_CYAN</code></td>
      <td><img src="docs/colors/WHITE.svg" alt=""><br><code>WHITE</code></td>
      <td><img src="docs/colors/GOLD.svg" alt=""><br><code>GOLD</code></td>
      <td><img src="docs/colors/NEON_ORANGE.svg" alt=""><br><code>NEON_ORANGE</code></td>
      </tr>
  <tr><td>Custom (<code>config.txt</code>)</td>
      <td><img src="docs/colors/GT_DARK.svg" alt=""><br><code>GT_DARK</code></td>
      <td><img src="docs/colors/GT_GREEN.svg" alt=""><br><code>GT_GREEN</code></td>
      <td><img src="docs/colors/IVORY.svg" alt=""><br><code>IVORY</code></td>
      <td><img src="docs/colors/GT_LIME.svg" alt=""><br><code>GT_LIME</code></td>
      <td><img src="docs/colors/GOLD.svg" alt=""><br><code>GOLD</code></td>
      <td><img src="docs/colors/CORAL.svg" alt=""><br><code>CORAL</code></td>
      </tr>
</table>

## Uso del programma

L'applicazione apre nel terminale un menu interattivo e responsive, che si
usa con il mouse (cliccando) o con la tastiera. I tre pulsanti avviano le
azioni e gli elenchi a discesa sotto di essi sono le impostazioni; mantengono
i loro valori da un'azione alla successiva. Il menu si adatta alle dimensioni
del terminale: se questo è troppo piccolo in larghezza o in altezza,
compaiono le barre di scorrimento.

![Il menu dell'applicazione](docs/menu.png)

*Il menu dell'applicazione: le tre azioni, le otto impostazioni e l'area dei
messaggi.*

<table>
  <tr><th>Pulsante</th><th>Tasto</th><th>Cosa fa</th></tr>
  <tr><td>Generate Maze</td><td><code>g</code></td>
      <td>Genera un nuovo labirinto con gli algoritmi scelti e lo visualizza,
          con il suo cammino minimo se "Show Shortest Path" è
          <em>Yes</em>.</td></tr>
  <tr><td>Run Animation</td><td><code>a</code></td>
      <td>Genera un nuovo labirinto e lo visualizza come animazione, secondo
          "Animation Mode in 'Run Animation'".</td></tr>
  <tr><td>Quit</td><td><code>q</code></td>
      <td>Termina l'applicazione.</td></tr>
</table>

Dopo ogni azione il labirinto viene scritto nel file di output e il menu
ritorna con un messaggio in basso: in verde se il file è stato scritto, in
rosso se c'è stato un errore (del disegno o della scrittura; i due sono
indipendenti).

Con la tastiera, `Tab` sposta il focus tra i pulsanti, le impostazioni e l'area
di testo dei messaggi; `Invio` preme il pulsante in focus o apre le opzioni
dell'impostazione in focus; le frecce scorrono le opzioni, `Invio` ne sceglie
una e `Esc` chiude l'elenco senza scegliere.

### Impostazioni del menu

<table>
  <tr><th>Impostazione</th><th>Valori</th></tr>
  <tr><td>Algorithm for the Maze</td>
      <td>Algebraic Traversal (predefinito), Wilson.</td></tr>
  <tr><td>Algorithm for the Solver</td>
      <td>A* (predefinito), BFS.</td></tr>
  <tr><td>Show Shortest Path in 'Generate Maze'</td>
      <td>Yes (predefinito), No.</td></tr>
  <tr><td>Maze Theme</td>
      <td>Galaxy (predefinito), Cyberpunk, Ariadne, Nova, Giverny, Atlantis,
          Neurodiktyon, Custom. I colori sono in <a href="#temi">Temi</a>.
          </td></tr>
  <tr><td>Wall Width</td>
      <td>1:1, 1:3, 1:5 (predefinito), 1:7, 1:9. Lo spessore dei muri
          rispetto alle celle; l'ingresso, l'uscita, il pattern e il cammino
          lo seguono.</td></tr>
  <tr><td>42 Pattern Texture</td>
      <td>Vintage (predefinito), Futuristic.</td></tr>
  <tr><td>Animation Mode in 'Run Animation'</td>
      <td>Processo rappresentato con un'animazione. 1: la generazione del
          labirinto. 2: la ricerca del cammino minimo dall'ingresso
          all'uscita del labirinto, in un labirinto generato prima senza
          animazione. 3 (predefinito): la generazione del labirinto seguita
          dalla ricerca del cammino minimo dall'ingresso all'uscita, in
          un'unica animazione.</td></tr>
  <tr><td>Animation Speed</td>
      <td>Da 1 a 5 (predefinito 2). L'animazione visualizza fino a
          <code>velocità * FPS</code> passi al secondo.</td></tr>
</table>

Il cammino si mostra o si nasconde con l'impostazione "Show Shortest Path", e
ogni "Generate Maze" crea un nuovo labirinto.

Se `PERFECT=False`, nei modi 1 e 3 l'animazione della generazione è composta
da due sequenze in cascata: la generazione di un labirinto perfetto, seguita
da quella del labirinto imperfetto costruito a partire da esso (vedere
[Labirinti perfetti e imperfetti](#labirinti-perfetti-e-imperfetti)).

![Animazione della generazione di un labirinto](docs/animation.gif)

*Animazione in modalità 3, con l'algoritmo Wilson, velocità 5, il tema Custom
(vedere [Temi](#temi)) e `PERFECT=False`: la generazione del labirinto
perfetto, poi di quello imperfetto costruito a partire da esso, e infine il
cammino minimo.*

### Comandi da tastiera mentre un labirinto è visualizzato

<table>
  <tr><th>Tasto</th><th>Labirinto solo o con il cammino</th>
      <th>Animazione</th></tr>
  <tr><td>Freccia sinistra</td>
      <td>Chiude il disegno e torna al menu.</td>
      <td>Chiude il disegno, in corso o in pausa.</td></tr>
  <tr><td>Barra spaziatrice</td><td>-</td><td>Mette in pausa e riprende.</td>
      </tr>
  <tr><td>Freccia destra</td><td>-</td>
      <td>Visualizza l'ultimo frame dell'animazione.</td></tr>
</table>

Dopo l'ultimo frame di un'animazione il labirinto resta sullo schermo
finché non si preme la freccia sinistra.

### Dimensione del terminale

Ogni pixel del disegno viene stampato come da due a cinque spazi con
lo sfondo colorato. Il numero è scelto da uno strumento di utilità
automatico interno a `graphics`, che lo ottimizza per il font in uso: sui
sistemi POSIX (macOS e Linux) è ricavato dal rapporto tra l'altezza e la
larghezza di una cella di carattere del terminale, in modo che un pixel
appaia quadrato; negli altri casi è di due spazi. Il terminale deve quindi
essere abbastanza grande per tutta la figura; se non lo è, il menu mostra
un errore con la dimensione disponibile e quella minima richiesta (per esempio
`Terminal too small: available 120x40, required min 566x181`). La dimensione
richiesta cresce con la dimensione del labirinto e con "Wall Width", mentre
`FIGURE_SIZE` dà il formato della figura (quelle verticali richiedono più
righe). Con il `config.txt` predefinito (45 x 25 celle, `LARGE`) e lo spessore
predefinito 1:5 sono circa 566 colonne per 181 righe; uno spessore minore,
un labirinto più piccolo, un carattere più piccolo o una finestra più grande
del terminale risolvono il problema.

### Senza terminale

Se lo standard input o lo standard output non è un terminale (per esempio in
uno script o in una pipe), l'applicazione non apre il menu: scrive un
warning, genera un labirinto con gli algoritmi predefiniti del menu, scrive il
file di output e termina.

```sh
python a_maze_ing.py config.txt < /dev/null
```

### Stato di uscita

<table>
  <tr><th>Stato</th><th>Significato</th></tr>
  <tr><td><code>0</code></td><td>Fine normale.</td></tr>
  <tr><td><code>1</code></td>
      <td>Riga di comando sbagliata, file di configurazione non valido,
          errore del generatore di labirinti o memoria insufficiente; il
          messaggio è scritto sullo standard error. Senza terminale, anche
          un file di output che non si è potuto scrivere.</td></tr>
  <tr><td><code>130</code></td>
      <td>Interrotto dall'utente (<code>Ctrl+C</code>).</td></tr>
</table>

> **Nota.** L'interruzione da parte dell'utente non è un errore:
> l'applicazione scrive "Interrupted by user", in blu, sullo standard output.

## Gestione degli errori

Ogni pacchetto segnala gli errori del proprio ambito con classi di eccezione
proprie, e l'applicazione decide che cosa fare per ciascun tipo (vedere
[Comportamento dell'applicazione](#comportamento-dellapplicazione)). Le classi
di un pacchetto derivano da una classe base comune, così che un solo `except`
su di essa cattura tutti gli errori che il pacchetto segnala esplicitamente.

### Classi di eccezione

<table>
  <tr><th>Pacchetto</th><th>Classe base</th><th>Classi derivate</th></tr>
  <tr><td><code>mazegen</code></td><td><code>MazeError</code></td>
      <td><code>MazeTypeError</code> e <code>MazeValueError</code>; per il
          pattern, <code>MazePatternTypeError</code> e
          <code>MazePatternValueError</code>, raggruppate da
          <code>MazePatternError</code>.</td></tr>
  <tr><td><code>nio</code></td><td><code>ConfigFormatError</code></td>
      <td><code>ConfigKeyError</code> (chiave sconosciuta o mancante) e
          <code>ConfigValueError</code> (valore non valido).</td></tr>
  <tr><td><code>graphics</code></td><td><code>GraphicsError</code></td>
      <td><code>GraphicsTypeError</code>, <code>GraphicsValueError</code>,
          <code>GraphicsRestrictValueError</code> (modalità restrict),
          <code>TerminalError</code> e <code>TerminalSizeError</code>
          (terminale troppo piccolo).</td></tr>
  <tr><td><code>graphics_utils</code></td><td><code>KeyboardError</code></td>
      <td><code>KeyboardTypeError</code> e
          <code>KeyboardValueError</code>.</td></tr>
</table>

Le classi sui tipi e sui valori di `mazegen`, `graphics` e `graphics_utils`
sono anche i built-in `TypeError` e `ValueError`, così che un chiamante che non
conosce il pacchetto può comunque gestirle con le classi built-in. La
gerarchia di ciascun pacchetto è descritta nel docstring del suo modulo delle
eccezioni: `mazegen/maze_exceptions.py`, `nio/config_exceptions.py`,
`graphics/graphics_exceptions.py` e
`graphics_utils/keyboard_utils/keyboard_exceptions.py`. Gli errori di
`mazegen` sono mostrati anche in [Errori](#errori).

### Comportamento dell'applicazione

Il messaggio di ogni errore è scritto in rosso e quello di ogni warning in
giallo. Il disegno del labirinto e la scrittura del file di output sono
indipendenti l'uno dall'altra: un errore dell'uno non impedisce l'altra.

![Il menu dopo un errore del disegno](docs/menu_error.png)

*Il menu dopo un errore del disegno, qui un terminale troppo piccolo: il
messaggio in rosso è seguito da quello in verde, perché la scrittura del file
di output non presenta errori. Il pulsante "Generate Maze" ha il focus, dato
con il mouse, e l'elenco a discesa "Algorithm for the Solver" è aperto.*

<table>
  <tr><th>Condizione</th><th>Comportamento</th></tr>
  <tr><th colspan="2">Errori</th></tr>
  <tr><td>Riga di comando errata, o file di configurazione non valido (file
          non trovato, permesso negato, <code>ConfigFormatError</code> e le
          sue classi derivate). Vedere
          <a href="#file-di-configurazione">File di configurazione</a>.</td>
      <td>Scrive il messaggio sullo standard error, seguito da "Data not
          loaded", e termina con stato di uscita <code>1</code>.</td></tr>
  <tr><td>Errore del generatore di labirinti (<code>MazeError</code>), per
          esempio se non può essere inizializzato con i valori del
          file.</td>
      <td>Scrive il messaggio sullo standard error e termina con stato di
          uscita <code>1</code>.</td></tr>
  <tr><td>Memoria insufficiente (<code>MemoryError</code>).</td>
      <td>Scrive sullo standard error un messaggio che suggerisce dimensioni
          minori, e termina con stato di uscita <code>1</code>.</td></tr>
  <tr><td>Il labirinto è troppo piccolo per contenere il pattern 42
          (<code>MazePatternValueError</code>). Vedere
          <a href="#il-pattern-42">Il pattern 42</a>.</td>
      <td>Non si interrompe: scrive il messaggio sullo standard error, attende
          tre secondi e prosegue senza il pattern.</td></tr>
  <tr><td>Errore del disegno (<code>GraphicsError</code>,
          <code>KeyboardError</code> o <code>ConfigValueError</code>), per
          esempio un terminale troppo piccolo. Vedere
          <a href="#dimensione-del-terminale">Dimensione del
          terminale</a>.</td>
      <td>Non si interrompe: il menu mostra il messaggio quando si riapre. Il
          file di output viene scritto comunque.</td></tr>
  <tr><td>File di output che non può essere scritto (cartella non trovata,
          permesso negato o nome non valido).</td>
      <td>Non si interrompe: il menu mostra il messaggio, che termina con "Data
          not saved". Senza terminale, scrive il messaggio sullo standard
          error e termina con stato di uscita <code>1</code>.</td></tr>
  <tr><td>Qualsiasi altra eccezione, che non è prevista.</td>
      <td>Come rete di sicurezza, scrive "Unexpected" seguito dal nome
          dell'eccezione e dal suo messaggio sullo standard error, e termina
          con stato di uscita <code>1</code>.</td></tr>
  <tr><th colspan="2">Warning</th></tr>
  <tr><td>Standard input o standard output che non è un terminale. Vedere
          <a href="#senza-terminale">Senza terminale</a>.</td>
      <td>Non apre il menu: scrive il messaggio sullo standard error e scrive
          soltanto il file di output.</td></tr>
</table>

Gli stati di uscita sono elencati anche in [Stato di uscita](#stato-di-uscita).

## Struttura del progetto

```
a_maze_ing.py          Punto di accesso dell'applicazione.
config.txt             File di configurazione predefinito.
theme.py               I temi di colore della figura che contiene il labirinto.
mazegen/               Pacchetto riutilizzabile: generazione e risoluzione di
                       labirinti.
graphics/              Pacchetto riutilizzabile per creare figure statiche,
                       animate e interattive nel terminale.
graphics_utils/        Pacchetto opzionale di utilità per graphics: i preset
                       della modalità restrict e l'input da tastiera per
                       interagire con le figure.
nio/                   Input e output: file di configurazione, file di output
                       e rendering del labirinto (usa graphics e mazegen).
menu/                  Implementazione del menu (Textual).
docs/                  Immagini di questo README: le schermate del menu e dei
                       labirinti, un'animazione, e i campioni dei colori della
                       modalità restrict, in docs/colors/.
Makefile               Regole per installare, eseguire, controllare, costruire.
pyproject.toml         Packaging di mazegen.
MANIFEST.in            File dell'archivio dei sorgenti di mazegen.
requirements.txt       Librerie dell'applicazione, con versioni fisse.
requirements-dev.txt   Le stesse, più gli strumenti di sviluppo.
README_MAZEGEN.md      Documentazione di mazegen, nel suo archivio.
LICENSE.md             Testo della licenza.
.gitignore             File che Git ignora: bytecode, cache degli strumenti,
                       ambienti virtuali, file creati dalla costruzione, file
                       di output, file del sistema e degli editor.
.flake8                Configurazione di flake8: salta gli ambienti virtuali e
                       build/.
```

La modalità restrict di `graphics` è descritta in
[Modalità restrict: i valori ammessi](#restrict-mode).

`a_maze_ing.py` è il punto di accesso dell'applicazione. Legge il
[file di configurazione](#file-di-configurazione) con `nio`, crea il generatore
di labirinti, un'istanza di `MazeGenerator` di `mazegen`, con i valori
del file, aggiunge ad esso il pattern 42 e apre il menu, la cui
implementazione è in `menu`. Dopo "Generate Maze" o "Run Animation" genera
e risolve il labirinto con `mazegen`, lo disegna sul terminale con `nio`,
anche sotto forma di animazione, tramite `graphics` e `graphics_utils`,
scrive il [file di output](#file-di-output) con `nio` e apre di nuovo il menu;
dopo "Quit" termina.

I docstring di questi moduli li descrivono in dettaglio: `help(a_maze_ing)`,
`help(nio)`, `help(menu)` e `help(theme)`, eseguiti dalla cartella radice del
progetto.

## Algoritmi

### Generazione

<table>
  <tr><th>Nome nel menu</th><th>Descrizione</th></tr>
  <tr><td>Algebraic Traversal</td>
      <td>Un algoritmo personale, quello predefinito. Ogni cella tiene le
          direzioni ancora ammesse e la sua posizione nell'ordine di
          scoperta; quando l'esplorazione in avanti è esaurita, la visita
          torna indietro lungo quell'ordine, senza una pila esplicita.
          Produce lunghi corridoi tortuosi. Si chiama algebrico per via
          della modellizzazione dei suoi stati e delle sue operazioni
          (vedere <a href="#modello-matematico">Modello matematico</a>):
          per esempio, la cella accanto a <code>z</code> nella direzione
          <code>d</code> è <code>z + i**d</code>.</td></tr>
  <tr><td>Wilson</td>
      <td>L'algoritmo di Wilson (cammini casuali a cui si cancellano i
          cicli): genera un labirinto perfetto sulle celle visitabili come
          campione della distribuzione uniforme, quindi senza distorsioni:
          nessuna caratteristica del labirinto, come i corridoi lunghi o i
          vicoli ciechi, è favorita.</td></tr>
</table>

Entrambi costruiscono un labirinto perfetto, cioè un albero che copre tutte le
celle visitabili. Se `PERFECT=False`, il labirinto perfetto viene poi
modificato da una fase di post-elaborazione che rimuove muri, in modo che
esso non abbia vicoli ciechi (tranne quelli che il pattern rende
inevitabili), né aree aperte 3 x 3, abbia almeno due cicli indipendenti e i
quattro angoli e il centro aperti; i dettagli sono in
[Labirinti perfetti e imperfetti](#labirinti-perfetti-e-imperfetti).

Lo stesso seed e la stessa sequenza di azioni danno la stessa sequenza di
labirinti: l'applicazione crea il generatore una sola volta e lo riutilizza.

#### Perché questi algoritmi

**Algebraic Traversal.** Lo scopo era formulare la generazione di un labirinto
come un problema matematico e risolverlo con un algoritmo originale. A questo
fine è stato definito un modello matematico per tutto il pacchetto `mazegen`
(vedere [Modello matematico](#modello-matematico)), e l'algoritmo è espresso in
esso. La sua implementazione tiene conto della complessità algoritmica, per
ottimizzare le prestazioni: per esempio, alle celle si accede tramite
dizionari, con un costo O(1) in media. Questo algoritmo è la seconda versione
di un precedente progetto personale, pubblicato su GitHub, che usava la
programmazione funzionale: alcune funzioni generavano un solo algoritmo, ideato
soltanto con ragionamenti logici e matematici, senza conoscere gli algoritmi
usati per generare labirinti. Questo progetto lo estende. Un secondo obiettivo
riguardava il risultato visivo: un labirinto non facilmente risolvibile a
occhio, quindi con pochi vicoli ciechi, perché questi possono aiutare l'occhio
umano a trovare il cammino minimo dall'ingresso all'uscita.

![Animazione della generazione di un labirinto](docs/animation_2.gif)

*Animazione in modalità 1, con l'algoritmo Algebraic Traversal, velocità 1, il
tema Galaxy (vedere [Temi](#temi)) e `PERFECT=True`: la generazione del
labirinto.*

**Wilson.** Dopo aver approfondito le conoscenze sulle caratteristiche dei
labirinti, è stato scelto un algoritmo esistente da affiancare al primo
affinché non ne privilegiasse nessuna. Il primo algoritmo mira a un particolare
risultato visivo; questo, invece, genera un labirinto perfetto come campione
della distribuzione uniforme, quindi senza una caratteristica privilegiata
(vedere [Generazione](#generazione)). Inoltre, come il primo, è espresso nel
modello matematico, e anche la sua implementazione tiene conto della
complessità algoritmica, per ottimizzare le prestazioni: per esempio, la
cancellazione di un ciclo dal cammino casuale costa O(1) per cella cancellata.

### Risoluzione

<table>
  <tr><th>Nome nel menu</th><th>Descrizione</th></tr>
  <tr><td>BFS</td>
      <td>Ricerca in ampiezza, dall'uscita all'ingresso. Dà un cammino
          minimo.</td></tr>
  <tr><td>A*</td>
      <td>Ricerca A*, dall'uscita all'ingresso, con la distanza di Manhattan
          come euristica. Dà anch'essa un cammino minimo.</td></tr>
</table>

Cercando dall'uscita all'ingresso il cammino esce nell'ordine che serve al
file di output, dall'ingresso all'uscita.

## File di output

Il labirinto viene scritto in `OUTPUT_FILE` nel formato del subject: una cifra
esadecimale per ogni cella, riga per riga, poi una riga vuota e tre righe con
l'ingresso, l'uscita e un cammino minimo dall'ingresso all'uscita, come
lettere `N`, `E`, `S`, `W`. Ogni riga termina con `\n`.

Ogni cifra ha un bit per ogni muro della cella, posto a 1 se il muro è
chiuso:

<table>
  <tr><th>Bit</th><th>0 (meno significativo)</th><th>1</th><th>2</th>
      <th>3</th></tr>
  <tr><td>Muro</td><td>Nord</td><td>Est</td><td>Sud</td>
      <td>Ovest</td></tr>
</table>

Per esempio, `9` (binario `1001`) è una cella chiusa a nord e a ovest e
aperta a est e a sud. Le coordinate sono quelle del file di configurazione:
`x` da sinistra e `y` dall'alto, entrambe da 0. Questo è il file di un
labirinto perfetto 6 x 4, con l'ingresso in `0,0` e l'uscita in `5,3`:

```
9793bb
c16c2a
941782
c7c7ee

0,0
5,3
SEENESESES
```

I muri condivisi sono coerenti: il muro est di una cella è chiuso se e solo
se è chiuso il muro ovest della cella alla sua destra. I file
dell'applicazione sono stati controllati con `maze_analyzer.py`, lo script
fornito con il subject, che stabilisce anche se il labirinto è perfetto o una
tavola utilizzabile.

Il file viene scritto dopo ogni azione del menu: il labirinto è quello generato
con l'algoritmo impostato in "Algorithm for the Maze" e il cammino quello
trovato con l'algoritmo impostato in "Algorithm for the Solver".

> **Nota.** Il file di output viene scritto anche se l'animazione della
> generazione del labirinto viene chiusa prima di aver raggiunto l'ultimo
> frame. In tal caso il labirinto nel file non è quello che si stava
> disegnando: viene generato di nuovo dall'inizio, con lo stesso algoritmo,
> quindi il file contiene sempre un labirinto completo con il suo cammino
> minimo.

## Codice riutilizzabile

* **`mazegen`** è un componente pensato per essere riutilizzato. È un pacchetto
  standalone senza dipendenze: genera e risolve soltanto labirinti e
  restituisce tuple e numeri semplici, così qualsiasi programma può
  disegnarli. Si installa dall'archivio `mazegen-1.2.0.tar.gz`, costruito con
  `make build-package` (vedere [Istruzioni](#istruzioni)), con `pip
  install mazegen-1.2.0.tar.gz`.
  La sua documentazione è la sezione successiva, e il riferimento completo è
  nei docstring (`help(mazegen.MazeGenerator)`).
* **`graphics`** è un secondo pacchetto standalone, con un'API ispirata a
  quella di `matplotlib` (`pyplot.subplots`, `Axes`, collezioni di segmenti e
  di rettangoli, `FuncAnimation`), per creare figure statiche, animate e
  interattive nel terminale. Non è specifico per i labirinti e alcune sue
  funzionalità non sono usate in questo progetto: per esempio, i segmenti con
  qualsiasi pendenza (i muri e il cammino del labirinto sono orizzontali o
  verticali), il ritaglio (clipping) di segmenti e rettangoli all'area di
  disegno (il labirinto vi è contenuto interamente) e l'inversione degli assi.
  Non è un pacchetto installabile: per riutilizzarlo si copia la cartella. I
  suoi docstring lo documentano in dettaglio (`help(graphics.Axes)`, per
  esempio), e i commenti nel codice riportano le dimostrazioni matematiche che
  supportano l'implementazione. I docstring contengono anche esempi che
  `pytest` esegue come doctest, come questo di `Axes`, con assi invertiti e
  padding:
  ```python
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

  ```
* **`graphics_utils`** è un pacchetto opzionale che aggiunge funzionalità a
  `graphics`: i preset della modalità restrict (vedere
  [Modalità restrict: i valori ammessi](#restrict-mode)) e l'input da
  tastiera per interagire con le figure. Non è installabile neanche questo:
  per riutilizzarlo con `graphics` si copia anche la sua cartella. I suoi
  docstring lo documentano (`help(graphics_utils)`, per esempio).

I componenti `nio`, `menu` e `theme` sono specifici di questa applicazione;
sono descritti in [Struttura del progetto](#struttura-del-progetto).

## Il pacchetto mazegen

`mazegen` è un pacchetto Python standalone (autonomo) che genera e risolve
labirinti su un reticolo rettangolare, se si vuole attorno a un pattern di
celle chiuse come quello del "42". Richiede solo la libreria standard ed è
indipendente da qualsiasi rendering: ogni risultato è costituito da semplici
tuple e numeri, perciò un renderer per terminale, `matplotlib` o qualsiasi
altra libreria di disegno può usarlo così com'è.

Una sola classe, `MazeGenerator`, genera e risolve i labirinti e dà accesso
alla loro struttura e alle loro soluzioni; gli altri nomi pubblici sono il
pattern "42" già pronto e le eccezioni. Il riferimento completo è nei
docstring, scritti nello stile NumPy (`help(mazegen.MazeGenerator)`);
questa pagina è la guida breve.

### Installazione

Il pacchetto è distribuito come archivio dei sorgenti, installabile con pip
(Python 3.10 o successivo):

```sh
pip install mazegen-1.2.0.tar.gz
```

Per ricostruire l'archivio dai sorgenti, in un ambiente virtuale, dalla
cartella che contiene `pyproject.toml`:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install build
.venv/bin/python -m build --sdist
```

L'archivio viene scritto in `dist/`.

### Esempio di base

```python
>>> from mazegen import MazeGenerator
>>> maze = MazeGenerator(21, 11, entry=(0, 0), _exit=(20, 10), seed=42)
>>> maze.add_pattern()                    # facoltativo: il "42", centrato
>>> maze.generate("algebraic_traversal")  # oppure "wilson"
>>> walls = maze.get_segments()           # la struttura, come segmenti
>>> path = maze.solve("a_star")           # un cammino minimo; oppure "bfs"
>>> print(maze.serialize("bfs"), end="")  # labirinto e soluzione, come testo
d53d55179157955179553
93c553c56c53a93c38792
ac13bc53953c46c3aa96e
abac2bfaafaffffec6c53
c2ad46fc6f8557f955392
bac553ffffaffff853c6a
869554793fafd55296b96
c3a95396afaffffec3c2b
96ac3c6947ab95513c3c6
c3c3ad3c556c693ac3c53
d47c4545555556c6d4556
<BLANKLINE>
0,0
20,10
EESEEESEESSENNEESSSSSSSWWWNENNWSWSWNWWSESSEEEEEEEEENESENNESESEEE

```

### Parametri

<table>
  <tr><th>Parametro</th><th>Significato</th></tr>
  <tr><td><code>columns</code>, <code>rows</code></td>
      <td>Dimensione del labirinto, in celle; ciascuna da 1 a 500.</td></tr>
  <tr><td><code>entry</code>, <code>_exit</code></td>
      <td>Indici <code>(x, y)</code>, a partire da zero, di due celle
          diverse, nel sistema di riferimento del chiamante (vedi
          <em>Coordinate</em>).</td></tr>
  <tr><td><code>seed</code></td>
      <td>Seme del generatore casuale privato dell'istanza: due istanze con
          lo stesso seme, sottoposte alle stesse chiamate, costruiscono gli
          stessi labirinti.</td></tr>
  <tr><td><code>perfect</code></td>
      <td><code>True</code> (predefinito): un labirinto perfetto.
          <code>False</code>: uno imperfetto (vedi <em>Labirinti perfetti e
          imperfetti</em>).</td></tr>
</table>

`generate(algorithm, animation=False, perfect=None)` prende il nome
dell'algoritmo, `"algebraic_traversal"` oppure `"wilson"`, e può sovrascrivere
`perfect` per una sola chiamata. `add_pattern(pattern=pattern_42,
included=True)` accetta qualsiasi tupla di celle `(x, y)` a base uno e la
centra nel labirinto; solleva `MazePatternValueError` quando il labirinto è
troppo piccolo per contenerla. Le celle visitabili devono formare una regione
connessa: un pattern non deve racchiuderne nessuna, come farebbe un anello
(non viene controllato).

```python
>>> maze = MazeGenerator(21, 11, entry=(0, 0), _exit=(20, 10), seed=42,
...                      perfect=False)
>>> maze.add_pattern()
>>> maze.generate("algebraic_traversal")
>>> len(maze.get_segments())              # 288 muri nel labirinto perfetto
265

```

### Coordinate

Il labirinto giace in un piano dotato di un sistema di riferimento
cartesiano `(O; x, y)`, con l'asse x orientato a est (a destra) e l'asse y
orientato a nord (in alto). Ogni cella è un quadrato unitario, quindi ogni
muro ha lunghezza 1.

* Un *vertice* è un punto del reticolo `(x, y)`, con `0 <= x <= columns` e
  `0 <= y <= rows`.
* Una *cella* è un quadrato, quindi ha un'estensione; è identificata dal
  vertice nell'angolo **in alto a destra** del suo quadrato. La cella di indice
  `(cx, cy)`, a partire da zero (con `0 <= cx < columns` e `0 <= cy < rows`),
  occupa il quadrato `[cx, cx + 1] x [cy, cy + 1]` ed è identificata dal
  vertice `(cx + 1, cy + 1)`.
* Il chiamante indica le celle di ingresso e di uscita con una coppia `(x, y)`
  di indici in un secondo sistema di riferimento. I due sistemi sono legati
  dalla trasformazione `t(x, y) := (x, rows - 1 - y)`. Quindi l'origine del
  secondo sistema è rappresentata, rispetto al primo, dalla coppia di indici
  `(0, rows - 1)`, con l'asse x orientato a est (a destra) e l'asse y orientato
  a sud (in basso). La trasformazione `t` è una biiezione dell'insieme degli
  indici in sé: la coppia `(x, y)` indica la cella di indice
  `(cx, cy) = t(x, y)`, a partire da zero. Poiché `t` è un'involuzione,
  `t(t(x, y)) = (x, y)`, la stessa trasformazione riporta un indice nel sistema
  di riferimento del chiamante. Le celle di un pattern sono date nel sistema di
  riferimento del pattern, definito in `MazeGenerator.add_pattern`.

Ogni risultato geometrico è una *coppia di punti*, dove ogni punto è una
coppia di coordinate `(x, y)` nel piano; per esempio `((0, 1), (1, 1))`. Il
suo significato dipende dal risultato:

* i muri, che sono i lati dei quadrati delle celle, e i segmenti prodotti
  durante la generazione, sono segmenti unitari, orizzontali o verticali, tra
  due vertici;
* l'ingresso, l'uscita e le celle del pattern vengono restituiti come la
  coppia di vertici opposti che identifica il loro quadrato, prima quello in
  basso a sinistra e poi quello in alto a destra;
* il cammino della soluzione è una sequenza di segmenti unitari, ciascuno dei
  quali unisce i centri di due celle adiacenti, che hanno quindi coordinate
  in virgola mobile.

Ogni coppia elenca i suoi due punti in ordine lessicografico, confrontando
ogni punto come coppia `(x, y)`: viene prima il punto con la `x` minore, e
quello con la `y` minore quando le `x` sono uguali. Una data coppia ha quindi
un'unica rappresentazione canonica, indipendente da come è stata calcolata, e
l'output può essere dato a renderer che invertono o specchiano un asse senza
alcuna ipotesi sul verso in cui un segmento è stato percorso.

### Modello matematico

La geometria e l'algebra del modello si basano su uno spazio affine `E` il cui
gruppo delle traslazioni è uno spazio vettoriale euclideo `V` di dimensione
2: lo spazio vettoriale reale `C` dei numeri complessi (dotato del prodotto
scalare standard, definito come la parte reale del prodotto hermitiano, che
induce naturalmente la norma `||v|| :=
sqrt(<v, v>) = sqrt(Re(v * conj(v))) = sqrt(Re(v)**2 + Im(v)**2) = |v|`,
la quale permette di definire la distanza `d(P, Q) := ||Q - P||` tra due
punti di `E`, e l'angolo `theta := arccos(<v, w> / (||v|| * ||w||))` tra due
vettori non nulli), insieme alle proprietà e alla terminologia usuale ad essi
associate e da essi derivate. Punti e vettori sono rappresentati da numeri
complessi; i risultati restituiti al chiamante sono espressi tramite le loro
parti reale e immaginaria, come coordinate cartesiane. Con l'identificazione
`z <-> (Re(z), Im(z))`, il sistema di riferimento `(O; x, y)` di *Coordinate*
corrisponde al riferimento canonico `(0; 1, i)` di `C`.

Le direzioni Est, Nord, Ovest e Sud sono codificate dall'indice `d` in
`{0, 1, 2, 3}`, in quest'ordine, e modellate dal vettore unitario (versore)
`i**d` (`i` è l'unità immaginaria, `complex(0, 1)` nel codice), cioè `1`,
`i`, `-1` e `-i`. Quindi:

* `z + i**d` è la cella adiacente alla cella `z` nella direzione `d`: il lato
  di una cella è 1, quindi dà le coordinate della cella successiva;
* la funzione `d -> d ^ 2` (XOR bit a bit con 2) associa a ogni direzione
  quella opposta, perché `i**(d ^ 2) == -(i**d)`;
* moltiplicare un vettore per `i` lo ruota di `pi / 2` in senso antiorario,
  quindi un vettore di direzione `d` diventa un vettore perpendicolare alla
  direzione `d`.

I quattro muri di una cella sono i lati del suo quadrato. Sono indicizzati
come le direzioni: il muro `w` in `{0, 1, 2, 3}` è il lato Est, Nord, Ovest o
Sud della cella `z`, cioè il lato che `z` e la cella adiacente `z + i**w`
hanno in comune; la retta che lo contiene ha `i * i**w` come vettore
direttore, che è perpendicolare a `i**w`. Il muro tra due celle adiacenti è
memorizzato due volte, come muro `w` di `z` e come muro `w ^ 2` di `z + i**w`,
e le due copie vengono sempre modificate insieme.

### Labirinti perfetti e imperfetti

Un labirinto perfetto ha esattamente un cammino tra due qualsiasi celle
visitabili; uno imperfetto ne ha più di uno tra alcune coppie di celle, cioè
contiene dei cicli. Un labirinto imperfetto viene costruito prima come
perfetto, con uno qualsiasi dei due algoritmi di generazione, e poi
modificato da un passaggio di post-elaborazione. Sulle celle visitabili il
passaggio garantisce che:

* ciascuna di esse sia ancora raggiungibile da ogni altra;
* non ci siano vicoli ciechi (una cella con tre muri chiusi), tranne quelli
  che il pattern rende inevitabili;
* non ci sia nessuna area 3 x 3 completamente aperta (cioè senza alcun muro
  chiuso al suo interno);
* esistano almeno due cicli indipendenti, a meno che il pattern lasci spazio
  per meno di due (con `pattern_42` non succede mai).

I vicoli ciechi che restano dipendono solo dalla forma del pattern e da dove
è posizionato: con `pattern_42` gli unici sono i due alle estremità delle
tasche chiuse del "2". I quattro angoli del labirinto, e la cella o le celle
al suo centro, sono corridoi aperti, salvo che il pattern lo impedisca.

Un labirinto imperfetto richiede almeno 2 righe, 2 colonne e 6 celle (2 x 3
oppure 3 x 2), altrimenti viene sollevato `MazeValueError`. Il tipo di
labirinto si può scegliere per una singola chiamata con
`generate(algorithm, perfect=False)`.

```python
>>> maze = MazeGenerator(9, 9, entry=(0, 0), _exit=(8, 8), seed=3)
>>> maze.generate("algebraic_traversal")
>>> len(maze.get_segments())              # un 9 x 9 perfetto: 100 muri
100
>>> maze.generate("algebraic_traversal", perfect=False)
>>> len(maze.get_segments()) < 100        # con i cicli: meno muri
True

```

### Algoritmi di generazione

L'algoritmo si sceglie per nome in `generate`.

<table>
  <tr><th>Nome</th><th>Descrizione</th></tr>
  <tr><td><code>"algebraic_traversal"</code></td>
      <td>L'<em>Algebraic Traversal</em>, un algoritmo personale. Ogni cella
          conserva le direzioni ancora permesse e il suo posto nell'ordine
          di scoperta; quando l'esplorazione in avanti si esaurisce, il
          percorso torna indietro lungo quell'ordine, senza una pila
          esplicita. Produce corridoi lunghi e tortuosi. Si chiama
          algebrico per via della modellizzazione dei suoi stati e delle
          sue operazioni (vedere <a href="#modello-matematico">Modello
          matematico</a>): per esempio, la cella adiacente a
          <code>z</code> nella direzione <code>d</code> è
          <code>z + i**d</code>, la direzione opposta è <code>d ^ 2</code>
          e la presenza di direzioni ancora permesse si verifica tramite
          una somma.</td></tr>
  <tr><td><code>"wilson"</code></td>
      <td>L'algoritmo di Wilson, basato su camminate casuali con
          cancellazione dei cicli: genera un labirinto perfetto sulle celle
          visitabili come campione della distribuzione uniforme, quindi
          senza distorsioni: nessuna caratteristica del labirinto, come i
          corridoi lunghi o i vicoli ciechi, è favorita. I muri di ogni
          camminata vengono rimossi dall'albero verso il punto di partenza
          della camminata, così in un'animazione ogni ramo cresce fuori
          dall'albero.</td></tr>
</table>

In entrambi i casi i muri rimossi formano un albero che copre tutte le celle
visitabili, ed è per questo che queste devono formare una regione connessa.

### Algoritmi di risoluzione

L'algoritmo si sceglie per nome in `solve`.

<table>
  <tr><th>Nome</th><th>Descrizione</th></tr>
  <tr><td><code>"bfs"</code></td>
      <td>Ricerca in ampiezza, dall'uscita all'ingresso.</td></tr>
  <tr><td><code>"a_star"</code></td>
      <td>Ricerca A*, dall'uscita all'ingresso, con la distanza di
          Manhattan come euristica.</td></tr>
</table>

Entrambi restituiscono un cammino minimo, elencato dall'ingresso all'uscita, e
lasciano il labirinto invariato. In un labirinto perfetto il cammino è unico,
quindi restituiscono lo stesso; in uno imperfetto possono esserci più cammini
minimi, e i due algoritmi non devono per forza restituire lo stesso.

```python
>>> maze = MazeGenerator(9, 9, entry=(0, 0), _exit=(8, 8), seed=3)
>>> maze.generate("wilson")
>>> maze.solve("bfs") == maze.solve("a_star")   # perfetto: cammino unico
True

```

### Generazione e soluzione passo passo

Con `animation=True`, `generate` e `solve` restituiscono un generatore che
produce un segmento alla volta: il muro il cui stato è appena cambiato, oppure
il segmento successivo del cammino, dall'ingresso all'uscita. Tra un passo e
l'altro il labirinto può essere ispezionato, quindi il generatore si può
usare, per esempio, per mostrare la costruzione o la soluzione come
un'animazione, disegnando ogni segmento man mano che arriva.

Il labirinto risulta generato solo quando il generatore è esaurito: se il
generatore viene abbandonato a metà, il labirinto resta generato solo in
parte e non può essere risolto (`solve` solleva `MazeValueError`).

```python
>>> maze = MazeGenerator(6, 4, entry=(0, 0), _exit=(5, 3), seed=7)
>>> steps = maze.generate("wilson", animation=True)
>>> next(steps)                           # il primo muro rimosso
((2, 2), (2, 3))
>>> len(maze.get_segments())
57
>>> for _ in steps:
...     pass
>>> len(maze.get_segments())
35

```

La soluzione si può seguire allo stesso modo:

```python
>>> walker = maze.solve("bfs", animation=True)
>>> next(walker)                          # il primo segmento del cammino
((0.5, 2.5), (0.5, 3.5))
>>> len(list(walker)) + 1 == len(maze.solve("bfs"))
True

```

### Accesso alla struttura

<table>
  <tr><th>Chiamata</th><th>Risultato</th></tr>
  <tr><td><code>get_segments()</code></td>
      <td>I muri attualmente presenti, un segmento unitario
          <code>((x1, y1), (x2, y2))</code> per ciascuno, compreso il
          contorno esterno.</td></tr>
  <tr><td><code>get_entry()</code>, <code>get_exit()</code></td>
      <td>Il quadrato della cella, come suoi vertici in basso a sinistra e
          in alto a destra.</td></tr>
  <tr><td><code>get_pattern()</code></td>
      <td>I quadrati delle celle del pattern, nella stessa forma.</td></tr>
  <tr><td><code>str(maze)</code></td>
      <td>Una cifra esadecimale per ogni cella, righe dall'alto in basso;
          un bit a 1 è un muro chiuso: 1 nord, 2 est, 4 sud, 8 ovest. Poi
          una riga vuota, l'ingresso e l'uscita.</td></tr>
  <tr><td><code>columns</code>, <code>rows</code></td>
      <td>Dimensione del labirinto (sola lettura).</td></tr>
</table>

```python
>>> maze = MazeGenerator(6, 4, entry=(0, 0), _exit=(5, 3), seed=7)
>>> maze.generate("wilson")
>>> maze.get_entry(), maze.get_exit()
(((0, 3), (1, 4)), ((5, 0), (6, 1)))
>>> len(maze.get_segments())              # all'inizio 58 muri, 23 rimossi
35
>>> print(maze, end="")
9793bb
c16c2a
941782
c7c7ee
<BLANKLINE>
0,0
5,3

```

### Accesso a una soluzione

`solve(algorithm)` restituisce un cammino minimo dall'ingresso all'uscita
come lista di segmenti unitari che uniscono i centri di celle adiacenti,
nell'ordine di percorrenza. `serialize(algorithm)` restituisce il testo di
`str(maze)` seguito dallo stesso cammino, come una lettera (`N`, `E`, `S`,
`W`) per ogni passo. Entrambi sollevano `MazeValueError` se il labirinto non
è stato ancora generato.

```python
>>> path = maze.solve("bfs")
>>> path[0]                               # dal centro dell'ingresso
((0.5, 2.5), (0.5, 3.5))
>>> len(path) == len(maze.solve("a_star"))
True
>>> maze.serialize("bfs").splitlines()[-1]
'SEENESESES'

```

### Stato dell'istanza

Lo stato dell'istanza resta coerente qualunque sia l'ordine in cui vengono
chiamati i metodi pubblici:

* *Generato o no.* Un labirinto risulta generato solo quando la sua
  generazione è terminata. Con `animation=True` (in `generate`) questo
  avviene quando il generatore restituito è esaurito (il suo
  `StopIteration`), non quando viene ricevuto l'ultimo segmento. Fino ad
  allora `solve` solleva `MazeValueError`.
* *Osservabilità.* Il reticolo viene aggiornato prima che ogni segmento venga
  prodotto, quindi tra due chiamate a `next()` l'istanza si trova in uno
  stato intermedio ben definito, che si può ispezionare con `get_segments` o
  `str`.
* *Ripristino.* `generate` e `add_pattern` ripristinano per prima cosa il
  reticolo iniziale, con il pattern applicato se c'è. Ogni generatore
  restituito da `generate` e `solve` per il labirinto precedente viene chiuso
  (se lo si fa avanzare solleva `StopIteration`) e il labirinto viene
  contrassegnato come non generato.
* *Validazione.* Gli argomenti vengono controllati prima di modificare
  qualsiasi stato, quindi una chiamata rifiutata per un argomento non valido
  lascia l'istanza invariata.
* *Risoluzione.* I risolutori non modificano il reticolo. Se ne può eseguire
  un numero qualsiasi, con lo stesso algoritmo o con algoritmi diversi, sullo
  stesso labirinto generato; con `animation=True` (in `solve`), i loro
  generatori possono avanzare indipendentemente l'uno dall'altro.
* *Riproducibilità.* L'istanza possiede un `random.Random` inizializzato con
  `seed`; lo stato globale di `random` non viene né letto né modificato. Solo
  `generate` estrae numeri casuali, sia per costruire il labirinto perfetto
  sia, se richiesto, nel passaggio di post-elaborazione dell'imperfetto;
  `add_pattern` e i risolutori non ne estraggono. Con `animation=True` (in
  `generate`) le estrazioni sono le stesse e nello stesso ordine, ma
  avvengono passo passo, man mano che il generatore avanza. Quindi due
  istanze con lo stesso `seed`, sottoposte alla stessa sequenza di chiamate,
  generano gli stessi labirinti, con o senza `animation`. Su una stessa
  istanza, invece, ogni chiamata a `generate` continua il flusso da dove
  l'aveva lasciato la precedente, così ogni labirinto completato è costruito
  con valori del flusso che i precedenti non hanno usato.

  ```python
  >>> maze = MazeGenerator(6, 4, entry=(0, 0), _exit=(5, 3), seed=7)
  >>> maze.generate("wilson")
  >>> first = str(maze)
  >>> maze.generate("wilson")               # scarta il primo labirinto
  >>> first != str(maze)                    # il flusso continua: un altro
  True
  >>> other = MazeGenerator(6, 4, entry=(0, 0), _exit=(5, 3), seed=7)
  >>> other.generate("wilson")
  >>> other.generate("wilson")
  >>> str(other) == str(maze)               # stesso seme, stesse chiamate
  True

  ```

  `random` non garantisce che i suoi algoritmi siano stabili tra le versioni
  di Python: lo stesso seme ha dato labirinti identici da Python 3.10 a 3.14
  nei test svolti, il che è un'osservazione e non una garanzia.

### Errori

Ogni errore segnalato dal pacchetto deriva da `MazeError`. I tipi non validi
sollevano `MazeTypeError` (anche un `TypeError`), i valori non validi
`MazeValueError` (anche un `ValueError`); il pattern ha i propri
`MazePatternTypeError` e `MazePatternValueError`, che derivano da questi.

```python
>>> from mazegen import MazeError
>>> try:
...     MazeGenerator(0, 4, entry=(0, 0), _exit=(1, 1), seed=1)
... except MazeError as error:
...     print(type(error).__name__, "-", error)
MazeValueError - Columns must be greater than or equal to 1.

```

Il messaggio dell'errore è in inglese, e l'esempio lo mostra com'è:
«Columns must be greater than or equal to 1» significa «Le colonne devono
essere maggiori o uguali a 1».

### Controlli di qualità

Il pacchetto viene controllato con gli strumenti dell'extra `dev`, le cui
versioni sono fissate in `pyproject.toml`:

<table>
  <tr><th>Strumento</th><th>Cosa controlla</th></tr>
  <tr><td>flake8</td>
      <td>Lo stile del codice, con le sue impostazioni predefinite.</td></tr>
  <tr><td>mypy</td>
      <td>I suggerimenti di tipo, in modalità strict
          (<code>--strict</code>). Il pacchetto è tipizzato: include il
          marcatore PEP 561 <code>py.typed</code>.</td></tr>
  <tr><td>Ruff</td>
      <td>I docstring: la loro forma, nella convenzione NumPy, e la loro
          coerenza con il codice (regole <code>D</code> e
          <code>DOC</code>).</td></tr>
  <tr><td>pytest</td>
      <td>Gli esempi nei docstring (doctest).</td></tr>
</table>

Per lanciarli sul contenuto dell'archivio:

```sh
pip install "mazegen-1.2.0.tar.gz[dev]"
tar xzf mazegen-1.2.0.tar.gz
cd mazegen-1.2.0
flake8 mazegen
mypy mazegen --strict
ruff check mazegen
pytest
```

Anche gli esempi di questa pagina si possono eseguire, dalla stessa cartella:
`python -m doctest -o NORMALIZE_WHITESPACE README_MAZEGEN.md`.

### Riferimenti bibliografici

#### Matematica

* Kieran G. O'Grady, *Algebra Lineare e Geometria*, Sapienza Università di
  Roma.
* Edoardo Sernesi, *Geometria 1*, seconda edizione riveduta e ampliata,
  Bollati Boringhieri.

#### Algoritmi

* David B. Wilson, "Generating random spanning trees more quickly than the
  cover time", STOC '96, Philadelphia, ACM, 1996.
* Peter E. Hart, Nils J. Nilsson, Bertram Raphael, "A formal basis for the
  heuristic determination of minimum cost paths", IEEE Transactions on
  Systems Science and Cybernetics 4(2), 100-107, 1968.
* Edward F. Moore, "The shortest path through a maze", Proceedings of the
  International Symposium on the Theory of Switching, Part II, Harvard
  University Press, 1959, pp. 285-292.
* Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein,
  *Introduction to Algorithms*, quarta edizione, The MIT Press, 2022.

#### Python e strumenti

* numpydoc, "Style guide":
  <https://numpydoc.readthedocs.io/en/latest/format.html>
* PEP 8, "Style Guide for Python Code":
  <https://peps.python.org/pep-0008/>
* PEP 561, "Distributing and Packaging Type Information":
  <https://peps.python.org/pep-0561/>
* mypy, "The mypy command line":
  <https://mypy.readthedocs.io/en/latest/command_line.html>
* Flake8, "Your Tool For Style Guide Enforcement":
  <https://flake8.pycqa.org/>
* Ruff, documentation:
  <https://docs.astral.sh/ruff/>
* pytest, "How to run doctests":
  <https://docs.pytest.org/doctest.html>

### Autori

**Alessio Severi** — architettura e sviluppo del pacchetto `mazegen`.

* Architettura del pacchetto e progettazione tecnica.
* Implementazione di tutto il codice sorgente Python, docstring incluse.
* Debug e validazione dei metodi di `MazeGenerator` e del pacchetto nel suo
  insieme.
* Configurazione della costruzione e del packaging, e verifica della
  costruzione e dell'installazione.
* Documentazione del pacchetto.

**James Gonzales Oyolo** — verifica e test del pacchetto `mazegen`.

* Verifica dell'installazione dall'archivio, seguendo le istruzioni di questo
  documento.
* Controlli del pacchetto: gli algoritmi di generazione e di risoluzione, e la
  gestione dei parametri non validi.
* Controllo dei file di output dei labirinti generati con il pacchetto, con
  `maze_analyzer.py`, lo script fornito con il subject.
* Esecuzione dei controlli di qualità descritti nella sezione «Controlli di
  qualità».
* Verifica dei requisiti del subject che riguardano il pacchetto, compresi
  quelli bonus.

### Licenza

Copyright (C) 2026 Alessio Severi

`mazegen` è distribuito sotto la GNU General Public License versione 3
soltanto (`GPL-3.0-only`). Il testo completo della licenza è in `LICENSE.md`.

## Controlli di qualità del progetto

L'intero progetto, non solo `mazegen`, si controlla con queste regole del
Makefile, nell'ambiente `.venv`:

<table>
  <tr><th>Regola</th><th>Cosa esegue</th></tr>
  <tr><td><code>make lint</code></td>
      <td>flake8, poi mypy con le opzioni che chiede il subject
          (<code>--warn-return-any --warn-unused-ignores
          --ignore-missing-imports --disallow-untyped-defs
          --check-untyped-defs</code>).</td></tr>
  <tr><td><code>make lint-strict</code></td>
      <td>flake8, poi <code>mypy --strict</code>.</td></tr>
  <tr><td><code>make check</code></td>
      <td><code>lint-strict</code>, poi Ruff sui docstring (convenzione
          NumPy, regole <code>D</code> e <code>DOC</code>) e pytest, che
          esegue gli esempi nei docstring (doctest).</td></tr>
</table>

Le versioni degli strumenti sono fissate in `requirements-dev.txt`. Anche i
file di output sono stati controllati con `maze_analyzer.py` (vedere
[File di output](#file-di-output)).

## Gestione del team e del progetto

### Ruoli

**Alessio Severi** — architettura e sviluppo del software.

* Architettura del software e progettazione tecnica, compresa la divisione
  in moduli e in pacchetti, tra i quali i pacchetti standalone `mazegen`,
  `graphics` e `graphics_utils`.
* Implementazione di tutto il codice sorgente Python, docstring incluse.
* Progettazione dell'interfaccia utente, stile grafico e temi di colore.
* Integrazione dei moduli e dei pacchetti nell'applicazione.
* Debug e validazione a ogni livello: i singoli moduli, i pacchetti e
  l'applicazione nel suo insieme.
* Configurazione della costruzione e del packaging di `mazegen`; Makefile e
  strumenti del progetto; verifica della costruzione e dell'installazione.
* Documentazione dell'intero progetto.

**James Gonzales Oyolo** — verifica e test del progetto.

* Verifica dell'installazione e dell'esecuzione da una copia pulita del
  progetto, seguendo le istruzioni di questo README.
* Controlli dell'applicazione: il menu, gli algoritmi, i temi e le
  animazioni, i comandi da tastiera e la gestione dei file di configurazione
  non validi.
* Controllo dei file di output con `maze_analyzer.py`, lo script fornito con il
  subject.
* Esecuzione dei controlli di qualità (`make check`) e dei controlli del
  pacchetto (`make test-package`, `make run-with-package`).
* Verifica dei requisiti del subject, compresi quelli bonus.

Gli autori hanno pianificato insieme di aggiungere il tema Ariadne (vedi
[Temi](#temi)), ispirato al labirinto greco, nel quale il percorso minimo
dall'ingresso all'uscita ricorda il filo di Arianna.

### Pianificazione ed evoluzione del progetto

La struttura del progetto è stata definita all'inizio, prima di scrivere
qualsiasi riga di codice. Il piano era implementare ogni componente in modo
modulare, con compiti precisi e distinti, e integrarli tutti alla perfezione.
Univa una visione d'insieme del progetto a una visione di ogni componente a
grandi linee: il lavoro non era ancora pianificato nel dettaglio per ogni
singolo modulo, ma per i pacchetti e per il modulo d'ingresso. Per ciascun
componente progettato è stata stabilita una scadenza.

Il primo pacchetto sviluppato è stato `graphics`, per la visualizzazione,
standalone e senza dipendenze, così da poter essere riutilizzato in progetti
futuri. È stato iniziato per primo perché, senza di esso, nessun dato poteva
essere visualizzato, anche una volta generato. È stato uno sviluppo lungo, con
molti test e molti miglioramenti in corso d'opera, soprattutto per la necessità
di gestire la propagazione degli errori dovuti alla rappresentazione dei float
e agli arrotondamenti nei calcoli: propagandosi, potevano cambiare i pixel da
impostare. Sono state quindi adottate diverse strategie, come passaggi nel
codice che riducono la propagazione degli errori e considerazioni sull'ulp
(unit in the last place). I moduli del pacchetto cooperano, ciascuno con una
responsabilità unica e ben definita, quindi il pacchetto ha richiesto una
progettazione accurata e un quadro chiaro di come funzionasse il tutto,
restando facile da usare: molti meccanismi non hanno bisogno di essere
conosciuti dall'utente, anche se sono documentati.

`graphics_utils` è stato poi creato accanto a `graphics`, per renderne più
facile l'uso. Molte sue funzionalità sono state utili anche per questo
progetto, che aveva l'obiettivo di validare ogni valore a runtime, con messaggi
di errore mirati che rendono facile individuare un valore non valido, e di
usare la tastiera per il disegno in modo facile e intuitivo, senza mostrare i
meccanismi interni.

`mazegen` è stato implementato in seguito, con attenzione non solo alle
richieste del progetto ma anche come progetto creativo, con funzionalità
aggiuntive utili per il riutilizzo del pacchetto.

Ciascun pacchetto è stato testato e corretto singolarmente, con un `main.py`
scritto allo scopo. I tre pacchetti, `graphics`, `graphics_utils` e `mazegen`,
sono stati poi testati integrati insieme, con un ulteriore programma di prova:
gran parte di `rendering.py` deriva da esso, ed è stato ristrutturato e
implementato per l'applicazione solo alla fine.

Successivamente, il progetto è stato completato con gli altri componenti e il
punto d'ingresso, che sono stati sviluppati e integrati.

Infine, è stata sviluppata la gestione del progetto. Per il pacchetto
riutilizzabile `mazegen`: la configurazione del suo packaging, la scelta degli
strumenti, e la costruzione e l'installazione del pacchetto. Per l'intero
progetto: la configurazione degli strumenti, la gestione e l'installazione
dell'ambiente, e la gestione delle dipendenze. L'installazione e l'esecuzione
sono state testate su macOS e Linux.

### Cosa ha funzionato bene e cosa si potrebbe migliorare

L'approccio modulare ha funzionato bene: per esempio, aggiungere un algoritmo
di generazione resta semplice, grazie alla progettazione modulare della classe
del pacchetto `mazegen`. Sono risultate soddisfacenti anche la stesura dei
docstring e la scelta della convenzione NumPy, adatta a un progetto con basi
scientifiche.

Con più tempo, si potrebbero migliorare due cose:

* la dimensione del pixel è scelta dal rapporto d'aspetto di una cella di
  carattere solo sui sistemi POSIX; lo stesso comportamento si potrebbe
  estendere a Windows (vedere
  [Dimensione del terminale](#dimensione-del-terminale));
* la dimensione del labirinto è limitata da un tetto fisso (500 colonne e
  500 righe); si potrebbe aggiungere un modulo o un pacchetto che gestisca la
  memoria, con un limite personalizzato sulla macchina in cui gira
  l'applicazione, che renderebbe più robusto e personalizzabile ciò che ora è
  gestito da quel tetto fisso e, come ultima risorsa, come `MemoryError`
  (vedere [Comportamento dell'applicazione](#comportamento-dellapplicazione)).

Per il resto, le scelte compiute sono confermate.

### Strumenti usati

Nello sviluppo sono stati usati questi strumenti:

* Python 3.10 o successivo, con `venv` e `pip` per gli ambienti virtuali e le
  dipendenze;
* `make`, per le regole del Makefile (vedere [Istruzioni](#istruzioni));
* Visual Studio Code, come editor;
* flake8 e mypy, per lo stile e i tipi (`make lint` e `make lint-strict`);
* Ruff, per i docstring, nella convenzione NumPy (vedere
  [Controlli di qualità del progetto](#controlli-di-qualità-del-progetto));
* pytest, per gli esempi dei docstring e i test;
* `build`, per costruire l'archivio di `mazegen`.

## Risorse

### Riferimenti classici

* Subject del progetto, *A-Maze-ing*, 42.
* I riferimenti di `mazegen` (matematica, algoritmi, Python e strumenti) sono
  nella sua sezione [Riferimenti bibliografici](#riferimenti-bibliografici).
* Textual, documentazione: <https://textual.textualize.io/>
* Rich, documentazione: <https://rich.readthedocs.io/>
* Documentazione di Python: <https://docs.python.org/3/>
* Documentazione di Python, "Floating-Point Arithmetic: Issues and
  Limitations":
  <https://docs.python.org/3/tutorial/floatingpoint.html>
* Documentazione di Python, `math.ulp`:
  <https://docs.python.org/3/library/math.html#math.ulp>
* Codici di escape ANSI, per i colori del terminale:
  <https://en.wikipedia.org/wiki/ANSI_escape_code>

### Uso dell'IA

È stata usata l'intelligenza artificiale (un assistente IA) per le attività
seguenti:

* controllo degli errori di battitura nei docstring e nei file README
  (i cui contenuti sono stati interamente redatti dall'autore);
* controlli del progetto a ogni sua modifica: ricerche nei file del progetto,
  per verificare che gli altri file non seguano ancora la versione precedente,
  per esempio che i nomi dei metodi siano aggiornati;
* generazione delle immagini SVG della [tabella dei colori](#colors)
  (`docs/colors/`).

## Licenza del progetto

Copyright (C) 2026 Alessio Severi

Il progetto è distribuito con la GNU General Public License versione 3 soltanto
(`GPL-3.0-only`). Il testo completo della licenza è in `LICENSE.md`.
