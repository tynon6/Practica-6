# Ejercicio 3. De autómata a expresión regular

**Responsable:** _[integrante del equipo]_ · **Código:** `src/eliminacion_estados.py` ·
**Pruebas:** `tests/test_eliminacion.py` · **Interfaz:** sección *Autómata a ER*

> La redacción completa de este ejercicio (comparación con JFLAP y casos de las listas) corresponde a
> otro integrante. Aquí se deja la descripción técnica de lo que ya hace el software.

## Lo que hace el software
1. Importa un AFD desde `.jff`, `.json` o `.xml` y verifica que sea determinista. Si no lo es, informa
   el estado y el símbolo que lo impiden (por ejemplo: *desde el estado q0 con el símbolo 'a' hay varios
   destinos (q0, q1)*, o *el estado 0 tiene una transición λ*).
2. Construye el autómata generalizado: nuevo inicial `I` con λ hacia el inicial, y nuevo final `F` al
   que llegan con λ todos los estados de aceptación.
3. Elimina un estado *k* a la vez con `R(i,j) := R(i,j) + R(i,k) R(k,k)* R(k,j)`, mostrando el
   autómata generalizado tras cada eliminación (deslizador). El orden de eliminación se puede fijar.
4. Las etiquetas se simplifican con las leyes `r + ∅ = r`, `rλ = r`, `r∅ = ∅`, `∅* = λ* = λ`,
   `(r*)* = r*` y `r + r = r`.
5. La expresión obtenida con JFLAP se puede pegar (con `!` o `λ` para la palabra vacía) y el programa
   comprueba que es equivalente convirtiendo ambas en AFD mínimos con el Ejercicio 2 y comparándolos
   con la prueba de equivalencia de la Práctica 3.

## Pendiente para el responsable
- Casos de prueba: Lista 3 (254–258), Lista 4 (276 y 277) y los cinco autómatas del Ejercicio 1 de la
  Práctica 3. Coloque sus `.jff` en `automatas/practica4/automata-a-er/` para que aparezcan en la lista.
- Tabla de comparación entre la expresión del programa y la de JFLAP, con capturas.
- Referencia: Hopcroft, Motwani y Ullman (2007), sección 3.2.2 (*Converting DFA's to Regular
  Expressions by Eliminating States*).
