"""Para cada .jff de automatas/practica3/casos-de-prueba/, el automata
original, el AFN sin lambda, el AFD y el AFD minimo deben aceptar las
mismas cadenas hasta longitud 8 (6 si el alfabeto tiene mas de 3
simbolos), y el minimo no debe tener mas estados que el AFD.
"""
from pathlib import Path

import pytest

import conversiones as cv
import formatos as fm

CARPETA = Path(__file__).resolve().parent.parent / "automatas" / "practica3" / "casos-de-prueba"
ARCHIVOS = sorted(CARPETA.glob("*.jff")) if CARPETA.exists() else []


def longitud_para(alfabeto) -> int:
    return 8 if len(alfabeto) <= 3 else 6


@pytest.mark.skipif(not ARCHIVOS, reason="aun no hay .jff en automatas/practica3/casos-de-prueba/")
@pytest.mark.parametrize("ruta", ARCHIVOS, ids=[p.stem for p in ARCHIVOS])
def test_cadena_de_conversiones(ruta):
    original = fm.leer_archivo(ruta)
    afn, _ = cv.eliminar_lambda(original)
    afd, _ = cv.subconjuntos(afn)
    minimo, _ = cv.minimizar(afd)

    assert not afn.tiene_lambda()
    assert afd.es_determinista()
    assert len(minimo.estados) <= len(cv.completar(afd).estados)

    for w in cv.todas_las_cadenas(original.alfabeto, longitud_para(original.alfabeto)):
        esperado = original.acepta(w)
        assert afn.acepta(w) == esperado, f"AFN sin λ difiere en {w!r}"
        assert afd.acepta(w) == esperado, f"AFD difiere en {w!r}"
        assert minimo.acepta(w) == esperado, f"AFD minimo difiere en {w!r}"
