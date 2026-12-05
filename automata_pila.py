"""Modelo de automata de pila y lectura/escritura en texto, .jff y .json.

Las cadenas de la pila siguen la convencion de JFLAP: en "saca" y "mete" el
primer simbolo es el tope. Internamente la pila es una tupla con el tope al
final (a la derecha), como en la tabla del anexo de la practica.
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

from automata import LAMBDA, LAMBDA_VISIBLE

CRITERIOS = {"final": "Estado final", "vacia": "Pila vacia"}
SINONIMOS_LAMBDA = {"", "λ", "ε", "eps", "lambda"}


class ErrorPila(ValueError):
    pass


def ver(cadena: str) -> str:
    return LAMBDA_VISIBLE if cadena == LAMBDA else cadena


def normalizar(texto: str) -> str:
    texto = texto.strip()
    return LAMBDA if texto in SINONIMOS_LAMBDA else texto


@dataclass(frozen=True)
class TransicionPila:
    origen: str
    lee: str
    saca: str
    mete: str
    destino: str

    @property
    def etiqueta(self) -> str:
        return f"{ver(self.lee)}, {ver(self.saca)} ; {ver(self.mete)}"

    def __str__(self) -> str:
        return f"{self.origen} --{self.etiqueta}--> {self.destino}"


def aplicar_pila(pila: tuple[str, ...], saca: str, mete: str) -> tuple[str, ...] | None:
    """Saca y mete en una pila con el tope al final. None si el tope no coincide."""
    n = len(saca)
    if n > len(pila) or tuple(reversed(saca)) != pila[len(pila) - n:]:
        return None
    return pila[:len(pila) - n] + tuple(reversed(mete))


@dataclass
class AutomataPila:
    estados: list[str]
    inicial: str
    finales: set[str]
    transiciones: list[TransicionPila]
    simbolo_inicial: str = "Z"
    criterio: str = "final"
    nombre: str = ""
    _por_estado: dict[str, list[TransicionPila]] = field(default_factory=dict, repr=False)

    def __post_init__(self):
        self.estados = list(dict.fromkeys(self.estados))
        self.finales = set(self.finales)
        errores = self.errores()
        if errores:
            raise ErrorPila(" ".join(errores))
        self._por_estado = {q: [] for q in self.estados}
        for t in self.transiciones:
            self._por_estado[t.origen].append(t)

    def errores(self) -> list[str]:
        errores = []
        if not self.estados:
            errores.append("Defina al menos un estado.")
        if self.inicial not in self.estados:
            errores.append(f"El estado inicial '{self.inicial}' no esta en la lista de estados.")
        for q in sorted(self.finales - set(self.estados)):
            errores.append(f"El estado final '{q}' no esta en la lista de estados.")
        if len(self.simbolo_inicial) != 1:
            errores.append("El simbolo inicial de pila debe ser un solo caracter.")
        if self.criterio not in CRITERIOS:
            errores.append(f"Criterio desconocido: {self.criterio}.")
        for t in self.transiciones:
            for q in (t.origen, t.destino):
                if q not in self.estados:
                    errores.append(f"La transicion {t} usa el estado '{q}', que no esta definido.")
        return errores

    def desde(self, estado: str) -> list[TransicionPila]:
        return self._por_estado.get(estado, [])

    @property
    def alfabeto(self) -> list[str]:
        return sorted({c for t in self.transiciones for c in t.lee})

    @property
    def alfabeto_pila(self) -> list[str]:
        simbolos = {c for t in self.transiciones for c in t.saca + t.mete} | {self.simbolo_inicial}
        return sorted(simbolos)

    def tiene_lambda(self) -> bool:
        return any(t.lee == LAMBDA for t in self.transiciones)

    def conflictos(self) -> list[tuple[TransicionPila, TransicionPila]]:
        """Parejas de transiciones que podrian aplicarse a la misma configuracion."""
        def compatibles(x: str, y: str) -> bool:
            return x.startswith(y) or y.startswith(x)

        pares = []
        for q in self.estados:
            ts = self.desde(q)
            for i, t1 in enumerate(ts):
                for t2 in ts[i + 1:]:
                    if compatibles(t1.lee, t2.lee) and compatibles(t1.saca, t2.saca):
                        pares.append((t1, t2))
        return pares

    def es_determinista(self) -> bool:
        return not self.conflictos()

    def con_criterio(self, criterio: str) -> AutomataPila:
        return AutomataPila(self.estados, self.inicial, self.finales, self.transiciones,
                            self.simbolo_inicial, criterio, self.nombre)

    def tupla(self) -> str:
        finales = "{" + ", ".join(q for q in self.estados if q in self.finales) + "}" if self.finales else "{ }"
        return (f"M = (Q, Σ, Γ, δ, {self.inicial}, {self.simbolo_inicial}, F) con "
                f"Q = {{{', '.join(self.estados)}}}, Σ = {{{', '.join(self.alfabeto)}}}, "
                f"Γ = {{{', '.join(self.alfabeto_pila)}}}, F = {finales}; "
                f"acepta por {CRITERIOS[self.criterio].lower()}")


def desde_texto(estados: str, inicial: str, finales: str, transiciones: str,
                simbolo_inicial: str = "Z", criterio: str = "final", nombre: str = "") -> AutomataPila:
    """Una transicion por renglon: origen, lee, saca, mete, destino (λ o vacio para lambda)."""
    lista = []
    for n, renglon in enumerate(transiciones.splitlines(), start=1):
        renglon = renglon.split("#", 1)[0].strip()
        if not renglon:
            continue
        partes = [p.strip() for p in renglon.split(",")]
        if len(partes) != 5:
            raise ErrorPila(f"Renglon {n}: se esperaban 5 campos (origen, lee, saca, mete, destino) "
                            f"y hay {len(partes)}.")
        o, lee, saca, mete, d = partes
        if not o or not d:
            raise ErrorPila(f"Renglon {n}: falta el estado de origen o de destino.")
        lista.append(TransicionPila(o, normalizar(lee), normalizar(saca), normalizar(mete), d))

    nombres = [q.strip() for q in estados.split(",") if q.strip()]
    if not nombres:
        nombres = [inicial.strip()] + [q for t in lista for q in (t.origen, t.destino)]
    return AutomataPila(nombres, inicial.strip(), {q.strip() for q in finales.split(",") if q.strip()},
                        lista, simbolo_inicial.strip() or "Z", criterio, nombre)


def a_texto(ap: AutomataPila) -> dict[str, str]:
    return {"estados": ", ".join(ap.estados), "inicial": ap.inicial,
            "finales": ", ".join(q for q in ap.estados if q in ap.finales),
            "simbolo_inicial": ap.simbolo_inicial, "criterio": ap.criterio,
            "transiciones": "\n".join(f"{t.origen}, {ver(t.lee)}, {ver(t.saca)}, {ver(t.mete)}, {t.destino}"
                                      for t in ap.transiciones)}


def leer_jff_texto(texto: str, nombre: str = "", criterio: str | None = None) -> AutomataPila:
    """JFLAP siempre usa Z como simbolo inicial y no guarda el criterio de aceptacion."""
    try:
        raiz = ET.fromstring(texto.strip())
    except ET.ParseError as e:
        raise ErrorPila(f"El archivo .jff no es XML valido: {e}") from e
    tipo = raiz.findtext("type", default="").strip()
    if tipo != "pda":
        raise ErrorPila(f"El archivo no es un automata de pila (type={tipo or '?'}).")
    nodo = raiz.find("automaton")
    if nodo is None:
        nodo = raiz
    ids, estados, finales, inicial = {}, [], set(), None
    for e in nodo.iter("state"):
        nom = e.get("name") or f"q{e.get('id')}"
        ids[e.get("id")] = nom
        estados.append(nom)
        if e.find("initial") is not None:
            inicial = nom
        if e.find("final") is not None:
            finales.add(nom)
    if inicial is None:
        raise ErrorPila("El archivo no declara estado inicial (<initial/>).")
    lista = []
    for t in nodo.iter("transition"):
        try:
            o, d = ids[t.findtext("from").strip()], ids[t.findtext("to").strip()]
        except (KeyError, AttributeError) as e:
            raise ErrorPila("Una transicion hace referencia a un estado inexistente.") from e
        lista.append(TransicionPila(o, t.findtext("read") or "", t.findtext("pop") or "",
                                    t.findtext("push") or "", d))
    criterio = criterio or ("final" if finales else "vacia")
    return AutomataPila(estados, inicial, finales, lista, "Z", criterio, nombre)


def escribir_jff_texto(ap: AutomataPila, posiciones: dict[str, tuple[float, float]] | None = None) -> str:
    if ap.simbolo_inicial != "Z":
        raise ErrorPila("JFLAP solo admite Z como simbolo inicial de pila; renombre el simbolo antes de exportar.")
    posiciones = posiciones or {q: (100 + 150 * i, 200) for i, q in enumerate(ap.estados)}
    raiz = ET.Element("structure")
    ET.SubElement(raiz, "type").text = "pda"
    nodo = ET.SubElement(raiz, "automaton")
    ids = {q: str(i) for i, q in enumerate(ap.estados)}
    for q in ap.estados:
        e = ET.SubElement(nodo, "state", id=ids[q], name=q)
        ET.SubElement(e, "x").text = f"{posiciones[q][0]:.1f}"
        ET.SubElement(e, "y").text = f"{posiciones[q][1]:.1f}"
        if q == ap.inicial:
            ET.SubElement(e, "initial")
        if q in ap.finales:
            ET.SubElement(e, "final")
    for t in ap.transiciones:
        x = ET.SubElement(nodo, "transition")
        ET.SubElement(x, "from").text = ids[t.origen]
        ET.SubElement(x, "to").text = ids[t.destino]
        for etiqueta, valor in (("read", t.lee), ("pop", t.saca), ("push", t.mete)):
            ET.SubElement(x, etiqueta).text = valor or None
    ET.indent(raiz, space="  ")
    return '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n' + ET.tostring(raiz, encoding="unicode") + "\n"


def leer_json_texto(texto: str, nombre: str = "") -> AutomataPila:
    try:
        datos = json.loads(texto)
        if datos.get("tipo") != "pila":
            raise ErrorPila("El .json no describe un automata de pila (falta \"tipo\": \"pila\").")
        lista = [TransicionPila(t["desde"], t.get("lee", ""), t.get("saca", ""), t.get("mete", ""), t["hacia"])
                 for t in datos["transiciones"]]
        return AutomataPila(datos["estados"], datos["inicial"], set(datos.get("finales", [])), lista,
                            datos.get("simbolo_inicial", "Z"), datos.get("criterio", "final"), nombre)
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        raise ErrorPila(f"El archivo .json no tiene el esquema esperado: {e}") from e


def escribir_json_texto(ap: AutomataPila) -> str:
    datos = {"tipo": "pila", "estados": ap.estados, "inicial": ap.inicial,
             "finales": [q for q in ap.estados if q in ap.finales],
             "simbolo_inicial": ap.simbolo_inicial, "criterio": ap.criterio,
             "transiciones": [{"desde": t.origen, "lee": t.lee, "saca": t.saca, "mete": t.mete, "hacia": t.destino}
                              for t in ap.transiciones]}
    return json.dumps(datos, ensure_ascii=False, indent=2) + "\n"


def es_archivo_pila(ruta: Path) -> bool:
    try:
        texto = ruta.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    if ruta.suffix == ".jff":
        return "<type>pda</type>" in texto
    return ruta.suffix == ".json" and '"tipo": "pila"' in texto


def leer_archivo(ruta, criterio: str | None = None) -> AutomataPila:
    ruta = Path(ruta)
    texto = ruta.read_text(encoding="utf-8")
    if ruta.suffix.lower() == ".jff":
        return leer_jff_texto(texto, ruta.stem, criterio)
    if ruta.suffix.lower() == ".json":
        ap = leer_json_texto(texto, ruta.stem)
        return ap.con_criterio(criterio) if criterio else ap
    raise ErrorPila(f"Extension no admitida: {ruta.suffix}. Use .jff o .json.")


def leer_casos(texto: str) -> tuple[str | None, list[tuple[str, bool]]]:
    """Lista de cadenas: "cadena  acepta|rechaza" por renglon; el encabezado puede indicar el criterio."""
    criterio, casos = None, []
    for renglon in texto.splitlines():
        if renglon.startswith("#"):
            if "pila vacia" in renglon:
                criterio = "vacia"
            elif "estado final" in renglon:
                criterio = "final"
            continue
        partes = renglon.split()
        if len(partes) != 2 or partes[1] not in ("acepta", "rechaza"):
            continue
        casos.append((normalizar(partes[0]), partes[1] == "acepta"))
    return criterio, casos
