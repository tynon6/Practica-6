"""Transformaciones de gramaticas independientes del contexto y analisis CYK.

Uso, desde la raiz del repositorio:
    python scripts/gramaticas.py

Lee las gramaticas de gramaticas/*.txt, muestra cada etapa de la
transformacion a Forma Normal de Chomsky, compara con la Forma Normal de
Greibach de <nombre>-fng.txt si existe, prueba las cadenas de
gramaticas/cadenas.txt y escribe los .jff para JFLAP.

Formato de los .txt: una produccion por linea, "S -> aSbS | T | λ".
Variables: letras mayusculas. Terminales: cualquier otro caracter.
"""

from __future__ import annotations

import string
import sys
import xml.etree.ElementTree as ET
from itertools import product
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LAMBDA = "λ"
LONGITUD = 10


class Gramatica:
    def __init__(self, producciones: dict[str, list[str]], inicial: str):
        self.inicial = inicial
        self.producciones = {v: list(dict.fromkeys(ps)) for v, ps in producciones.items()}

    @staticmethod
    def leer(texto: str) -> "Gramatica":
        producciones: dict[str, list[str]] = {}
        inicial = None
        for linea in texto.splitlines():
            linea = linea.strip()
            if not linea or linea.startswith("#"):
                continue
            izquierda, derecha = (p.strip() for p in linea.split("->"))
            inicial = inicial or izquierda
            for alternativa in derecha.split("|"):
                alternativa = alternativa.strip().replace(" ", "")
                producciones.setdefault(izquierda, []).append("" if alternativa in (LAMBDA, "") else alternativa)
        return Gramatica(producciones, inicial)

    def variables(self) -> list[str]:
        vistas = list(self.producciones)
        for ps in self.producciones.values():
            for p in ps:
                for c in p:
                    if c.isupper() and c not in vistas:
                        vistas.append(c)
        return vistas

    def texto(self) -> str:
        lineas = []
        for v in self.variables():
            if self.producciones.get(v):
                lineas.append(f"{v} -> " + " | ".join(p or LAMBDA for p in self.producciones[v]))
        return "\n".join(lineas)

    def copia(self) -> "Gramatica":
        return Gramatica({v: list(ps) for v, ps in self.producciones.items()}, self.inicial)


def es_variable(c: str) -> bool:
    return c.isupper()


def anulables(g: Gramatica) -> set[str]:
    resultado: set[str] = set()
    cambio = True
    while cambio:
        cambio = False
        for v, ps in g.producciones.items():
            if v not in resultado and any(all(c in resultado for c in p) for p in ps):
                resultado.add(v)
                cambio = True
    return resultado


def eliminar_lambda(g: Gramatica) -> tuple[Gramatica, set[str]]:
    """Cada produccion se reemplaza por todas sus versiones sin algunos anulables; se quitan las λ."""
    nulos = anulables(g)
    nuevas: dict[str, list[str]] = {}
    for v, ps in g.producciones.items():
        for p in ps:
            posiciones = [i for i, c in enumerate(p) if c in nulos]
            for quitar in product([False, True], repeat=len(posiciones)):
                fuera = {i for i, q in zip(posiciones, quitar) if q}
                nueva = "".join(c for i, c in enumerate(p) if i not in fuera)
                if nueva and nueva != v:
                    nuevas.setdefault(v, []).append(nueva)
    return Gramatica(nuevas, g.inicial), nulos


def eliminar_unitarias(g: Gramatica) -> tuple[Gramatica, dict[str, set[str]]]:
    """Para cada par unitario (A, B), A recibe las producciones no unitarias de B."""
    pares = {v: {v} for v in g.variables()}
    cambio = True
    while cambio:
        cambio = False
        for a in pares:
            for b in list(pares[a]):
                for p in g.producciones.get(b, []):
                    if len(p) == 1 and es_variable(p) and p not in pares[a]:
                        pares[a].add(p)
                        cambio = True
    nuevas: dict[str, list[str]] = {}
    for a in g.producciones:
        for b in sorted(pares[a], key=lambda x: (x != a, x)):
            for p in g.producciones.get(b, []):
                if not (len(p) == 1 and es_variable(p)):
                    nuevas.setdefault(a, []).append(p)
    return Gramatica(nuevas, g.inicial), pares


def generadoras(g: Gramatica) -> set[str]:
    resultado: set[str] = set()
    cambio = True
    while cambio:
        cambio = False
        for v, ps in g.producciones.items():
            if v not in resultado and any(all(not es_variable(c) or c in resultado for c in p) for p in ps):
                resultado.add(v)
                cambio = True
    return resultado


def alcanzables(g: Gramatica) -> set[str]:
    resultado, pila = {g.inicial}, [g.inicial]
    while pila:
        for p in g.producciones.get(pila.pop(), []):
            for c in p:
                if es_variable(c) and c not in resultado:
                    resultado.add(c)
                    pila.append(c)
    return resultado


def eliminar_inutiles(g: Gramatica) -> tuple[Gramatica, set[str], set[str]]:
    """Primero se quitan las no generadoras y despues las inalcanzables (en ese orden)."""
    gen = generadoras(g)
    paso1 = Gramatica({v: [p for p in ps if all(not es_variable(c) or c in gen for c in p)]
                       for v, ps in g.producciones.items() if v in gen}, g.inicial)
    alc = alcanzables(paso1)
    paso2 = Gramatica({v: ps for v, ps in paso1.producciones.items() if v in alc}, g.inicial)
    return paso2, set(g.variables()) - gen, set(paso1.producciones) - alc


def a_fnc(g: Gramatica) -> Gramatica:
    """Lleva una gramatica sin λ, unitarias ni inutiles a Forma Normal de Chomsky."""
    libres = [c for c in string.ascii_uppercase if c not in g.variables()]
    nuevas = {v: [] for v in g.producciones}
    por_terminal: dict[str, str] = {}
    por_pareja: dict[str, str] = {}

    def variable_de_terminal(t: str) -> str:
        if t not in por_terminal:
            por_terminal[t] = libres.pop(0)
            nuevas[por_terminal[t]] = [t]
        return por_terminal[t]

    def variable_de_cola(cola: str) -> str:
        if len(cola) == 1:
            return cola
        if cola not in por_pareja:
            por_pareja[cola] = libres.pop(0)
            nuevas[por_pareja[cola]] = [cola[0] + variable_de_cola(cola[1:])]
        return por_pareja[cola]

    for v, ps in g.producciones.items():
        for p in ps:
            if len(p) == 1:
                nuevas[v].append(p)
                continue
            simbolos = "".join(c if es_variable(c) else variable_de_terminal(c) for c in p)
            nuevas[v].append(simbolos[0] + variable_de_cola(simbolos[1:]))
    return Gramatica(nuevas, g.inicial)


def cyk(g: Gramatica, w: str) -> tuple[bool, list[list[set[str]]]]:
    """Tabla CYK: tabla[i][l-1] son las variables que generan w[i:i+l]."""
    n = len(w)
    if n == 0:
        return False, []
    tabla = [[set() for _ in range(n)] for _ in range(n)]
    for i, c in enumerate(w):
        tabla[i][0] = {v for v, ps in g.producciones.items() if c in ps}
    for largo in range(2, n + 1):
        for i in range(n - largo + 1):
            for corte in range(1, largo):
                izquierda, derecha = tabla[i][corte - 1], tabla[i + corte][largo - corte - 1]
                for v, ps in g.producciones.items():
                    if any(len(p) == 2 and p[0] in izquierda and p[1] in derecha for p in ps):
                        tabla[i][largo - 1].add(v)
    return g.inicial in tabla[0][n - 1], tabla


def arbol_cyk(g: Gramatica, w: str, v: str | None = None, i: int = 0, largo: int | None = None) -> tuple:
    """Un arbol de derivacion (variable, hijos) reconstruido a partir de la tabla CYK."""
    v = v or g.inicial
    largo = len(w) if largo is None else largo
    if largo == 1:
        return (v, w[i])
    _, tabla = cyk(g, w)
    for corte in range(1, largo):
        for p in g.producciones[v]:
            if len(p) == 2 and p[0] in tabla[i][corte - 1] and p[1] in tabla[i + corte][largo - corte - 1]:
                return (v, arbol_cyk(g, w, p[0], i, corte), arbol_cyk(g, w, p[1], i + corte, largo - corte))
    raise ValueError("La cadena no pertenece al lenguaje.")


def dibujar_arbol(nodo, prefijo: str = "", ultimo: bool = True, raiz: bool = True) -> list[str]:
    conector = "" if raiz else ("└── " if ultimo else "├── ")
    if isinstance(nodo, str):
        return [prefijo + conector + nodo]
    lineas = [prefijo + conector + nodo[0]]
    hijos = nodo[1:]
    for k, h in enumerate(hijos):
        extension = "" if raiz else ("    " if ultimo else "│   ")
        lineas += dibujar_arbol(h, prefijo + extension, k == len(hijos) - 1, False)
    return lineas


def generar(g: Gramatica, n: int) -> set[str]:
    """Cadenas de longitud 1..n por derivaciones por la izquierda (gramatica sin λ ni unitarias)."""
    resultado, vistas, pendientes = set(), set(), [g.inicial]
    while pendientes:
        forma = pendientes.pop()
        if forma in vistas or len(forma) > n:
            continue
        vistas.add(forma)
        k = next((i for i, c in enumerate(forma) if es_variable(c)), None)
        if k is None:
            resultado.add(forma)
            continue
        for p in g.producciones.get(forma[k], []):
            pendientes.append(forma[:k] + p + forma[k + 1:])
    return resultado


def escribir_jff(g: Gramatica, ruta: Path) -> None:
    raiz = ET.Element("structure")
    ET.SubElement(raiz, "type").text = "grammar"
    for v in g.variables():
        for p in g.producciones.get(v, []):
            prod = ET.SubElement(raiz, "production")
            ET.SubElement(prod, "left").text = v
            derecha = ET.SubElement(prod, "right")
            if p:
                derecha.text = p
    ET.indent(raiz, space="  ")
    ruta.write_text('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
                    + ET.tostring(raiz, encoding="unicode") + "\n", encoding="utf-8")


def leer_cadenas(ruta: Path) -> tuple[list[str], list[str]]:
    dentro, fuera, actual = [], [], None
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if linea.startswith("# pertenecen"):
            actual = dentro
        elif linea.startswith("# no pertenecen"):
            actual = fuera
        elif linea and not linea.startswith("#") and actual is not None:
            actual.append("" if linea == LAMBDA else linea)
    return dentro, fuera


def informe(nombre: str, carpeta: Path) -> str:
    original = Gramatica.leer((carpeta / f"{nombre}.txt").read_text(encoding="utf-8"))
    sin_lambda, nulos = eliminar_lambda(original)
    sin_unitarias, pares = eliminar_unitarias(sin_lambda)
    limpia, no_generadoras, inalcanzables = eliminar_inutiles(sin_unitarias)
    fnc = a_fnc(limpia)

    escribir_jff(original, carpeta / f"{nombre}-original.jff")
    escribir_jff(fnc, carpeta / f"{nombre}-fnc.jff")

    salida = [f"== {nombre} ==", "Original:", original.texto(),
              f"\nAnulables: {sorted(nulos)}", "Sin producciones λ:", sin_lambda.texto(),
              "\nPares unitarios: " + ", ".join(f"({a},{b})" for a in pares for b in sorted(pares[a]) if a != b),
              "Sin producciones unitarias:", sin_unitarias.texto(),
              f"\nNo generadoras: {sorted(no_generadoras)}  Inalcanzables: {sorted(inalcanzables)}",
              "Sin simbolos inutiles:", limpia.texto(), "\nForma Normal de Chomsky:", fnc.texto()]

    fng = None
    archivo_fng = carpeta / f"{nombre}-fng.txt"
    if archivo_fng.exists():
        fng = Gramatica.leer(archivo_fng.read_text(encoding="utf-8"))
        escribir_jff(fng, carpeta / f"{nombre}-fng.jff")
        iguales = generar(fng, LONGITUD) == generar(fnc, LONGITUD)
        salida += ["\nForma Normal de Greibach (de " + archivo_fng.name + "):", fng.texto(),
                   f"Genera las mismas cadenas que la FNC hasta longitud {LONGITUD}: {'si' if iguales else 'NO'}"]

    cadenas = carpeta / "cadenas.txt"
    if cadenas.exists():
        dentro, fuera = leer_cadenas(cadenas)
        generadas = generar(fng, LONGITUD) if fng else set()
        salida.append("\nCadena      FNC (CYK)" + ("   FNG" if fng else ""))
        for w in dentro + fuera:
            fila = f"{w or LAMBDA:<11} {'acepta' if cyk(fnc, w)[0] else 'rechaza':<11}"
            if fng:
                fila += " " + ("acepta" if w in generadas else "rechaza")
            salida.append(fila)
    return "\n".join(salida)


if __name__ == "__main__":
    carpeta = RAIZ / "gramaticas"
    nombres = sys.argv[1:] or [p.stem for p in sorted(carpeta.glob("*.txt"))
                                if p.stem != "cadenas" and not p.stem.endswith("-fng")]
    for nombre in nombres:
        print(informe(nombre, carpeta), end="\n\n")
