# Resumen: de expresion regular a automata

Generado por `scripts/generar_evidencias.py`. Los estados del AFD minimo incluyen el estado trampa cuando el AFD necesita completarse.

| Caso | Expresion | AFN-λ | AFN | AFD | AFD minimo |
|---|---|---|---|---|---|
| L0-ejemplo-1 | `(a + b)*abb` | 14 | 14 | 5 | 4 |
| L0-ejemplo-2 | `a*b* + (ab)*` | 16 | 14 | 8 | 8 |
| L0-ejemplo-3 | `(0 + 1(01*0)*1)*` | 20 | 20 | 7 | 3 |
| L0-ejemplo-4 | `(a + λ)(b + ∅)*` | 14 | 10 | 4 | 3 |
| L0-ejemplo-5 | `(aa + bb + (ab + ba)(aa + bb)*(ab + ba))*` | 46 | 46 | 13 | 4 |

Pendientes de capturar en `casos/practica4/ejercicios_er.json`: L3-241, L3-242, L3-243, L3-244, L3-245, L3-246, L3-247, L3-248, L3-249, L3-250, L3-251, L3-252, L3-253, L4-272, L4-273, L4-278.
