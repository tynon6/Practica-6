# Ejercicio 2. Simulación de autómatas de pila en el software interactivo

Se agregó la sección **Pila** a la aplicación. El dibujo reutiliza el lienzo interactivo de la
Práctica 5 (`LienzoInteractivo`), con el mismo acomodo por capas, el arrastre de estados y el
resaltado. La simulación está en módulos que no dependen de Flet.

## Organización del código

| Archivo | Capa | Contenido |
|---|---|---|
| [`src/automata_pila.py`](../../src/automata_pila.py) | Modelo (sin Flet) | Transiciones, operación sobre la pila, validación, determinismo, lectura y escritura en texto, `.jff` y `.json`, y listas de cadenas |
| [`src/simulacion_pila.py`](../../src/simulacion_pila.py) | Simulación (sin Flet) | Configuraciones, búsqueda por niveles, recorrido aceptado, límites, tabla del recorrido y veredicto |
| [`src/disposicion.py`](../../src/disposicion.py) | Cálculo del dibujo (sin Flet) | Se agregaron `aristas_en_renglones` (una etiqueta por renglón) y `posicion_etiqueta`; los bucles ahora también evitan las curvas que pasan cerca del estado |
| [`src/dibujo.py`](../../src/dibujo.py) | Dibujo | `LienzoInteractivo.mostrar_grafo` dibuja cualquier autómata dado como estados y aristas; las etiquetas pueden tener varios renglones |
| [`src/app.py`](../../src/app.py) | Interfaz | Sección Pila (`vista_pila`) y dibujo de la pila (`dibujar_pila`) |
| [`scripts/pila.py`](../../scripts/pila.py) | Herramienta | Reporte en Markdown con la definición, las pruebas y los recorridos de un autómata |

La interfaz solo llama a `simulacion_pila.simular` y pinta lo que devuelve. Las pruebas importan los
módulos de modelo y simulación, así que corren sin abrir la interfaz.

## 2.1 Definición y dibujo del autómata

### Formas de cargar un autómata

1. **Desde la lista**: muestra los `.jff` de tipo *pda* y los `.json` de autómatas de pila que haya en
   `automatas/`, `casos/` y `salidas/`. Los autómatas finitos no aparecen aquí; siguen en las otras
   secciones.
2. **Definiéndolo en el editor** (*Definir o editar el autómata*):

   | Campo | Ejemplo |
   |---|---|
   | Estados | `q0, q1, q2` (si se deja vacío, se toman de las transiciones) |
   | Inicial | `q0` |
   | Finales | `q2` |
   | Símbolo inicial de pila | `Z` |
   | Transiciones, una por renglón: `origen, lee, saca, mete, destino` | `q0, a, Z, YZ, q0` |

   `λ`, `ε`, `eps`, `lambda` o un campo vacío significan λ. En *saca* y *mete* el primer símbolo es el
   tope, igual que en JFLAP. **Aplicar definición** valida y dibuja el autómata. Si un estado no existe
   o un renglón no tiene cinco campos, se muestra el error sin perder lo escrito.
3. **Editando uno cargado**: al cargar un archivo, el editor se llena con su definición. Se puede
   modificar y aplicar; los estados que ya existían conservan su posición.

**Guardar .jff y .json** escribe el autómata en `salidas/pila/`. El `.jff` lleva las posiciones del
lienzo, así que en JFLAP se ve igual que en el software. Solo se genera si el símbolo inicial es `Z`,
porque JFLAP no admite otro.

El **criterio de aceptación** (estado final o pila vacía) se elige en la parte superior. JFLAP no lo
guarda en el `.jff`, así que al cargar un archivo se propone *estado final* si tiene estados finales y
*pila vacía* si no tiene.

### Dibujo

| Elemento | Representación |
|---|---|
| Estado | Círculo con su nombre |
| Estado inicial | Flecha que entra por la izquierda |
| Estado final | Doble círculo |
| Transición | Etiqueta `lee, saca ; mete` |
| Varias transiciones entre los mismos estados | Una sola flecha con una etiqueta por renglón |
| Ciclo sobre un estado | Bucle hacia la dirección más libre |

Debajo del lienzo hay una *Tabla de transiciones* con las columnas Origen, Lee, Saca, Mete y Destino, y
arriba un resumen con la 7-tupla, si el autómata es determinista y el número de transiciones.

Las etiquetas de varios renglones se alejan de la curva en proporción al número de renglones
(`posicion_etiqueta`), para que no queden encima de la flecha. Además se corrigió un detalle de la
Práctica 5: si una curva pasaba justo encima de un estado con bucle, el bucle podía quedar encimado.
Ahora esa dirección también cuenta como ocupada y el bucle sale por otro lado. Hay una prueba para este
caso: `test_bucle_evita_las_curvas_que_pasan_cerca`.

## 2.2 Simulación gráfica

### Configuraciones

Una **configuración** es la tripleta (estado, posición en la cadena, pila). La configuración inicial es
(q₀, 0, Z). Una transición `lee, saca ; mete` se puede aplicar a una configuración si:

1. sale del estado de la configuración;
2. la entrada pendiente empieza con *lee* (siempre se cumple si *lee* es λ);
3. el tope de la pila coincide con *saca* (siempre se cumple si *saca* es λ).

Al aplicarla se avanza `len(lee)` posiciones (**cero si es λ**), se retira *saca* y se coloca *mete*
(`aplicar_pila`).

### Búsqueda por niveles

`simular` hace un recorrido en anchura sobre las configuraciones:

- El nivel 0 es la configuración inicial.
- El nivel k + 1 contiene todas las configuraciones **nuevas** que se obtienen aplicando una
  transición a alguna del nivel k. En un autómata no determinista, una configuración puede dar
  varias; en uno determinista, a lo más una.
- Una configuración que ya apareció no se vuelve a explorar. Así terminan los ciclos λ que no cambian
  nada, como `λ, λ ; λ` sobre un mismo estado.
- La búsqueda se detiene en el primer nivel donde alguna configuración **acepta**, o cuando ya no hay
  configuraciones nuevas.

Una configuración acepta si **ya se consumió toda la cadena** y además:

- por estado final: el estado está en F;
- por pila vacía: la pila no tiene símbolos.

Por lo tanto, la cadena se acepta si **al menos un recorrido** termina en una configuración que acepta,
como pide el enunciado.

**Límites.** Un ciclo λ que solo apila, como `λ, λ ; A`, produce configuraciones nuevas sin fin. Para
que la simulación termine siempre, se descartan las pilas de más de 2·|w| + 20 símbolos y se detiene la
búsqueda después de 400 niveles o 20 000 configuraciones. Si se alcanzó un límite y no se encontró
aceptación, el veredicto lo dice: *«La cadena se RECHAZA dentro de los límites de búsqueda»*. Con los
autómatas de la práctica nunca se llega a estos límites.

### Dos formas de avanzar

El selector **Avance** permite ver la simulación de dos maneras. En ambas, los botones
**|◀ ◀ ▶ ▶|** llevan al inicio, retroceden, avanzan o llevan al final.

**1. Recorrido: una transición por paso.** Muestra un solo recorrido, una transición a la vez:

- el **recorrido que acepta** si la cadena se acepta;
- si se rechaza, el que **llegó más lejos** en la cadena, para ver dónde se atoró.

En cada paso:

- se resaltan en naranja el estado actual y la arista de la transición usada;
- la cadena muestra en naranja la parte ya leída y en gris la entrada pendiente;
- el detalle indica la transición exacta (`q0 --a, Z ; YZ--> q0`), su efecto en palabras (*se apila Y
  al leer a*), el estado, la entrada pendiente, el tope y la pila completa;
- a la derecha se dibuja la **pila vertical, con el tope arriba y resaltado**;
- abajo crece la tabla del recorrido (estado, entrada pendiente, pila con el tope a la derecha y
  transición), con el mismo formato que el Anexo 1.

**2. Todas las configuraciones por paso.** Muestra cada nivel de la búsqueda, para ver el no
determinismo:

- se resaltan **todos** los estados donde hay alguna configuración y todas las transiciones usadas
  para llegar a ese nivel;
- la tabla lista cada configuración distinta con su estado, entrada pendiente, pila y la transición
  por la que se llegó. Así se distinguen dos configuraciones con el mismo estado pero distinta pila o
  distinta posición;
- la configuración que acepta se marca con *acepta*.

Al llegar al último paso aparece el veredicto: **«La cadena se ACEPTA»** en verde o **«La cadena se
RECHAZA»** en rojo.

### Transiciones λ

Una transición λ es un paso más del recorrido: en el paso 3 de `abba` en `palindromos-par`, el estado
cambia de q0 a q1, pero la parte leída y la pila son las mismas. En el modo de configuraciones, el
nivel 1 de `abba` ya contiene a la vez (q0, `bba`, `Za`) y (q1, `abba`, `Z`): el autómata leyó la *a*
o tomó la transición λ.

## 2.3 Pruebas automatizadas

| Archivo | Pruebas | Qué verifica |
|---|---|---|
| `tests/test_automata_pila.py` | 35 | **Operaciones de pila** (apilar, desapilar, cambiar, varios símbolos con el tope a la izquierda como en JFLAP, tope que no coincide, pila vacía); definición por texto y sinónimos de λ; errores de definición; ida y vuelta en texto, `.jff` y `.json`; rechazo de `.jff` que no son de pila; detección de determinismo; aristas con varios renglones y posición de sus etiquetas; bucles que evitan curvas cercanas |
| `tests/test_simulacion_pila.py` | 79 | **Comparación con los casos de JFLAP**: cada cadena de `casos/practica6/*.txt` contra su autómata; coincidencia con el lenguaje en **todas** las cadenas de *a* y *b* hasta longitud 8, contra un verificador independiente escrito en Python; reproducción exacta de la tabla del Anexo 1; **transiciones λ** que no consumen entrada; ciclos λ que terminan y ciclos que apilan sin fin cortados por el límite; recorrido válido (cada movimiento sale de la configuración anterior); no determinismo con varias configuraciones por nivel y sin repetidas; **aceptación y rechazo** con los dos criterios; cadena vacía; símbolos fuera del alfabeto |

Las pruebas de `test_coincide_con_los_casos_de_jflap` se generan a partir de los archivos de
`casos/practica6/`, así que al agregar la lista de un ejercicio de la Lista 5 se prueba sin escribir
código.

Todas las pruebas, incluidas las de prácticas anteriores, aprueban con Python 3.11, 3.12 y 3.13 en la
integración continua (`.github/workflows/pruebas.yml`) y en los contenedores del curso
(`docker compose run --rm py311 pytest -q`, etc.).

## Capturas del software en funcionamiento

**Definición de `anbn` en el editor**, con el estado q1 reubicado; su bucle cambió de lado para no
encimarse:

![Editor de autómatas de pila](../../evidencias/practica6/sw-01-definicion.png)

**`aabb` en `anbn`, paso 3:** estado q1 y transición `b, Y ; λ` resaltados, `aab` leído, la pila con
`Y` en el tope y la tabla del recorrido hasta ese paso:

![Paso 3 de aabb](../../evidencias/practica6/sw-02-anbn-paso3.png)

**Resultado final de `aabb`:** se acepta en q2 con la transición λ; la tabla es la del Anexo 1:

![aabb aceptada](../../evidencias/practica6/sw-03-anbn-aceptada.png)

**`aab` se rechaza:** se queda en q1 con una `Y` en la pila:

![aab rechazada](../../evidencias/practica6/sw-04-anbn-rechazada.png)

**No determinismo en `palindromos-par`, paso 2 de `abba`:** tres configuraciones distintas a la vez,
cada una con su estado, entrada pendiente y pila:

![Configuraciones de abba](../../evidencias/practica6/sw-05-palindromos-configuraciones.png)

**Último nivel de `abba`:** la configuración que acepta:

![Último nivel de abba](../../evidencias/practica6/sw-06-palindromos-configuraciones-final.png)

**El recorrido que acepta `abba`**, con la transición λ que adivina la mitad en el paso 3:

![Recorrido aceptado de abba](../../evidencias/practica6/sw-07-palindromos-recorrido-aceptado.png)

**`balanceadas` por pila vacía:** al final la pila queda vacía y se acepta:

![Aceptación por pila vacía](../../evidencias/practica6/sw-08-balanceadas-pila-vacia.png)

**El autómata del Anexo** (`anexo.json`, fondo `X` y regreso 2 → 0): el recorrido de `aabb` coincide
con la tabla del enunciado:

![Autómata del anexo](../../evidencias/practica6/sw-09-anexo-tabla.png)

**Estado reubicado arrastrándolo** (q1); sus aristas y su bucle lo siguen:

![Estado reubicado](../../evidencias/practica6/sw-10-estado-reubicado.png)
