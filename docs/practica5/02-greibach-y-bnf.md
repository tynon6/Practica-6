# Ejercicio 2. Forma Normal de Greibach y Forma de Backus-Naur

## Método para obtener la Forma Normal de Greibach

Una gramática está en **Forma Normal de Greibach (FNG)** si todas sus producciones son de la forma
`A → aα`, donde `a` es un terminal y `α` es una sucesión, posiblemente vacía, de variables.

Se siguió el método de Hopcroft y Ullman (1979, sección 4.6, teorema 4.6), que usa dos resultados
auxiliares:

- **Sustitución** (lema 4.3): si `A → α₁Bα₂` y `B → β₁ | … | βᵣ`, la producción se puede reemplazar por
  `A → α₁β₁α₂ | … | α₁βᵣα₂` sin cambiar el lenguaje.
- **Eliminación de la recursión por la izquierda** (lema 4.4): si las producciones de `A` son
  `A → Aα₁ | … | Aαᵣ | β₁ | … | βₛ`, donde ninguna βᵢ empieza con `A`, se reemplazan por
  `A → βᵢ | βᵢZ` y `Z → αᵢ | αᵢZ`, con una variable nueva `Z`.

Pasos generales:

1. Partir de una gramática sin producciones λ, sin unitarias y sin símbolos inútiles: la gramática
   limpia del Ejercicio 1.
2. Ordenar las variables A₁, A₂, …, Aₙ y, mediante sustitución, lograr que toda producción
   `Aᵢ → Aⱼγ` cumpla j > i. Cuando j = i, eliminar la recursión por la izquierda.
3. La última variable ya empieza con terminal. Sustituir hacia atrás, de Aₙ₋₁ a A₁, y después las
   variables Z nuevas, hasta que todos los lados derechos empiecen con terminal.
4. Reemplazar cada terminal que no esté al inicio por una variable nueva `X → x`.

## FNG de la gramática propia

**Punto de partida.** La gramática limpia del Ejercicio 1, que genera L(G) − {λ}:

```
S → SS | aSb | ab
```

**Paso 1. Orden de las variables.** Solo hay una, A₁ = S. La producción `S → SS` empieza con la misma
variable (j = i): hay recursión inmediata por la izquierda.

**Paso 2. Eliminar la recursión por la izquierda** (lema 4.4), con α₁ = `S`, β₁ = `aSb` y β₂ = `ab`:

```
S → aSb | ab | aSbZ | abZ
Z → S | SZ
```

**Paso 3. Sustituir `S` en las producciones de `Z`** (lema 4.3), porque empiezan con una variable:

- `Z → S` se convierte en `Z → aSb | ab | aSbZ | abZ`.
- `Z → SZ` se convierte en `Z → aSbZ | abZ | aSbZZ | abZZ`.
- Al unirlas se quitan las repetidas (`aSbZ` y `abZ` aparecen en las dos).

```
S → aSb | ab | aSbZ | abZ
Z → aSb | ab | aSbZ | abZ | aSbZZ | abZZ
```

**Paso 4. Terminales que no están al inicio.** La `b` aparece después del primer símbolo; se reemplaza por
`B → b`:

```
S → aSB | aB | aSBZ | aBZ
Z → aSB | aB | aSBZ | aBZ | aSBZZ | aBZZ
B → b
```

Todas las producciones empiezan con un terminal seguido solo de variables: está en FNG. Archivo:
[`gramaticas/propia-fng.jff`](../../gramaticas/propia-fng.jff), generado a partir de
[`gramaticas/propia-fng.txt`](../../gramaticas/propia-fng.txt).

![Test for Grammar Type reconoce la FNG](../../evidencias/practica5/jflap/propia-09-tipo-fng.png)

### Comprobación de la equivalencia

Con el mismo conjunto de cadenas del Ejercicio 1, en *Multiple Brute Force Parse*:

| Cadena | ¿Pertenece? | Original | FNG |
|---|---|---|---|
| ab, aabb, abab, aababb, abaabb, ababab | sí | acepta | acepta |
| a, b, ba, aab, abb, abba, bbaa | no | rechaza | rechaza |
| λ | sí | acepta | **rechaza** |

Igual que en la FNC, λ no puede generarse en FNG, porque cada paso agrega un terminal. El script
`scripts/gramaticas.py` comprueba además que la FNG y la FNC generan **exactamente las mismas cadenas**
de longitud 1 a 10, y `tests/test_gramaticas.py` lo repite en cada ejecución de las pruebas.

![Multiple Brute Force Parse, gramática en FNG](../../evidencias/practica5/jflap/propia-10-brute-fng.png)

## FNG de la gramática del ejercicio 344 de la Lista 5

Pendiente de capturar. Pasos:

1. Escribir la gramática en `gramaticas/lista5-344.txt` y ejecutar
   `python scripts/gramaticas.py lista5-344`. El script entrega la gramática limpia, punto de partida del
   método.
2. Aplicar a mano los pasos 1 a 4 de arriba, documentando el orden elegido para las variables y cada
   sustitución y eliminación de recursión.
3. Escribir el resultado en `gramaticas/lista5-344-fng.txt` y volver a ejecutar el script: genera
   `lista5-344-fng.jff` e indica si la FNG genera las mismas cadenas que la FNC.
4. En JFLAP: abrir el `.jff`, comprobar con *Test for Grammar Type* que se reconoce como FNG y probar
   el mismo conjunto de cadenas.

## Forma de Backus-Naur de la gramática propia original

```
<S> ::= <S> <S> | "a" <S> "b" | <T> | ""
<T> ::= <S> | <U>
<U> ::= "a" <U>
<V> ::= "a" "b"
```

- `::=` se lee «se define como» y equivale a `→`.
- `|` separa alternativas.
- Los nombres entre `< >` son no terminales; los terminales van entre comillas.
- `""` es la alternativa vacía, que corresponde a λ.

## Comparación de las tres formas

| | Forma Normal de Chomsky | Forma Normal de Greibach | Forma de Backus-Naur |
|---|---|---|---|
| Qué restringe | Cada producción es `A → BC` o `A → a` | Cada producción es `A → aα`, con α solo de variables | Nada: es una notación, no una forma normal |
| Derivación de una cadena de longitud n ≥ 1 | Exactamente **2n − 1** pasos: n − 1 con `A → BC` y n con `A → a` | Exactamente **n** pasos: cada paso agrega un terminal | No está determinada; depende de la gramática |
| λ | No se genera (salvo con la excepción `S₀ → λ`) | No se genera | Se escribe como alternativa vacía |
| Para qué sirve | Algoritmo CYK en O(n³); árboles binarios para demostraciones (lema de bombeo) | Construir un autómata de pila que lee un símbolo en cada movimiento; análisis descendente sin recursión por la izquierda | Especificar lenguajes de programación (ALGOL 60) y servir de entrada a generadores de analizadores |

**Ejemplo con `aabb` (n = 4).**

FNC, 2·4 − 1 = 7 pasos:

```
S ⇒ AC ⇒ aC ⇒ aSB ⇒ aABB ⇒ aaBB ⇒ aabB ⇒ aabb
```

FNG, 4 pasos:

```
S ⇒ aSB ⇒ aaBB ⇒ aabB ⇒ aabb
```

En la FNC, la derivación produce un árbol binario con n hojas, que tiene n − 1 nodos internos binarios
más n nodos que producen un terminal. En la FNG, cada producción aplicada agrega exactamente un
terminal al prefijo ya generado, por eso el número de pasos es igual a la longitud de la cadena.

## Capturas que deben agregarse

En `evidencias/practica5/jflap/`:

| Archivo | Contenido |
|---|---|
| `propia-09-tipo-fng.png` | Test for Grammar Type sobre `propia-fng.jff`, reconocida como FNG |
| `propia-10-brute-fng.png` | Multiple Brute Force Parse de `propia-fng.jff` con las cadenas de prueba |
| `lista5-344-*.png` | Las mismas capturas para la gramática 344 |

## Referencias

Greibach, S. A. (1965). A new normal-form theorem for context-free phrase structure grammars. *Journal of
the ACM, 12*(1), 42-52. https://doi.org/10.1145/321250.321254

Hopcroft, J. E., y Ullman, J. D. (1979). *Introduction to automata theory, languages, and computation*.
Addison-Wesley. Sección 4.6, Greibach normal form.

Hopcroft, J. E., Motwani, R., y Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson/Addison-Wesley. Sección 7.1.

Naur, P. (Ed.). (1960). Report on the algorithmic language ALGOL 60. *Communications of the ACM, 3*(5),
299-314. https://doi.org/10.1145/367236.367262

> Los números de sección, teorema y lema cambian entre ediciones. Antes de entregar, confirmen la
> referencia exacta con la edición de la bibliografía oficial del curso.
