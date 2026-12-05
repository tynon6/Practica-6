"""Dibujo de automatas en Flet a partir de la geometria de disposicion.py."""

from __future__ import annotations

import math

import flet as ft
import flet.canvas as cv

from automata import Automata
from disposicion import (RADIO, Arista, Trazo, agrupar_aristas, aristas_desde_etiquetas, geometria,
                         posicion_etiqueta, posiciones_iniciales, tamaño)

MAX_ESTADOS = 60
COLOR_LINEA = ft.Colors.ON_SURFACE
COLOR_ESTADO = ft.Colors.PRIMARY
COLOR_ETIQUETA = ft.Colors.TERTIARY
COLOR_RESALTE = ft.Colors.ORANGE


def _punta(x: float, y: float, angulo: float, color) -> cv.Path:
    largo, abertura = 10, 0.45
    return cv.Path([
        cv.Path.MoveTo(x, y),
        cv.Path.LineTo(x - largo * math.cos(angulo - abertura), y - largo * math.sin(angulo - abertura)),
        cv.Path.LineTo(x - largo * math.cos(angulo + abertura), y - largo * math.sin(angulo + abertura)),
        cv.Path.Close(),
    ], paint=ft.Paint(color=color, style=ft.PaintingStyle.FILL))


def _texto_corto(texto: str, limite: int = 28) -> str:
    return texto if len(texto) <= limite else texto[:limite - 2] + "…"


def formas_aristas(trazos: list[Trazo], usadas: set[tuple[str, str]] | frozenset = frozenset()) -> list:
    formas = []
    for t in trazos:
        resaltada = (t.arista.origen, t.arista.destino) in usadas
        color = COLOR_RESALTE if resaltada else COLOR_LINEA
        pintura = ft.Paint(color=color, stroke_width=3 if resaltada else 1.4, style=ft.PaintingStyle.STROKE)
        if t.tipo == "bucle":
            p0, c1, c2, p1 = t.puntos
            camino = [cv.Path.MoveTo(*p0), cv.Path.CubicTo(c1[0], c1[1], c2[0], c2[1], p1[0], p1[1])]
        else:
            p0, c, p1 = t.puntos
            camino = [cv.Path.MoveTo(*p0), cv.Path.QuadraticTo(c[0], c[1], p1[0], p1[1])]
        formas.append(cv.Path(camino, paint=pintura))
        formas.append(_punta(t.puntos[-1][0], t.puntos[-1][1], t.angulo, color))
        estilo = ft.TextStyle(size=11, weight=ft.FontWeight.BOLD, color=COLOR_RESALTE if resaltada else COLOR_ETIQUETA)
        renglones = t.arista.etiqueta.split("\n")
        x, y = posicion_etiqueta(t, len(renglones))
        formas.append(cv.Text(x, y, "\n".join(_texto_corto(r) for r in renglones), style=estilo,
                              alignment=ft.Alignment.CENTER, text_align=ft.TextAlign.CENTER))
    return formas


def forma_inicial(posicion) -> list:
    x, y = posicion
    return [cv.Line(x - RADIO - 28, y, x - RADIO - 2, y, ft.Paint(color=COLOR_LINEA, stroke_width=2)),
            _punta(x - RADIO - 1, y, 0, COLOR_LINEA)]


def formas_estados(posiciones, finales, resaltados) -> list:
    formas = []
    for q, (x, y) in posiciones.items():
        activo = q in resaltados
        relleno = ft.Colors.with_opacity(0.85, COLOR_RESALTE) if activo else ft.Colors.SURFACE
        formas.append(cv.Circle(x, y, RADIO, ft.Paint(color=relleno, style=ft.PaintingStyle.FILL)))
        formas.append(cv.Circle(x, y, RADIO, ft.Paint(color=COLOR_ESTADO, stroke_width=2,
                                                      style=ft.PaintingStyle.STROKE)))
        if q in finales:
            formas.append(cv.Circle(x, y, RADIO - 4, ft.Paint(color=COLOR_ESTADO, stroke_width=1.5,
                                                              style=ft.PaintingStyle.STROKE)))
        formas.append(cv.Text(x, y, _texto_corto(q, 5), alignment=ft.Alignment.CENTER,
                              style=ft.TextStyle(size=11, weight=ft.FontWeight.BOLD,
                                                 color=ft.Colors.BLACK if activo else COLOR_LINEA)))
    return formas


def dibujar(automata: Automata | None = None, *, estados: list[str] | None = None, inicial: str | None = None,
            finales: set[str] | None = None, etiquetas: dict[tuple[str, str], str] | None = None,
            resaltados: set[str] | None = None, aristas_resaltadas: set[tuple[str, str]] | None = None,
            ancho: int = 640, alto: int = 420) -> ft.Control:
    """Dibujo fijo. Recibe un Automata o un automata generalizado (etiquetas con expresiones)."""
    if automata is not None:
        estados, inicial, finales = list(automata.estados), automata.inicial, set(automata.finales)
        aristas = agrupar_aristas(automata)
    else:
        aristas = aristas_desde_etiquetas(etiquetas or {})
    estados, finales = estados or [], finales or set()
    if not estados:
        return ft.Text("Sin automata cargado.", italic=True)
    if len(estados) > MAX_ESTADOS:
        return ft.Text(f"El automata tiene {len(estados)} estados; consulte la tabla de transiciones.", italic=True)

    posiciones = posiciones_iniciales(estados, inicial, aristas, ancho, alto)
    w, h = tamaño(posiciones, ancho, alto)
    formas = formas_aristas(geometria(aristas, posiciones, inicial), aristas_resaltadas or set())
    if inicial in posiciones:
        formas += forma_inicial(posiciones[inicial])
    formas += formas_estados(posiciones, finales, resaltados or set())
    return ft.Container(cv.Canvas(formas, width=w, height=h), width=w, height=h,
                        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT), border_radius=8)


class LienzoInteractivo:
    """Lienzo con estados que se pueden arrastrar y resaltar."""

    def __init__(self, ancho: int = 760, alto: int = 460):
        self.ancho_base, self.alto_base = ancho, alto
        self.estados: list[str] = []
        self.inicial: str | None = None
        self.finales: set[str] = set()
        self.aristas: list[Arista] = []
        self.posiciones: dict[str, tuple[float, float]] = {}
        self.activos: frozenset[str] = frozenset()
        self.usadas: frozenset[tuple[str, str]] = frozenset()
        self.nodos: dict[str, ft.GestureDetector] = {}
        self.lienzo = cv.Canvas([], width=ancho, height=alto)
        self.pila = ft.Stack([self.lienzo], width=ancho, height=alto)
        self.control = ft.Row([ft.Container(self.pila, border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
                                            border_radius=8)], scroll=ft.ScrollMode.AUTO)

    def mostrar(self, automata: Automata, posiciones: dict | None = None):
        self.mostrar_grafo(list(automata.estados), automata.inicial, set(automata.finales),
                           agrupar_aristas(automata), posiciones)

    def mostrar_grafo(self, estados: list[str], inicial: str, finales: set[str], aristas: list[Arista],
                      posiciones: dict | None = None):
        """Para cualquier automata dibujable como grafo (finito o de pila)."""
        self.estados, self.inicial, self.finales, self.aristas = list(estados), inicial, set(finales), aristas
        self.posiciones = dict(posiciones) if posiciones else self._calcular_posiciones()
        self.activos, self.usadas = frozenset(), frozenset()
        self._crear_nodos()
        self._redibujar()

    def reacomodar(self):
        if self.estados:
            self.posiciones = self._calcular_posiciones()
            self._crear_nodos()
            self._redibujar()

    def resaltar(self, activos=frozenset(), usadas=frozenset()):
        self.activos, self.usadas = frozenset(activos), frozenset(usadas)
        for q, nodo in self.nodos.items():
            nodo.content = self._circulo(q)
        self._redibujar()

    def _calcular_posiciones(self):
        return posiciones_iniciales(self.estados, self.inicial, self.aristas, self.ancho_base, self.alto_base)

    def _circulo(self, q: str) -> ft.Container:
        activo = q in self.activos
        texto = ft.Text(q if len(q) <= 5 else q[:4] + "…", size=11, weight=ft.FontWeight.BOLD,
                        color=ft.Colors.BLACK if activo else COLOR_LINEA)
        interior = texto
        if q in self.finales:
            interior = ft.Container(texto, width=2 * RADIO - 8, height=2 * RADIO - 8, border_radius=RADIO,
                                    border=ft.Border.all(1.5, COLOR_ESTADO), alignment=ft.Alignment.CENTER)
        return ft.Container(interior, width=2 * RADIO, height=2 * RADIO, border_radius=RADIO,
                            border=ft.Border.all(2, COLOR_ESTADO), alignment=ft.Alignment.CENTER,
                            bgcolor=ft.Colors.with_opacity(0.9, COLOR_RESALTE) if activo else ft.Colors.SURFACE)

    def _crear_nodos(self):
        self.nodos = {}
        for q, (x, y) in self.posiciones.items():
            self.nodos[q] = ft.GestureDetector(content=self._circulo(q), left=x - RADIO, top=y - RADIO,
                                               mouse_cursor=ft.MouseCursor.MOVE, drag_interval=20,
                                               on_pan_update=self._al_arrastrar(q))
        self._ajustar_tamaño()
        self.pila.controls = [self.lienzo, *self.nodos.values()]

    def _ajustar_tamaño(self):
        w, h = tamaño(self.posiciones, self.ancho_base, self.alto_base)
        self.lienzo.width = self.pila.width = w
        self.lienzo.height = self.pila.height = h

    def _al_arrastrar(self, q: str):
        def mover(e: ft.DragUpdateEvent):
            x, y = self.posiciones[q]
            x = min(max(x + e.local_delta.x, RADIO + 2), self.pila.width - RADIO - 2)
            y = min(max(y + e.local_delta.y, RADIO + 2), self.pila.height - RADIO - 2)
            self.posiciones[q] = (x, y)
            self.nodos[q].left, self.nodos[q].top = x - RADIO, y - RADIO
            self._redibujar()
            self.pila.update()
        return mover

    def _redibujar(self):
        if not self.estados:
            self.lienzo.shapes = []
            return
        formas = formas_aristas(geometria(self.aristas, self.posiciones, self.inicial), self.usadas)
        if self.inicial in self.posiciones:
            formas += forma_inicial(self.posiciones[self.inicial])
        self.lienzo.shapes = formas
