"""Simulacion grafica: lo que se resalta debe coincidir con el simulador."""
import re

import pytest

import conversiones as cv
import expresiones as er
import simulacion_grafica as sg
from automata import Automata

CADENAS = ["", "a", "b", "ab", "abb", "aabb", "babb", "abba", "bbbb", "abab", "aaabb", "c"]


@pytest.mark.parametrize("cadena", CADENAS)
def test_afd_resalta_el_recorrido_del_simulador(afd_pares_a, cadena):
    pasos = sg.simular(afd_pares_a, cadena)
    _, traza = afd_pares_a.simular_afd(cadena)
    esperado = [{afd_pares_a.inicial}] + [{t["siguiente"]} if t["siguiente"] else set() for t in traza]
    esperado += [set()] * (len(cadena) + 1 - len(esperado))
    assert [set(a) for a in sg.recorrido(pasos)] == esperado
    for p in pasos[1:]:
        assert len(p.transiciones) <= 1
        for o, s, d in p.transiciones:
            assert s == p.simbolo and d in afd_pares_a.destinos(o, s)


@pytest.mark.parametrize("cadena", CADENAS)
def test_afn_lambda_resalta_los_conjuntos_activos(afn_termina_ab, cadena):
    pasos = sg.simular(afn_termina_ab, cadena)
    _, pasos_cv = cv.simular_afn(afn_termina_ab, cadena)
    assert sg.recorrido(pasos) == [p["despues"] for p in pasos_cv]
    for p in pasos:
        for o, s, d in p.transiciones:
            assert d in afn_termina_ab.destinos(o, s)


@pytest.mark.parametrize("cadena", CADENAS)
def test_pasos_leido_y_restante(afn_termina_ab, cadena):
    pasos = sg.simular(afn_termina_ab, cadena)
    assert len(pasos) == len(cadena) + 1
    for i, p in enumerate(pasos):
        assert p.indice == i and p.leido + p.restante == cadena and p.leido == cadena[:i]


@pytest.mark.parametrize("expresion", ["(a + b)*abb", "a*b* + (ab)*", "(a + λ)(b + ∅)*",
                                       "(aa + bb + (ab + ba)(aa + bb)*(ab + ba))*"])
def test_resultado_final_igual_en_todas_las_etapas(expresion):
    patron = re.compile(er.a_python(er.analizar(expresion)))
    etapas = sg.etapas_de_expresion(expresion)
    for w in cv.todas_las_cadenas("ab", 6):
        esperado = patron.fullmatch(w) is not None
        for nombre, a in etapas:
            assert sg.aceptada(a, sg.simular(a, w)) == esperado == a.acepta(w), (nombre, w)


@pytest.mark.parametrize("cadena", CADENAS)
def test_resultado_final_igual_a_las_conversiones(afn_lambda_anexo, cadena):
    etapas = sg.etapas_de_automata(afn_lambda_anexo)
    assert [n for n, _ in etapas][0].startswith("Original")
    esperado = afn_lambda_anexo.acepta(cadena)
    for _, a in etapas:
        assert sg.aceptada(a, sg.simular(a, cadena)) == esperado


def test_etapas_de_un_afd_solo_agregan_el_minimo(afd_pares_a):
    nombres = [n for n, _ in sg.etapas_de_automata(afd_pares_a)]
    assert nombres == ["Original (AFD)", "AFD mínimo"]


def test_simbolo_fuera_del_alfabeto_deja_sin_estados_activos():
    a = Automata(["p"], ["a"], "p", {"p"}, {("p", "a"): {"p"}})
    pasos = sg.simular(a, "aca")
    assert pasos[2].activos == frozenset() and not sg.aceptada(a, pasos)
