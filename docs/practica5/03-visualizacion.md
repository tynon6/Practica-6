# Ejercicio 3. Visualización de autómatas en el software interactivo

Se agregó la sección **Visualizar** a la aplicación. El dibujo se programó directamente sobre el lienzo
de Flet (`flet.canvas`), sin bibliotecas de dibujo de autómatas ni herramientas externas de diagramas.

## Organización del código

El cálculo está separado del dibujo, como pide el enunciado:

| Archivo | Capa | Contenido |
|---|---|---|
| [`src/disposicion.py`](../../src/disposicion.py) | Cálculo (sin Flet) | Posición inicial de los estados, agrupación de transiciones en aristas y geometría de cada arista (rectas, curvas y bucles) |
| [`src/simulacion_grafica.py`](../../src/simulacion_grafica.py) | Cálculo (sin Flet) | Etapas de conversión de un autómata o una expresión y pasos de la simulación: estados activos y transiciones usadas |
| [`src/dibujo.py`](../../src/dibujo.py) | Dibujo | Pinta en el lienzo lo que calcula `disposicion.py`; `LienzoInteractivo` agrega el arrastre y el resaltado |
| [`src/app.py`](../../src/app.py) | Interfaz | Sección Visualizar (`vista_visualizar`) y botón «Ver original y conversiones en Visualizar» de la sección Autómatas |

Las pruebas solo importan los módulos de cálculo, así que corren sin abrir la interfaz.

## 3.1 Dibujo del autómata

### Elementos representados

| Elemento | Representación |
|---|---|
| Estado | Círculo con su nombre |
| Estado inicial | Flecha que entra por la izquierda |
| Estado de aceptación | Doble círculo |
| Transiciones | Una flecha por pareja (origen, destino); si varios símbolos van al mismo destino, se agrupan en una etiqueta como `a,b` o `0-9` |
| Transición λ | Etiqueta `λ` |
| Ciclo sobre un estado | Bucle que sale y regresa al mismo estado |
| Transiciones en ambos sentidos | Dos curvas, una a cada lado de la línea que une los estados |

Sirve para AFD, AFN y AFN-λ, importados desde `.jff`, `.json` o `.xml`, definidos en la sección
Autómatas u obtenidos de una expresión regular.

### Posición inicial: procedimiento por capas

`posiciones_iniciales` (en `disposicion.py`) acomoda los estados así:

1. Calcula la **capa** de cada estado: su distancia, en número de transiciones, desde el estado inicial,
   con un recorrido en anchura. Los estados inalcanzables van en una capa extra al final.
2. Cada capa es una columna, ordenada de izquierda a derecha. El diagrama se lee en el sentido en que
   el autómata consume la cadena.
3. Una capa con más de 5 estados se reparte en varias columnas, para que el dibujo no se convierta en
   una torre.
4. Dentro de una columna, los estados se apilan centrados verticalmente.
5. Las separaciones se ajustan al tamaño del lienzo, entre 100 y 150 px en horizontal y entre 75 y
   115 px en vertical. Si no caben, el lienzo crece y aparece una barra de desplazamiento.

Como cada estado ocupa una pareja (columna, fila) distinta, **ninguna posición se repite**, y la
separación mínima es mayor que el diámetro de un estado.

### Aristas sin que se encimen

`geometria` calcula cada arista como una curva de Bézier cuadrática (inicio, punto de control, fin):

- **Ida y vuelta:** si existen p → q y q → p, ambas se curvan. Como el vector normal apunta hacia lados
  opuestos según el sentido, cada una queda de su lado y sus etiquetas no se juntan.
- **Estados en medio:** una recta que pasaría encima de otro estado se curva cada vez más (alturas de
  30, 45, 60… hasta 300 px, alternando el lado) hasta que la curva queda a más de 28 px del centro de
  cualquier otro estado.
- **Bucles:** se dibujan con una curva de Bézier cúbica. Se elige, entre 16 direcciones, la más
  alejada de las aristas que ya tocan ese estado y de la flecha de inicio, para que el bucle no tape
  nada.
- **Extremos:** cada arista empieza y termina en el borde del círculo, no en su centro, y la punta de
  flecha se orienta con la tangente de la curva.

En autómatas muy densos, por ejemplo un AFN de 20 estados y 150 transiciones después de eliminar λ,
puede no existir un trazo que libre todos los estados. En esos casos el dibujo sigue siendo correcto,
pero conviene reubicar algunos estados arrastrándolos.

### Reubicar arrastrando

Cada estado es un control `GestureDetector` colocado sobre el lienzo. Al arrastrarlo, el evento
`on_pan_update` mueve el estado y se vuelve a calcular la geometría de todas sus aristas, así que estas
lo siguen en tiempo real. Las posiciones se guardan por etapa: si cambias a otra etapa y regresas, el
dibujo conserva tu acomodo. **Reacomodar estados** vuelve a la posición calculada.

### Resultados de las Prácticas 3 y 4

El menú **Automata a dibujar** muestra el original y el resultado de cada conversión:

| Origen | Etapas que se pueden ver |
|---|---|
| Expresión regular (Práctica 4) | AFN-λ (Thompson) → AFN sin λ → AFD por subconjuntos → AFD mínimo |
| Archivo o autómata de la sección Autómatas (Práctica 3) | Original → AFN sin λ (si tenía λ) → AFD por subconjuntos (si no era AFD) → AFD mínimo |

Desde la sección **Autómatas**, el botón «Ver original y conversiones en Visualizar» abre el autómata
actual con todas sus etapas. Las demás secciones (Autómatas, ER a autómata, Autómata a ER y
Validadores) usan el mismo procedimiento de dibujo, en versión fija.

## 3.2 Simulación gráfica

1. Escribir la cadena y pulsar **Iniciar** (o Enter).
2. Avanzar y retroceder símbolo por símbolo con **◀ ▶**, o ir al inicio y al final con **|◀ ▶|**.
3. En cada paso:
   - Se resaltan en naranja los **estados activos**: uno en un AFD y el conjunto de estados posibles en
     un AFN o AFN-λ, ya con la cerradura λ aplicada.
   - Se resaltan las **transiciones usadas** en ese paso. En un AFN-λ también se marcan las λ que
     intervienen en la cerradura.
   - La cadena se muestra con la **parte ya leída en naranja** y el resto en gris.
   - Abajo se indican el número de paso, el símbolo leído, el conjunto activo y la lista de
     transiciones usadas.
4. En el último paso aparece si la cadena **se acepta** (verde) o **se rechaza** (rojo).

Si un AFD cae en el estado trampa, o se lee un símbolo que no está en el alfabeto, el conjunto activo
queda vacío y la cadena se rechaza. Al cambiar de etapa con una simulación en curso, se vuelve a
simular la misma cadena en el nuevo autómata y se mantiene el paso; así se puede comparar el mismo
momento de la lectura en el AFN-λ y en el AFD mínimo.

## 3.3 Pruebas automatizadas

| Archivo | Pruebas | Qué comprueba |
|---|---|---|
| `tests/test_disposicion.py` | 131 | **Posición única** de cada estado y separación mínima de 2 radios + 20 px, en 44 autómatas (etapas de 5 expresiones, los 4 validadores y 20 autómatas aleatorios con y sin λ); que todos caben en el lienzo; que en 39 autómatas de densidad normal ninguna arista atraviesa un estado; que las aristas de ida y vuelta se curvan a lados opuestos; los bucles; y que se respetan las posiciones reubicadas |
| `tests/test_simulacion_grafica.py` | 54 | Que la **secuencia de estados resaltada coincide con el recorrido del simulador**: en un AFD contra `simular_afd` y en un AFN-λ contra `simular_afn`, con 12 cadenas; que las transiciones resaltadas existen en δ; que leído + restante = cadena; y que el **resultado final coincide con el de las prácticas anteriores** en todas las etapas, comparado contra `re.fullmatch` para 4 expresiones y todas las cadenas de *a* y *b* hasta longitud 6 |
| `tests/test_gramaticas.py` | 4 | Las transformaciones del Ejercicio 1 y la FNG del Ejercicio 2 |

Todas las pruebas, incluidas las de prácticas anteriores, aprueban con Python 3.11, 3.12 y 3.13 en la
integración continua (`.github/workflows/pruebas.yml`) y en los contenedores del curso
(`docker compose run --rm py311 pytest -q`, etc.).

## Capturas del software en funcionamiento

**AFN-λ de `(a + b)*abb` construido por Thompson**, dibujado por capas:

![AFN-λ por Thompson](../../evidencias/practica5/sw-01-afn-lambda-thompson.png)

**Simulación de `aabb` en el AFN-λ, paso 2:** conjunto de estados activos y transiciones usadas,
incluidas las λ de la cerradura:

![Simulación en el AFN-λ](../../evidencias/practica5/sw-02-simulacion-afn-lambda-paso2.png)

**Estado reubicado arrastrándolo** (q12); sus aristas lo siguen:

![Estado reubicado](../../evidencias/practica5/sw-03-estado-reubicado.png)

**AFD obtenido por subconjuntos**, con bucles y aristas de ida y vuelta:

![AFD por subconjuntos](../../evidencias/practica5/sw-04-afd-subconjuntos.png)

**AFD mínimo, paso 3 de `aabb`:** estado actual y transición utilizada:

![AFD mínimo, paso 3](../../evidencias/practica5/sw-05-afd-minimo-paso3.png)

**Resultado final:** `aabb` se acepta y `abba` se rechaza:

![Cadena aceptada](../../evidencias/practica5/sw-06-afd-minimo-aceptada.png)
![Cadena rechazada](../../evidencias/practica5/sw-07-afd-minimo-rechazada.png)

**Autómata importado desde un `.jff`** (AFND que acepta las cadenas que terminan en `ab`) y su AFD por
subconjuntos con la simulación de `aab`:

![AFND importado](../../evidencias/practica5/sw-08-archivo-afnd-original.png)
![AFD por subconjuntos del AFND](../../evidencias/practica5/sw-09-archivo-afnd-a-afd.png)
