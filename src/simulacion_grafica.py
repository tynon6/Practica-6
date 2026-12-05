"""Datos para la visualizacion: etapas de conversion y pasos de la simulacion grafica.

No depende de Flet. La interfaz solo resalta lo que devuelven estas funciones.
"""

from __future__ import annotations

from dataclasses import dataclass

import conversiones as cv
from automata import LAMBDA, Automata
from thompson import pipeline


@dataclass(frozen=True)
class PasoGrafico:
    indice: int
    leido: str
    restante: str
    simbolo: str | None
    activos: frozenset[str]
    transiciones: frozenset[tuple[str, str, str]]

    @property
    def aristas(self) -> frozenset[tuple[str, str]]:
        return frozenset((o, d) for o, _, d in self.transiciones)


def _lambdas_dentro(automata: Automata, estados: frozenset[str]) -> set[tuple[str, str, str]]:
    return {(p, LAMBDA, q) for p in estados for q in automata.destinos(p, LAMBDA) if q in estados}


def simular(automata: Automata, cadena: str) -> list[PasoGrafico]:
    """Un paso por simbolo, mas el paso 0 antes de leer.

    En un AFD el conjunto activo tiene un estado (o ninguno si cayo en la trampa).
    En un AFN o AFN-lambda es el conjunto de estados posibles tras la cerradura.
    """
    if automata.es_determinista():
        return _simular_afd(automata, cadena)
    return _simular_afn(automata, cadena)


def _simular_afd(automata: Automata, cadena: str) -> list[PasoGrafico]:
    _, traza = automata.simular_afd(cadena)
    pasos = [PasoGrafico(0, "", cadena, None, frozenset({automata.inicial}), frozenset())]
    for i, simbolo in enumerate(cadena, start=1):
        siguiente, usadas = None, frozenset()
        if i <= len(traza):
            t = traza[i - 1]
            siguiente = t["siguiente"]
            if siguiente is not None:
                usadas = frozenset({(t["estado"], simbolo, siguiente)})
        activos = frozenset({siguiente}) if siguiente is not None else frozenset()
        pasos.append(PasoGrafico(i, cadena[:i], cadena[i:], simbolo, activos, usadas))
    return pasos


def _simular_afn(automata: Automata, cadena: str) -> list[PasoGrafico]:
    _, pasos_cv = cv.simular_afn(automata, cadena)
    pasos = []
    for i, p in enumerate(pasos_cv):
        despues = frozenset(p["despues"])
        usadas = _lambdas_dentro(automata, despues)
        if p["simbolo"] is not None:
            usadas |= {(o, p["simbolo"], d) for o in p["antes"] for d in automata.destinos(o, p["simbolo"])}
        pasos.append(PasoGrafico(i, cadena[:i], cadena[i:], p["simbolo"], despues, frozenset(usadas)))
    return pasos


def aceptada(automata: Automata, pasos: list[PasoGrafico]) -> bool:
    return bool(pasos[-1].activos & automata.finales)


def recorrido(pasos: list[PasoGrafico]) -> list[frozenset[str]]:
    return [p.activos for p in pasos]


def etapas_de_automata(automata: Automata) -> list[tuple[str, Automata]]:
    """El automata original y el obtenido por cada conversion que le aplique."""
    etapas = [(f"Original ({automata.tipo()})", automata)]
    actual = automata
    if actual.tiene_lambda():
        actual, _ = cv.eliminar_lambda(actual)
        actual, _ = cv.eliminar_inaccesibles(actual)
        etapas.append(("AFN sin λ", actual))
    if not actual.es_determinista():
        actual, _ = cv.subconjuntos(actual)
        etapas.append(("AFD por subconjuntos", actual))
    minimo, _ = cv.minimizar(actual)
    etapas.append(("AFD mínimo", minimo))
    return etapas


def etapas_de_expresion(texto: str, clases: dict[str, str] | None = None) -> list[tuple[str, Automata]]:
    p = pipeline(texto, clases)
    return [("AFN-λ (Thompson)", p.thompson.afn_lambda), ("AFN sin λ", p.afn),
            ("AFD por subconjuntos", p.afd), ("AFD mínimo", p.minimo)]
