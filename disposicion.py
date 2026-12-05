"""Posicion de los estados y geometria de las aristas de un automata.

No depende de Flet: dibujo.py solo pinta lo que se calcula aqui.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass

from automata import Automata, resumir_simbolos

RADIO = 20
MARGEN = 70
SEPARACION_X = (100, 150)
SEPARACION_Y = (75, 115)
HOLGURA = 8
MAX_POR_COLUMNA = 5
ALTURAS = (30, 45, 60, 80, 100, 125, 150, 180, 215, 255, 300)

Punto = tuple[float, float]


@dataclass(frozen=True)
class Arista:
    origen: str
    destino: str
    simbolos: tuple[str, ...]
    etiqueta: str


@dataclass(frozen=True)
class Trazo:
    arista: Arista
    tipo: str
    puntos: tuple[Punto, ...]
    angulo: float
    etiqueta: Punto


def agrupar_aristas(automata: Automata) -> list[Arista]:
    """Una arista por pareja (origen, destino) con todos sus simbolos en la etiqueta."""
    grupos: dict[tuple[str, str], list[str]] = {}
    for o, s, d in automata.lista_transiciones():
        grupos.setdefault((o, d), []).append(s)
    return [Arista(o, d, tuple(sorted(ss)), resumir_simbolos(ss)) for (o, d), ss in grupos.items()]


def aristas_desde_etiquetas(etiquetas: dict[tuple[str, str], str]) -> list[Arista]:
    return [Arista(o, d, (), texto) for (o, d), texto in etiquetas.items()]


def aristas_en_renglones(transiciones: list[tuple[str, str, str]]) -> list[Arista]:
    """Una arista por pareja (origen, destino) con una etiqueta por renglon (automatas de pila)."""
    grupos: dict[tuple[str, str], list[str]] = {}
    for o, etiqueta, d in transiciones:
        grupos.setdefault((o, d), []).append(etiqueta)
    return [Arista(o, d, tuple(es), "\n".join(es)) for (o, d), es in grupos.items()]


def capas(estados: list[str], inicial: str, aristas: list[Arista]) -> dict[str, int]:
    """Distancia (en transiciones) desde el estado inicial; los inalcanzables van al final."""
    sucesores: dict[str, list[str]] = {q: [] for q in estados}
    for a in aristas:
        if a.destino not in sucesores[a.origen]:
            sucesores[a.origen].append(a.destino)
    nivel = {inicial: 0}
    cola = deque([inicial])
    while cola:
        q = cola.popleft()
        for d in sucesores.get(q, []):
            if d not in nivel:
                nivel[d] = nivel[q] + 1
                cola.append(d)
    extra = max(nivel.values()) + 1
    for q in estados:
        nivel.setdefault(q, extra)
    return nivel


def posiciones_iniciales(estados: list[str], inicial: str, aristas: list[Arista],
                         ancho: float = 760, alto: float = 460) -> dict[str, Punto]:
    """Disposicion por capas: una columna por distancia al inicial, estados apilados en cada una.

    Dos estados nunca comparten (columna, fila), asi que cada posicion es unica.
    """
    nivel = capas(estados, inicial, aristas)
    por_capa: dict[int, list[str]] = {}
    for q in sorted(estados, key=lambda q: (nivel[q], estados.index(q))):
        por_capa.setdefault(nivel[q], []).append(q)
    # Una capa muy poblada se reparte en varias columnas para no hacer una torre.
    columnas: dict[int, list[str]] = {}
    for c in sorted(por_capa):
        grupo = por_capa[c]
        for i in range(0, len(grupo), MAX_POR_COLUMNA):
            columnas[len(columnas)] = grupo[i:i + MAX_POR_COLUMNA]
    n_columnas = max(columnas) + 1
    mas_alta = max(len(c) for c in columnas.values())

    dx = min(SEPARACION_X[1], max(SEPARACION_X[0], (ancho - 2 * MARGEN) / max(n_columnas - 1, 1)))
    dy = min(SEPARACION_Y[1], max(SEPARACION_Y[0], (alto - 2 * MARGEN) / max(mas_alta - 1, 1)))
    centro = max(alto, 2 * MARGEN + (mas_alta - 1) * dy) / 2

    posiciones = {}
    for c, grupo in columnas.items():
        for i, q in enumerate(grupo):
            posiciones[q] = (MARGEN + c * dx, centro + (i - (len(grupo) - 1) / 2) * dy)
    return posiciones


def tamaño(posiciones: dict[str, Punto], ancho: float = 0, alto: float = 0) -> tuple[float, float]:
    """Tamaño de lienzo suficiente para que quepan todos los estados con sus bucles."""
    if not posiciones:
        return ancho, alto
    return (max(ancho, max(x for x, _ in posiciones.values()) + MARGEN),
            max(alto, max(y for _, y in posiciones.values()) + MARGEN))


def _bezier2(p0: Punto, c: Punto, p1: Punto, t: float) -> Punto:
    u = 1 - t
    return (u * u * p0[0] + 2 * u * t * c[0] + t * t * p1[0],
            u * u * p0[1] + 2 * u * t * c[1] + t * t * p1[1])


def _despeje(p0: Punto, c: Punto, p1: Punto, obstaculos: list[Punto]) -> float:
    """Distancia minima entre la curva y el centro de los demas estados."""
    if not obstaculos:
        return math.inf
    return min(math.dist(_bezier2(p0, c, p1, k / 30), o) for k in range(1, 30) for o in obstaculos)


def _unitario(dx: float, dy: float) -> Punto:
    largo = math.hypot(dx, dy)
    return (1.0, 0.0) if largo < 1e-9 else (dx / largo, dy / largo)


def _bucle(arista: Arista, centro: Punto, direccion: Punto, radio: float) -> Trazo:
    x, y = centro
    ang = math.atan2(direccion[1], direccion[0])
    p0 = (x + radio * math.cos(ang - 0.5), y + radio * math.sin(ang - 0.5))
    p1 = (x + radio * math.cos(ang + 0.5), y + radio * math.sin(ang + 0.5))
    c1 = (x + 3.1 * radio * math.cos(ang - 0.7), y + 3.1 * radio * math.sin(ang - 0.7))
    c2 = (x + 3.1 * radio * math.cos(ang + 0.7), y + 3.1 * radio * math.sin(ang + 0.7))
    etiqueta = (x + 3.0 * radio * direccion[0], y + 3.0 * radio * direccion[1])
    return Trazo(arista, "bucle", (p0, c1, c2, p1), math.atan2(p1[1] - c2[1], p1[0] - c2[0]), etiqueta)


def _angulo_libre(ocupados: list[float]) -> float:
    """Entre 16 direcciones, la mas alejada de las ya ocupadas (prefiere arriba si empatan)."""
    if not ocupados:
        return -math.pi / 2
    mejor, mejor_hueco = -math.pi / 2, -1.0
    for k in range(16):
        ang = -math.pi / 2 + k * math.pi / 8
        hueco = min(abs((ang - o + math.pi) % (2 * math.pi) - math.pi) for o in ocupados)
        if hueco > mejor_hueco + 1e-9:
            mejor, mejor_hueco = ang, hueco
    return mejor


def geometria(aristas: list[Arista], posiciones: dict[str, Punto], inicial: str | None = None,
              radio: float = RADIO) -> list[Trazo]:
    """Calcula el trazo de cada arista.

    - Las aristas de ida y vuelta se curvan hacia lados opuestos.
    - Si una recta pasaria encima de otro estado, se curva cada vez mas hasta librarlo.
    - Los bucles salen por la direccion mas alejada de las demas aristas del estado.
    """
    pares = {(a.origen, a.destino) for a in aristas}
    ocupados: dict[str, list[float]] = {q: [] for q in posiciones}
    if inicial in ocupados:
        ocupados[inicial].append(math.pi)

    trazos: dict[int, Trazo] = {}
    for k, a in enumerate(aristas):
        if a.origen == a.destino or a.origen not in posiciones or a.destino not in posiciones:
            continue
        p, q = posiciones[a.origen], posiciones[a.destino]
        nx, ny = _unitario(-(q[1] - p[1]), q[0] - p[0])
        medio = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        if (a.destino, a.origen) in pares:
            alturas = [24] + list(ALTURAS)
        else:
            alturas = [0] + [h for altura in ALTURAS for h in (altura, -altura)]
        obstaculos = [c for s, c in posiciones.items() if s not in (a.origen, a.destino)]

        mejor, mejor_despeje = alturas[0], -1.0
        for h in alturas:
            control = (medio[0] + 2 * h * nx, medio[1] + 2 * h * ny)
            despeje = _despeje(p, control, q, obstaculos)
            if despeje >= radio + HOLGURA:
                mejor = h
                break
            if despeje > mejor_despeje:
                mejor, mejor_despeje = h, despeje

        control = (medio[0] + 2 * mejor * nx, medio[1] + 2 * mejor * ny)
        u0 = _unitario(control[0] - p[0], control[1] - p[1])
        u1 = _unitario(q[0] - control[0], q[1] - control[1])
        inicio = (p[0] + radio * u0[0], p[1] + radio * u0[1])
        fin = (q[0] - radio * u1[0], q[1] - radio * u1[1])
        ocupados[a.origen].append(math.atan2(u0[1], u0[0]))
        ocupados[a.destino].append(math.atan2(-u1[1], -u1[0]))
        lado = 1 if mejor >= 0 else -1
        cima = _bezier2(inicio, control, fin, 0.5)
        etiqueta = (cima[0] + lado * 11 * nx, cima[1] + lado * 11 * ny)
        trazos[k] = Trazo(a, "linea", (inicio, control, fin), math.atan2(u1[1], u1[0]), etiqueta)

    # Una curva que pasa cerca de un estado tambien ocupa esa direccion para su bucle.
    for t in trazos.values():
        for q, centro in posiciones.items():
            if q in (t.arista.origen, t.arista.destino):
                continue
            cercano = min((_bezier2(*t.puntos, k / 30) for k in range(1, 30)), key=lambda p: math.dist(p, centro))
            if math.dist(cercano, centro) < 3.2 * radio:
                ocupados[q].append(math.atan2(cercano[1] - centro[1], cercano[0] - centro[0]))

    for k, a in enumerate(aristas):
        if a.origen == a.destino and a.origen in posiciones:
            ang = _angulo_libre(ocupados[a.origen])
            trazos[k] = _bucle(a, posiciones[a.origen], (math.cos(ang), math.sin(ang)), radio)
    return [trazos[k] for k in sorted(trazos)]


def posicion_etiqueta(trazo: Trazo, renglones: int, alto_renglon: float = 13) -> Punto:
    """Aleja de la curva las etiquetas de varios renglones para que no queden encima de ella."""
    if renglones <= 1:
        return trazo.etiqueta
    if trazo.tipo == "bucle":
        p0, c1, c2, p1 = trazo.puntos
        cima = ((p0[0] + 3 * c1[0] + 3 * c2[0] + p1[0]) / 8, (p0[1] + 3 * c1[1] + 3 * c2[1] + p1[1]) / 8)
    else:
        cima = _bezier2(*trazo.puntos, 0.5)
    ux, uy = _unitario(trazo.etiqueta[0] - cima[0], trazo.etiqueta[1] - cima[1])
    extra = (renglones - 1) * alto_renglon / 2
    return (trazo.etiqueta[0] + ux * extra, trazo.etiqueta[1] + uy * extra)


def despeje_minimo(trazo: Trazo, posiciones: dict[str, Punto]) -> float:
    """Distancia minima entre una arista recta o curva y los estados que no une (para pruebas)."""
    if trazo.tipo != "linea":
        return math.inf
    obstaculos = [c for s, c in posiciones.items() if s not in (trazo.arista.origen, trazo.arista.destino)]
    return _despeje(*trazo.puntos, obstaculos)
