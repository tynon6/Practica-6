# Ejercicio 1. Autómatas de pila en JFLAP

## Autómatas trabajados

| Autómata | Lenguaje | Criterio | Archivo | Lista de cadenas | Estado |
|---|---|---|---|---|---|
| Lista 5, autómatas de pila asignados | Según el enunciado de cada ejercicio | Según el ejercicio | `automatas/practica6/lista5-<número>.jff` | `casos/practica6/lista5-<número>.txt` | Pendiente de capturar |
| `anbn` | L = {aⁿbⁿ \| n ≥ 1} (el del Anexo 1) | Estado final | [`anbn.jff`](../../automatas/practica6/anbn.jff) | [`anbn.txt`](../../casos/practica6/anbn.txt) | Completo |
| `palindromos-par` | L = {wwᴿ \| w ∈ {a, b}\*} | Estado final | [`palindromos-par.jff`](../../automatas/practica6/palindromos-par.jff) | [`palindromos-par.txt`](../../casos/practica6/palindromos-par.txt) | Completo |
| `balanceadas` | Cadenas balanceadas de *a* y *b* (*a* abre, *b* cierra) | Pila vacía | [`balanceadas.jff`](../../automatas/practica6/balanceadas.jff) | [`balanceadas.txt`](../../casos/practica6/balanceadas.txt) | Completo |

Los tres autómatas propios cubren los casos que pide la práctica: uno determinista, uno no determinista
que depende de una transición λ para "adivinar" la mitad de la cadena, y uno que acepta por pila vacía.
`balanceadas` reconoce el mismo lenguaje que la gramática propia de la Práctica 5.

Además, [`anexo.json`](../../automatas/practica6/anexo.json) reproduce el autómata del Anexo 2 tal como
viene en el enunciado: con `X` como fondo de la pila y la transición de regreso 2 → 0. Como JFLAP
siempre usa `Z` como símbolo inicial, este autómata solo se guarda en `.json` (ver la sección
[Diferencias con el Anexo](#diferencias-con-el-anexo)).

## Notación

Un autómata de pila es una 7-tupla M = (Q, Σ, Γ, δ, q₀, Z, F):

| Símbolo | Significado |
|---|---|
| Q | Conjunto de estados |
| Σ | Alfabeto de entrada |
| Γ | Alfabeto de la pila |
| δ | Función de transición: δ(q, a, X) da pares (p, γ) |
| q₀ | Estado inicial |
| Z | Símbolo inicial de la pila (en JFLAP siempre es `Z`) |
| F | Estados finales |

Una transición se escribe como en JFLAP: **`lee, saca ; mete`**.

- **lee**: símbolo de entrada que se consume, o `λ` si no consume nada.
- **saca**: lo que debe estar en el tope y se retira, o `λ` si no se revisa la pila.
- **mete**: lo que se coloca en su lugar; **el primer símbolo queda en el tope**. `λ` significa que no
  se coloca nada.

Por ejemplo, `a, Z ; YZ` lee una *a*, retira la `Z` y coloca `YZ`, así que `Y` queda en el tope y `Z`
debajo; el efecto neto es **apilar Y**. `b, Y ; λ` lee una *b* y **desapila Y**. `λ, Z ; Z` cambia de
estado sin leer ni modificar la pila.

En las tablas de recorrido de este documento la pila se escribe como en el Anexo 1: **el fondo a la
izquierda y el tope a la derecha**.

**Criterios de aceptación.** En ambos casos la cadena debe consumirse completa:

- **Por estado final**: al terminar, al menos un recorrido está en un estado de F, con cualquier
  contenido en la pila.
- **Por pila vacía**: al terminar, al menos un recorrido dejó la pila sin símbolos, incluido `Z`. F no
  se usa.

## Procedimiento en JFLAP 7.1

1. **Pushdown Automaton** en el menú principal. Si JFLAP pregunta el tipo de entrada, elegir
   *Single Character Input*.
2. Crear los estados con la herramienta de estados, marcar el inicial y los finales con clic derecho
   (*Initial*, *Final*).
3. Con la herramienta de transiciones, arrastrar de un estado a otro y llenar los tres campos:
   entrada, lo que se saca y lo que se mete. **Un campo vacío es λ.**
4. *File → Save* como `.jff` en `automatas/practica6/`.
5. **Input → Multiple Run**: capturar la lista de cadenas de `casos/practica6/<nombre>.txt` (una celda
   vacía es λ) y pulsar *Run Inputs*. Al ejecutar, JFLAP pregunta el criterio de aceptación: elegir
   *final state* o *empty stack* según la tabla de arriba.
6. **Input → Step by State** con una cadena aceptada y una rechazada: avanzar con *Step* y capturar las
   configuraciones (estado, entrada restante y pila). En la vista de JFLAP el tope de la pila se
   muestra a la izquierda.

Como comprobación adicional, el script [`scripts/pila.py`](../../scripts/pila.py) carga el `.jff`,
prueba la lista de cadenas con el simulador del software y genera las tablas de recorrido de este
documento:

```bash
python scripts/pila.py anbn
python scripts/pila.py palindromos-par aabbaa abab   # recorridos de cadenas elegidas
```

---

## 1. `anbn`: L = {aⁿbⁿ | n ≥ 1}

### Diseño

M = ({q0, q1, q2}, {a, b}, {Y, Z}, δ, q0, Z, {q2}), con aceptación **por estado final**.

Es el autómata del Anexo, con `Z` como fondo en lugar de `X`:

- En **q0** se apila una `Y` por cada *a*. La primera *a* encuentra `Z` en el tope y la segunda en
  adelante encuentran `Y`, por eso hay dos transiciones.
- La primera *b* pasa a **q1** y desapila una `Y`. En q1 cada *b* desapila otra `Y`. Ya no se puede
  regresar a leer *a*, así que una *a* después de una *b* deja al autómata sin movimiento.
- Si en q1 vuelve a aparecer `Z`, se desapilaron tantas `Y` como se apilaron. La transición λ pasa a
  **q2**, que es final.

| Origen | Lee | Saca | Mete | Destino | Efecto |
|---|---|---|---|---|---|
| `q0` | `a` | `Z` | `YZ` | `q0` | apila Y |
| `q0` | `a` | `Y` | `YY` | `q0` | apila Y |
| `q0` | `b` | `Y` | `λ` | `q1` | desapila Y |
| `q1` | `b` | `Y` | `λ` | `q1` | desapila Y |
| `q1` | `λ` | `Z` | `Z` | `q2` | sin cambio en la pila |

Es **determinista**: en ninguna configuración hay dos transiciones aplicables.

![Autómata anbn en JFLAP](../../evidencias/practica6/jflap/anbn-01-diseno.png)

### Pruebas

| Cadena | Esperado | Software | Coincide |
|---|---|---|---|
| `ab` | acepta | acepta | sí |
| `aabb` | acepta | acepta | sí |
| `aaabbb` | acepta | acepta | sí |
| `aaaabbbb` | acepta | acepta | sí |
| `aaaaabbbbb` | acepta | acepta | sí |
| `λ` | rechaza | rechaza | sí |
| `a` | rechaza | rechaza | sí |
| `b` | rechaza | rechaza | sí |
| `ba` | rechaza | rechaza | sí |
| `aab` | rechaza | rechaza | sí |
| `abb` | rechaza | rechaza | sí |
| `abab` | rechaza | rechaza | sí |
| `aabbb` | rechaza | rechaza | sí |
| `aaabb` | rechaza | rechaza | sí |
| `bbaa` | rechaza | rechaza | sí |

![Multiple Run de anbn en JFLAP](../../evidencias/practica6/jflap/anbn-02-multiple-run.png)

### Recorrido de una cadena aceptada: `aabb`

| Estado | Entrada pendiente | Pila (tope a la derecha) | Transición · operación |
|---|---|---|---|
| `q0` | `aabb` | `Z` | configuración inicial |
| `q0` | `abb` | `ZY` | `a, Z ; YZ` · se apila Y al leer a |
| `q0` | `bb` | `ZYY` | `a, Y ; YY` · se apila Y al leer a |
| `q1` | `b` | `ZY` | `b, Y ; λ` · se desapila Y al leer b |
| `q1` | `λ` | `Z` | `b, Y ; λ` · se desapila Y al leer b |
| `q2` | `λ` | `Z` | `λ, Z ; Z` · transición λ, sin modificar la pila |

Se consumió toda la cadena y q2 es final: **se acepta**. Es la misma tabla del Anexo 1, con `Z` en
lugar de `X`.

![Paso a paso de aabb en JFLAP](../../evidencias/practica6/jflap/anbn-03-paso-aceptada.png)

### Recorrido de una cadena rechazada: `aab`

| Estado | Entrada pendiente | Pila (tope a la derecha) | Transición · operación |
|---|---|---|---|
| `q0` | `aab` | `Z` | configuración inicial |
| `q0` | `ab` | `ZY` | `a, Z ; YZ` · se apila Y al leer a |
| `q0` | `b` | `ZYY` | `a, Y ; YY` · se apila Y al leer a |
| `q1` | `λ` | `ZY` | `b, Y ; λ` · se desapila Y al leer b |

La entrada se terminó con una `Y` en el tope. La transición a q2 necesita `Z` en el tope, así que el
autómata se queda en q1, que no es final: **se rechaza**. Sobró una *a* sin emparejar.

![Paso a paso de aab en JFLAP](../../evidencias/practica6/jflap/anbn-04-paso-rechazada.png)

---

## 2. `palindromos-par`: L = {wwᴿ | w ∈ {a, b}\*}

### Diseño

M = ({q0, q1, q2}, {a, b}, {Z, a, b}, δ, q0, Z, {q2}), con aceptación **por estado final**.

- En **q0** se apila cada símbolo leído, sin revisar el tope (`saca = λ`).
- En cualquier momento, la transición `λ, λ ; λ` pasa a **q1** sin leer ni tocar la pila. Es la
  "adivinanza" de que se llegó a la mitad de la cadena.
- En **q1** cada símbolo leído debe coincidir con el tope, que se desapila. Así se compara la segunda
  mitad con la primera al revés.
- Cuando reaparece `Z`, las dos mitades coincidieron y `λ, Z ; Z` pasa a **q2**, que es final.

| Origen | Lee | Saca | Mete | Destino | Efecto |
|---|---|---|---|---|---|
| `q0` | `a` | `λ` | `a` | `q0` | apila a |
| `q0` | `b` | `λ` | `b` | `q0` | apila b |
| `q0` | `λ` | `λ` | `λ` | `q1` | cambio de fase |
| `q1` | `a` | `a` | `λ` | `q1` | desapila a |
| `q1` | `b` | `b` | `λ` | `q1` | desapila b |
| `q1` | `λ` | `Z` | `Z` | `q2` | sin cambio en la pila |

Es **no determinista**: en q0 siempre se puede leer el siguiente símbolo o tomar la transición λ. No
existe un autómata de pila determinista para este lenguaje, porque al leer no hay forma de saber dónde
está la mitad. El autómata acepta si **algún** recorrido acierta la mitad.

![Autómata palindromos-par en JFLAP](../../evidencias/practica6/jflap/palindromos-01-diseno.png)

### Pruebas

| Cadena | Esperado | Software | Coincide |
|---|---|---|---|
| `λ` | acepta | acepta | sí |
| `aa` | acepta | acepta | sí |
| `bb` | acepta | acepta | sí |
| `abba` | acepta | acepta | sí |
| `baab` | acepta | acepta | sí |
| `aabbaa` | acepta | acepta | sí |
| `abaaba` | acepta | acepta | sí |
| `bbaabb` | acepta | acepta | sí |
| `a` | rechaza | rechaza | sí |
| `ab` | rechaza | rechaza | sí |
| `ba` | rechaza | rechaza | sí |
| `aba` | rechaza | rechaza | sí |
| `abab` | rechaza | rechaza | sí |
| `aabb` | rechaza | rechaza | sí |
| `abbb` | rechaza | rechaza | sí |
| `baaa` | rechaza | rechaza | sí |
| `abbaa` | rechaza | rechaza | sí |

`aba` es palíndromo, pero de longitud impar, así que no tiene la forma wwᴿ.

![Multiple Run de palindromos-par en JFLAP](../../evidencias/practica6/jflap/palindromos-02-multiple-run.png)

### Recorrido de una cadena aceptada: `abba`

Este es el recorrido que acierta la mitad (después de `ab`):

| Estado | Entrada pendiente | Pila (tope a la derecha) | Transición · operación |
|---|---|---|---|
| `q0` | `abba` | `Z` | configuración inicial |
| `q0` | `bba` | `Za` | `a, λ ; a` · se apila a al leer a |
| `q0` | `ba` | `Zab` | `b, λ ; b` · se apila b al leer b |
| `q1` | `ba` | `Zab` | `λ, λ ; λ` · transición λ, sin modificar la pila |
| `q1` | `a` | `Za` | `b, b ; λ` · se desapila b al leer b |
| `q1` | `λ` | `Z` | `a, a ; λ` · se desapila a al leer a |
| `q2` | `λ` | `Z` | `λ, Z ; Z` · transición λ, sin modificar la pila |

Los demás recorridos (pasar a q1 antes o después) se atoran porque el símbolo leído no coincide con el
tope. Basta con este recorrido para que **se acepte**. En total se exploraron 14 configuraciones
distintas.

![Paso a paso de abba en JFLAP](../../evidencias/practica6/jflap/palindromos-03-paso-aceptada.png)

### Recorrido de una cadena rechazada: `aba`

Ningún recorrido acepta. Este es el que llegó más lejos: leyó toda la cadena apilándola.

| Estado | Entrada pendiente | Pila (tope a la derecha) | Transición · operación |
|---|---|---|---|
| `q0` | `aba` | `Z` | configuración inicial |
| `q0` | `ba` | `Za` | `a, λ ; a` · se apila a al leer a |
| `q0` | `a` | `Zab` | `b, λ ; b` · se apila b al leer b |
| `q0` | `λ` | `Zaba` | `a, λ ; a` · se apila a al leer a |
| `q1` | `λ` | `Zaba` | `λ, λ ; λ` · transición λ, sin modificar la pila |

En q1 el tope es `a` y ya no hay entrada, así que no se llega a q2. Los recorridos que pasan a q1
después de `a` o de `ab` fallan al comparar, y los que pasan antes se quedan con símbolos de sobra:
**se rechaza** (9 configuraciones exploradas).

![Paso a paso de aba en JFLAP](../../evidencias/practica6/jflap/palindromos-04-paso-rechazada.png)

---

## 3. `balanceadas`: cadenas balanceadas, por pila vacía

### Diseño

M = ({q0}, {a, b}, {A, Z}, δ, q0, Z, ∅), con aceptación **por pila vacía**.

Si *a* es un paréntesis que abre y *b* uno que cierra, el autómata acepta exactamente las cadenas bien
anidadas, incluida λ. Es el lenguaje de la gramática propia de la Práctica 5:
S → SS | aSb | λ.

- Cada *a* apila una `A`.
- Cada *b* desapila una `A`. Si no hay `A` en el tope, no hay transición y la cadena se rechaza.
- Cuando el tope es `Z`, `λ, Z ; λ` vacía la pila.

| Origen | Lee | Saca | Mete | Destino | Efecto |
|---|---|---|---|---|---|
| `q0` | `a` | `Z` | `AZ` | `q0` | apila A |
| `q0` | `a` | `A` | `AA` | `q0` | apila A |
| `q0` | `b` | `A` | `λ` | `q0` | desapila A |
| `q0` | `λ` | `Z` | `λ` | `q0` | vacía la pila |

Formalmente es **no determinista**: con `Z` en el tope se puede leer una *a* o vaciar la pila. Vaciar
la pila antes de tiempo deja al autómata sin movimientos, así que solo sirve al final de la cadena.

En JFLAP este autómata se ejecuta eligiendo *empty stack* como criterio. Con *final state* rechaza todo,
porque no tiene estados finales. El software reproduce las dos situaciones con el selector de criterio.

![Autómata balanceadas en JFLAP](../../evidencias/practica6/jflap/balanceadas-01-diseno.png)

### Pruebas

| Cadena | Esperado | Software | Coincide |
|---|---|---|---|
| `λ` | acepta | acepta | sí |
| `ab` | acepta | acepta | sí |
| `aabb` | acepta | acepta | sí |
| `abab` | acepta | acepta | sí |
| `aababb` | acepta | acepta | sí |
| `abaabb` | acepta | acepta | sí |
| `ababab` | acepta | acepta | sí |
| `a` | rechaza | rechaza | sí |
| `b` | rechaza | rechaza | sí |
| `ba` | rechaza | rechaza | sí |
| `aab` | rechaza | rechaza | sí |
| `abb` | rechaza | rechaza | sí |
| `abba` | rechaza | rechaza | sí |
| `bbaa` | rechaza | rechaza | sí |
| `aabbb` | rechaza | rechaza | sí |

![Multiple Run de balanceadas en JFLAP](../../evidencias/practica6/jflap/balanceadas-02-multiple-run.png)

### Recorrido de una cadena aceptada: `aabb`

| Estado | Entrada pendiente | Pila (tope a la derecha) | Transición · operación |
|---|---|---|---|
| `q0` | `aabb` | `Z` | configuración inicial |
| `q0` | `abb` | `ZA` | `a, Z ; AZ` · se apila A al leer a |
| `q0` | `bb` | `ZAA` | `a, A ; AA` · se apila A al leer a |
| `q0` | `b` | `ZA` | `b, A ; λ` · se desapila A al leer b |
| `q0` | `λ` | `Z` | `b, A ; λ` · se desapila A al leer b |
| `q0` | `λ` | `λ` | `λ, Z ; λ` · transición λ, se desapila Z |

Se consumió la cadena y la pila quedó vacía: **se acepta**.

![Paso a paso de aabb en JFLAP](../../evidencias/practica6/jflap/balanceadas-03-paso-aceptada.png)

### Recorrido de una cadena rechazada: `aab`

| Estado | Entrada pendiente | Pila (tope a la derecha) | Transición · operación |
|---|---|---|---|
| `q0` | `aab` | `Z` | configuración inicial |
| `q0` | `ab` | `ZA` | `a, Z ; AZ` · se apila A al leer a |
| `q0` | `b` | `ZAA` | `a, A ; AA` · se apila A al leer a |
| `q0` | `λ` | `ZA` | `b, A ; λ` · se desapila A al leer b |

Queda una `A` en la pila. La única transición λ necesita `Z` en el tope, así que la pila no se puede
vaciar: **se rechaza**. Hay un paréntesis que abre sin cerrar.

![Paso a paso de aab en JFLAP](../../evidencias/practica6/jflap/balanceadas-04-paso-rechazada.png)

---

## Diferencias con el Anexo

El diagrama del Anexo 2 tiene una transición `λ, X / nop` de **2 a 0** que el código de simulación del
mismo anexo no usa. Con esa transición, después de aceptar aⁿbⁿ el autómata puede regresar a q0 y leer
otro bloque. El lenguaje cambia a (aⁿbⁿ)⁺: por ejemplo, `abaabb` también se acepta.

| Cadena | `anexo.json` (con 2 → 0) | `anbn.jff` (sin 2 → 0) |
|---|---|---|
| `aabb` | acepta | acepta |
| `abaabb` | acepta | rechaza |

Por eso `anbn.jff` omite esa transición. `anexo.json` la conserva para que el software reproduzca el
anexo tal como viene, con `X` como fondo y la notación `push(Y)` / `pop(Y)` / `nop` traducida a la de
JFLAP:

| Anexo | JFLAP y este software |
|---|---|
| `a, X / push(Y)` | `a, X ; YX` |
| `a, Y / push(Y)` | `a, Y ; YY` |
| `b, Y / pop(Y)` | `b, Y ; λ` |
| `λ, X / nop` | `λ, X ; X` |

El recorrido de `aabb` en `anexo.json` coincide renglón por renglón con la tabla del Anexo 1. Hay una
prueba automatizada que lo verifica: `test_anexo_reproduce_la_tabla_del_enunciado`.

---

## Ejercicios de la Lista 5

Para cada autómata de pila asignado de la Lista 5:

1. Construirlo en JFLAP y guardarlo como `automatas/practica6/lista5-<número>.jff`.
2. Crear `casos/practica6/lista5-<número>.txt` con el mismo formato que los demás:

   ```
   # lista5-<número>.jff · criterio: estado final
   # cadena (λ = vacia) y resultado esperado en JFLAP
   ab          acepta
   ba          rechaza
   ```

   En la primera línea se escribe `criterio: estado final` o `criterio: pila vacia`. Los resultados son
   los que da **Multiple Run** de JFLAP.
3. Ejecutar `python scripts/pila.py lista5-<número>` y copiar a esta sección la definición, la tabla de
   transiciones, las pruebas y los dos recorridos que genera.
4. Ejecutar `pytest -q`. La prueba `test_coincide_con_los_casos_de_jflap` toma automáticamente los
   archivos nuevos y verifica que el software dé los mismos resultados que JFLAP.

## Capturas de JFLAP

Van en `evidencias/practica6/jflap/`, con los nombres que ya usan los enlaces de este documento:

| Archivo | Contenido |
|---|---|
| `<autómata>-01-diseno.png` | Diagrama con estados, transiciones, inicial y finales |
| `<autómata>-02-multiple-run.png` | Multiple Run con la lista de cadenas y sus resultados |
| `<autómata>-03-paso-aceptada.png` | Step by State de la cadena aceptada del recorrido |
| `<autómata>-04-paso-rechazada.png` | Step by State de la cadena rechazada del recorrido |

Donde `<autómata>` es `anbn`, `palindromos`, `balanceadas` o `lista5-<número>`.
