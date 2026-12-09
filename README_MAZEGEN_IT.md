*Questo progetto è stato creato nell'ambito del curriculum di 42 da aseveri,
elvigonz.*

# mazegen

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

## Installazione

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

## Esempio di base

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

## Parametri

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

## Coordinate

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

## Modello matematico

La geometria e l'algebra del modello si basano su uno spazio affine `E` il cui
gruppo delle traslazioni è uno spazio vettoriale euclideo `V` di dimensione
2: lo spazio vettoriale reale `C` dei numeri complessi (dotato del prodotto
scalare standard, definito come la parte reale del prodotto hermitiano, che
induce naturalmente la norma `||v|| := sqrt(<v,
v>) = sqrt(Re(v * conj(v))) = sqrt(Re(v)**2 + Im(v)**2) = |v|`,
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

## Labirinti perfetti e imperfetti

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

## Algoritmi di generazione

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

## Algoritmi di risoluzione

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

## Generazione e soluzione passo passo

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

## Accesso alla struttura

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

## Accesso a una soluzione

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

## Stato dell'istanza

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

## Errori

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

## Controlli di qualità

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

## Riferimenti bibliografici

### Matematica

* Kieran G. O'Grady, *Algebra Lineare e Geometria*, Sapienza Università di
  Roma.
* Edoardo Sernesi, *Geometria 1*, seconda edizione riveduta e ampliata,
  Bollati Boringhieri.

### Algoritmi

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

### Python e strumenti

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

## Autori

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

## Licenza

Copyright (C) 2026 Alessio Severi

`mazegen` è distribuito sotto la GNU General Public License versione 3
soltanto (`GPL-3.0-only`). Il testo completo della licenza è in `LICENSE.md`.
