"""Posiciones de los estados y geometria de las aristas."""
import math
import random

import pytest

import disposicion as D
import simulacion_grafica as sg
import validadores as V
from automata import Automata
from conversiones import sin_trampa

EXPRESIONES = ["(a + b)*abb", "a*b* + (ab)*", "(0 + 1(01*0)*1)*", "(a + λ)(b + ∅)*",
               "(aa + bb + (ab + ba)(aa + bb)*(ab + ba))*"]


def automatas_de_prueba():
    casos = []
    for expr in EXPRESIONES:
        for nombre, a in sg.etapas_de_expresion(expr):
            casos.append((f"{expr} · {nombre}", a))
    for clave, v in V.VALIDADORES.items():
        casos.append((f"validador {clave}", sin_trampa(v.automata().minimo)))
    rng = random.Random(5)
    for k in range(20):
        n = rng.randint(1, 12)
        estados = [f"q{i}" for i in range(n)]
        a = Automata(estados, ["a", "b"], "q0", {rng.choice(estados)})
        for q in estados:
            for s in "ab":
                a.agregar_transicion(q, s, rng.choice(estados))
            if rng.random() < 0.3:
                a.agregar_transicion(q, "", rng.choice(estados))
        casos.append((f"aleatorio {k}", a))
    return casos


CASOS = automatas_de_prueba()
IDS = [n for n, _ in CASOS]


def disponer(a):
    aristas = D.agrupar_aristas(a)
    return aristas, D.posiciones_iniciales(list(a.estados), a.inicial, aristas)


@pytest.mark.parametrize("nombre, a", CASOS, ids=IDS)
def test_posiciones_unicas_y_separadas(nombre, a):
    _, pos = disponer(a)
    assert set(pos) == set(a.estados)
    puntos = list(pos.values())
    assert len(set(puntos)) == len(puntos)
    for i, p in enumerate(puntos):
        for q in puntos[i + 1:]:
            assert math.dist(p, q) >= 2 * D.RADIO + 20


@pytest.mark.parametrize("nombre, a", CASOS, ids=IDS)
def test_posiciones_dentro_del_lienzo(nombre, a):
    _, pos = disponer(a)
    ancho, alto = D.tamaño(pos, 760, 460)
    for x, y in pos.values():
        assert D.RADIO <= x <= ancho - D.RADIO and D.RADIO <= y <= alto - D.RADIO


# En autómatas muy densos no siempre existe un trazo que libre todos los estados;
# para esos casos la interfaz permite reubicarlos arrastrándolos.
MEDIANOS = [c for c in CASOS if len(D.agrupar_aristas(c[1])) <= 3 * len(c[1].estados)]


@pytest.mark.parametrize("nombre, a", MEDIANOS, ids=[n for n, _ in MEDIANOS])
def test_aristas_no_atraviesan_estados(nombre, a):
    aristas, pos = disponer(a)
    for t in D.geometria(aristas, pos, a.inicial):
        assert D.despeje_minimo(t, pos) >= D.RADIO, t.arista


def test_ida_y_vuelta_se_curvan_a_lados_opuestos():
    a = Automata(["p", "q"], ["a", "b"], "p", {"q"}, {("p", "a"): {"q"}, ("q", "b"): {"p"}})
    aristas, pos = disponer(a)
    ida, vuelta = D.geometria(aristas, pos, a.inicial)
    assert ida.tipo == vuelta.tipo == "linea"
    assert ida.puntos[1] != vuelta.puntos[1]
    assert math.dist(ida.etiqueta, vuelta.etiqueta) > 20


def test_bucle_y_una_arista_por_pareja():
    a = Automata(["p", "q"], ["a", "b"], "p", {"q"},
                 {("p", "a"): {"p", "q"}, ("p", "b"): {"q"}, ("q", "a"): {"q"}})
    aristas, pos = disponer(a)
    por_par = {(x.origen, x.destino): x for x in aristas}
    assert por_par[("p", "q")].etiqueta == "a,b"
    tipos = {(t.arista.origen, t.arista.destino): t.tipo for t in D.geometria(aristas, pos, a.inicial)}
    assert tipos[("p", "p")] == tipos[("q", "q")] == "bucle"


def test_posiciones_reubicadas_se_respetan():
    a = Automata(["p", "q"], ["a"], "p", {"q"}, {("p", "a"): {"q"}})
    aristas, pos = disponer(a)
    pos["q"] = (500.0, 300.0)
    t = D.geometria(aristas, pos, a.inicial)[0]
    assert math.dist(t.puntos[-1], pos["q"]) == pytest.approx(D.RADIO)


def test_bucle_del_inicial_no_tapa_la_flecha_de_inicio():
    _, a = sg.etapas_de_expresion("(a + b)*abb")[-1]
    aristas, pos = disponer(a)
    for t in D.geometria(aristas, pos, a.inicial):
        if t.tipo == "bucle" and t.arista.origen == a.inicial:
            x, y = pos[a.inicial]
            angulo = math.atan2(t.etiqueta[1] - y, t.etiqueta[0] - x)
            assert abs(abs(angulo) - math.pi) > 0.5
