"""Reporte en Markdown de un automata de pila: definicion, pruebas y recorridos.

Uso, desde la raiz del repositorio:
    python scripts/pila.py [nombre] [cadena ...]

Lee automatas/practica6/<nombre>.jff (o .json) y casos/practica6/<nombre>.txt.
Sin cadenas, muestra el recorrido de la primera aceptada y la primera
rechazada de la lista con al menos tres simbolos.
"""

from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

import automata_pila as ap_  # noqa: E402
import simulacion_pila as sp  # noqa: E402
from automata_pila import CRITERIOS, ver  # noqa: E402

AUTOMATAS = RAIZ / "automatas" / "practica6"
CASOS = RAIZ / "casos" / "practica6"


def tabla_md(encabezados: list[str], filas: list[list[str]], codigo: int) -> str:
    """Las primeras `codigo` columnas van en formato de codigo."""
    lineas = ["| " + " | ".join(encabezados) + " |", "|" + "---|" * len(encabezados)]
    lineas += ["| " + " | ".join(f"`{c}`" if i < codigo else c for i, c in enumerate(f)) + " |" for f in filas]
    return "\n".join(lineas)


def cargar(nombre: str):
    casos_txt = CASOS / f"{nombre}.txt"
    criterio, casos = ap_.leer_casos(casos_txt.read_text(encoding="utf-8")) if casos_txt.exists() else (None, [])
    for ext in (".jff", ".json"):
        if (AUTOMATAS / f"{nombre}{ext}").exists():
            return ap_.leer_archivo(AUTOMATAS / f"{nombre}{ext}", criterio), casos
    raise SystemExit(f"No existe automatas/practica6/{nombre}.jff ni .json")


def recorrido_md(ap, cadena: str) -> str:
    r = sp.simular(ap, cadena)
    return (f"Cadena `{ver(cadena)}`: **{sp.veredicto(r)}** "
            f"({r.explorados} configuraciones exploradas)\n\n"
            + tabla_md(["Estado", "Entrada pendiente", "Pila (tope a la derecha)", "Transicion · operacion"],
                       sp.tabla(r), 3))


def informe(nombre: str, cadenas: list[str]) -> str:
    ap, casos = cargar(nombre)
    salida = [f"## {nombre}", "", ap.tupla(), "",
              f"Determinista: {'si' if ap.es_determinista() else 'no'} · "
              f"criterio: {CRITERIOS[ap.criterio].lower()}", "",
              tabla_md(["Origen", "Lee", "Saca", "Mete", "Destino"],
                       [[t.origen, ver(t.lee), ver(t.saca), ver(t.mete), t.destino] for t in ap.transiciones], 5), ""]
    if casos:
        filas, fallas = [], 0
        for w, esperado in casos:
            obtenido = sp.simular(ap, w).aceptada
            fallas += obtenido != esperado
            filas.append([ver(w), "acepta" if esperado else "rechaza", "acepta" if obtenido else "rechaza",
                          "si" if obtenido == esperado else "**NO**"])
        salida += [tabla_md(["Cadena", "Esperado (JFLAP)", "Software", "Coincide"], filas, 1), "",
                   f"Coincidencias: {len(casos) - fallas} de {len(casos)}", ""]
    if not cadenas:
        aceptadas = [w for w, e in casos if e and len(w) >= 3]
        rechazadas = [w for w, e in casos if not e and len(w) >= 3]
        cadenas = aceptadas[:1] + rechazadas[:1]
    for w in cadenas:
        salida += [recorrido_md(ap, w), ""]
    return "\n".join(salida)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(informe(sys.argv[1], sys.argv[2:]))
    else:
        for ruta in sorted(CASOS.glob("*.txt")):
            print(informe(ruta.stem, []))
