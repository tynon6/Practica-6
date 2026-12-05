# Ejercicio 1. Forma Normal de Chomsky con JFLAP

## Gramáticas trabajadas

| Gramática | Archivo original | Archivo transformado | Estado |
|---|---|---|---|
| Lista 5, ejercicio 341 | `gramaticas/lista5-341-original.jff` | `gramaticas/lista5-341-fnc.jff` | Pendiente de capturar |
| Lista 5, ejercicio 343 | `gramaticas/lista5-343-original.jff` | `gramaticas/lista5-343-fnc.jff` | Pendiente de capturar |
| Propia (con producciones λ, unitarias y símbolos inútiles) | [`gramaticas/propia-original.jff`](../../gramaticas/propia-original.jff) | [`gramaticas/propia-fnc.jff`](../../gramaticas/propia-fnc.jff) | Completa |

En JFLAP las variables son letras mayúsculas y los terminales, letras minúsculas. Una producción λ
se captura dejando vacío el lado derecho.

## Procedimiento en JFLAP 7.1

1. **Grammar** → capturar las producciones → *File → Save* como `.jff`.
2. **Test → Test for Grammar Type**: confirma que la gramática es independiente del contexto.
3. **Convert → Transform Grammar**: JFLAP aplica las etapas en este orden: eliminación de producciones λ,
   eliminación de producciones unitarias, eliminación de símbolos inútiles y paso a la Forma Normal
   de Chomsky. En cada etapa JFLAP señala las producciones que faltan; se completan una por una o con
   el botón que las agrega todas, y se avanza a la siguiente etapa. Al terminar, se exporta la
   gramática transformada y se guarda como `.jff`.
4. **Input → Multiple Brute Force Parse**, en la gramática original y en la transformada, con las
   cadenas de [`gramaticas/cadenas.txt`](../../gramaticas/cadenas.txt).
5. **Input → CYK Parse** en la gramática transformada, con la cadena `aabb`, y luego *Step* hasta
   completar la tabla y ver el árbol.

Como comprobación adicional, el script [`scripts/gramaticas.py`](../../scripts/gramaticas.py) aplica las
mismas etapas en Python, ejecuta CYK y escribe los `.jff`:

```bash
python scripts/gramaticas.py propia
```

## Gramática propia

### Gramática original

```
S → SS | aSb | T | λ
T → S | U
U → aU
V → ab
```

Genera las cadenas de *a* y *b* **balanceadas**: si *a* es un paréntesis que abre y *b* uno que cierra,
son exactamente las cadenas con paréntesis bien anidados, incluida λ. Por ejemplo, `aabb` y `abab`
pertenecen, y `ba` y `abba` no.

Se diseñó para que tuviera los tres elementos que pide el ejercicio:

| Elemento | Dónde aparece |
|---|---|
| Producción λ | `S → λ` |
| Producciones unitarias | `S → T`, `T → S` (un ciclo) y `T → U` |
| Símbolo no generador | `U`: `U → aU` nunca termina en una cadena de terminales |
| Símbolo inalcanzable | `V`: ninguna producción que parta de `S` lo menciona |

**Tipo de gramática.** Todas las producciones tienen una sola variable a la izquierda, así que es
independiente del contexto (tipo 2). No es regular por `S → SS` y `S → aSb`.

![Test for Grammar Type, gramática original](../../evidencias/practica5/jflap/propia-01-tipo.png)

### Etapa 1. Eliminación de producciones λ

Una variable es **anulable** si deriva λ. Se calcula por punto fijo:

- `S` es anulable por `S → λ`.
- `T` es anulable por `T → S`, porque `S` es anulable.
- `U` y `V` no son anulables: todas sus producciones contienen un terminal.

Anulables = {S, T}. Cada producción se reemplaza por todas sus versiones en las que se omite cualquier
subconjunto de las variables anulables, sin agregar producciones vacías:

- `S → SS` da `SS` y `S`. `S → S` no aporta nada, así que se descarta.
- `S → aSb` da `aSb` y `ab`.
- `S → T` se conserva. Omitir `T` daría `S → λ`, que se elimina.
- `T → S` se conserva. Omitir `S` daría `T → λ`, que se elimina.

```
S → SS | aSb | ab | T
T → S | U
U → aU
V → ab
```

![Eliminación de producciones λ en JFLAP](../../evidencias/practica5/jflap/propia-02-lambda.png)

### Etapa 2. Eliminación de producciones unitarias

Un par (A, B) es **unitario** si A ⇒* B usando solo producciones unitarias. Los pares, sin contar los
triviales (A, A), son: (S, T), (S, U), (T, S) y (T, U). Cada variable A recibe las producciones no
unitarias de todas las B con las que forma par:

- `S` recibe las suyas (`SS`, `aSb`, `ab`) y la de `U` (`aU`). `T` no tiene producciones no unitarias.
- `T` recibe las de `S` y la de `U`.

```
S → SS | aSb | ab | aU
T → SS | aSb | ab | aU
U → aU
V → ab
```

![Eliminación de producciones unitarias en JFLAP](../../evidencias/practica5/jflap/propia-03-unitarias.png)

### Etapa 3. Eliminación de símbolos inútiles

Se hace en dos pasos, y el orden importa:

1. **Generadoras**: `S`, `T` y `V` derivan cadenas de terminales (por `ab`), pero `U` no. Se borra `U` y
   toda producción que la contenga (`S → aU` y `T → aU`).
2. **Alcanzables desde `S`**: solo `S`. Después de la etapa 2, ninguna producción de `S` menciona a `T`;
   `T` era alcanzable en la gramática original, pero **dejó de serlo** al quitar las unitarias. `V`
   nunca fue alcanzable. Se borran `T` y `V`.

```
S → SS | aSb | ab
```

![Eliminación de símbolos inútiles en JFLAP](../../evidencias/practica5/jflap/propia-04-inutiles.png)

### Etapa 4. Forma Normal de Chomsky

En la FNC cada producción es `A → BC` o `A → a`. Se reemplaza cada terminal que aparece junto a otros
símbolos por una variable nueva y se parten los lados derechos de más de dos variables:

- `A → a` y `B → b`.
- `S → aSb` pasa a `S → ASB`, que tiene tres variables, así que se parte: `S → AC` con `C → SB`.
- `S → ab` pasa a `S → AB`.
- `S → SS` ya está en FNC.

```
S → SS | AC | AB
A → a
B → b
C → SB
```

JFLAP puede elegir otros nombres para las variables nuevas; la estructura es la misma.

![Paso a FNC y gramática exportada](../../evidencias/practica5/jflap/propia-05-fnc.png)

### Comprobación de la equivalencia

Las mismas cadenas en la gramática original y en la transformada, con *Multiple Brute Force Parse*.
Los resultados de la tabla se verificaron con `scripts/gramaticas.py`; las capturas de JFLAP deben
coincidir con ellos.

| Cadena | ¿Pertenece? | Original | FNC |
|---|---|---|---|
| ab | sí | acepta | acepta |
| aabb | sí | acepta | acepta |
| abab | sí | acepta | acepta |
| aababb | sí | acepta | acepta |
| abaabb | sí | acepta | acepta |
| ababab | sí | acepta | acepta |
| a | no | rechaza | rechaza |
| b | no | rechaza | rechaza |
| ba | no | rechaza | rechaza |
| aab | no | rechaza | rechaza |
| abb | no | rechaza | rechaza |
| abba | no | rechaza | rechaza |
| bbaa | no | rechaza | rechaza |
| λ | sí | acepta | **rechaza** |

Además, el script compara la FNC contra un verificador de paréntesis independiente en **todas** las
cadenas de *a* y *b* de longitud 1 a 10, sin encontrar diferencias. Lo mismo hace la prueba
automática `tests/test_gramaticas.py`.

![Multiple Brute Force Parse, gramática original](../../evidencias/practica5/jflap/propia-06-brute-original.png)
![Multiple Brute Force Parse, gramática en FNC](../../evidencias/practica5/jflap/propia-07-brute-fnc.png)

### Análisis CYK de `aabb`

La celda de la fila *ℓ* y la columna *i* contiene las variables que generan la subcadena de longitud
*ℓ* que empieza en la posición *i*.

| ℓ \ i | 1 (a) | 2 (a) | 3 (b) | 4 (b) |
|---|---|---|---|---|
| 4 | **{S}** | | | |
| 3 | ∅ | {C} | | |
| 2 | ∅ | {S} | ∅ | |
| 1 | {A} | {A} | {B} | {B} |

Como `S` está en la celda superior, `aabb` pertenece al lenguaje. Árbol de derivación:

```
S
├── A
│   └── a
└── C
    ├── S
    │   ├── A
    │   │   └── a
    │   └── B
    │       └── b
    └── B
        └── b
```

![CYK Parse de aabb en JFLAP](../../evidencias/practica5/jflap/propia-08-cyk.png)

### ¿Qué ocurre con λ?

La gramática original genera λ (`S → λ`), pero en la FNC todas las producciones son `A → BC` o `A → a`:
cada paso de una derivación deja al menos un símbolo, así que **ninguna derivación termina en la cadena
vacía**. Por eso la etapa 1 elimina λ y la gramática transformada genera L(G) − {λ}, como se ve en el
último renglón de la tabla.

Si se quiere conservar λ, se agrega un símbolo inicial nuevo `S₀ → S | λ` que no aparezca en ningún
lado derecho. Algunos autores aceptan esa única excepción dentro de la FNC, pero JFLAP no la agrega:
su transformación siempre produce una gramática para L(G) − {λ}.

## Gramáticas 341 y 343 de la Lista 5

Para cada una:

1. Capturarla en `gramaticas/lista5-341.txt` (y `lista5-343.txt`) con el formato `S -> aSb | λ`.
2. Ejecutar `python scripts/gramaticas.py lista5-341`, que imprime cada etapa, escribe
   `lista5-341-original.jff` y `lista5-341-fnc.jff`, y analiza las cadenas de prueba.
3. Si su lenguaje es distinto del de la gramática propia, crear un archivo de cadenas propio y
   adaptar el paso 4 del procedimiento.
4. Repetir el procedimiento de JFLAP y documentar cada etapa con las mismas secciones que la
   gramática propia: original, etapas 1 a 4, tabla de equivalencia, CYK y comentario sobre λ.

## Capturas que deben agregarse

En `evidencias/practica5/jflap/`, con los nombres que ya usan los enlaces de este documento:

| Archivo | Contenido |
|---|---|
| `propia-01-tipo.png` | Test for Grammar Type de la gramática original |
| `propia-02-lambda.png` | Etapa de eliminación de producciones λ |
| `propia-03-unitarias.png` | Etapa de eliminación de producciones unitarias |
| `propia-04-inutiles.png` | Etapa de eliminación de símbolos inútiles |
| `propia-05-fnc.png` | Paso a FNC y gramática exportada |
| `propia-06-brute-original.png` | Multiple Brute Force Parse, gramática original |
| `propia-07-brute-fnc.png` | Multiple Brute Force Parse, gramática en FNC |
| `propia-08-cyk.png` | CYK Parse de `aabb` con su árbol |

Para las gramáticas 341 y 343, las mismas capturas con el prefijo `lista5-341-` y `lista5-343-`.

## Referencias

Hopcroft, J. E., Motwani, R., y Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson/Addison-Wesley. Sección 7.1, Normal forms for context-free grammars.

Rodger, S. H., y Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*.
Jones and Bartlett.

Sipser, M. (2013). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning. Sección 2.1,
Chomsky normal form.

Younger, D. H. (1967). Recognition and parsing of context-free languages in time n³. *Information and
Control, 10*(2), 189-208. https://doi.org/10.1016/S0019-9958(67)80007-X
