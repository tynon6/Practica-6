"""Transformaciones de gramaticas del script scripts/gramaticas.py."""
import sys
from itertools import product
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

import gramaticas as G  # noqa: E402

CARPETA = RAIZ / "gramaticas"
LONGITUD = 8


def balanceada(w: str) -> bool:
    nivel = 0
    for c in w:
        nivel += 1 if c == "a" else -1
        if nivel < 0:
            return False
    return nivel == 0


def transformar(nombre: str):
    original = G.Gramatica.leer((CARPETA / f"{nombre}.txt").read_text(encoding="utf-8"))
    sin_lambda, _ = G.eliminar_lambda(original)
    sin_unitarias, _ = G.eliminar_unitarias(sin_lambda)
    limpia, _, _ = G.eliminar_inutiles(sin_unitarias)
    return original, sin_lambda, sin_unitarias, limpia, G.a_fnc(limpia)


def test_cada_etapa_quita_lo_que_debe():
    _, sin_lambda, sin_unitarias, limpia, fnc = transformar("propia")
    assert all(p for ps in sin_lambda.producciones.values() for p in ps)
    assert not any(len(p) == 1 and p.isupper() for ps in sin_unitarias.producciones.values() for p in ps)
    assert set(limpia.producciones) == {"S"}
    for ps in fnc.producciones.values():
        for p in ps:
            assert (len(p) == 1 and not p.isupper()) or (len(p) == 2 and p.isupper())


def test_fnc_y_fng_generan_el_lenguaje_sin_lambda():
    *_, fnc = transformar("propia")
    fng = G.Gramatica.leer((CARPETA / "propia-fng.txt").read_text(encoding="utf-8"))
    for ps in fng.producciones.values():
        for p in ps:
            assert not p[0].isupper() and all(c.isupper() for c in p[1:])
    esperado = {"".join(t) for n in range(1, LONGITUD + 1) for t in product("ab", repeat=n)
                if balanceada("".join(t))}
    assert G.generar(fng, LONGITUD) == esperado == G.generar(fnc, LONGITUD)
    for n in range(1, LONGITUD + 1):
        for t in product("ab", repeat=n):
            w = "".join(t)
            assert G.cyk(fnc, w)[0] == balanceada(w)


def test_cadenas_de_prueba():
    *_, fnc = transformar("propia")
    dentro, fuera = G.leer_cadenas(CARPETA / "cadenas.txt")
    assert len(dentro) >= 5 and len(fuera) >= 5
    assert all(G.cyk(fnc, w)[0] for w in dentro)
    assert not any(G.cyk(fnc, w)[0] for w in fuera)


def test_arbol_cyk():
    *_, fnc = transformar("propia")
    assert G.dibujar_arbol(G.arbol_cyk(fnc, "aabb"))[0] == "S"
