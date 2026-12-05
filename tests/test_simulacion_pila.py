"""Simulacion de automatas de pila: transiciones lambda, no determinismo y aceptacion."""
from itertools import product
from pathlib import Path

import pytest

import automata_pila as ap_
import simulacion_pila as sp
from automata_pila import desde_texto

RAIZ = Path(__file__).resolve().parent.parent
CASOS = RAIZ / "casos" / "practica6"
AUTOMATAS = RAIZ / "automatas" / "practica6"


def es_anbn(w: str) -> bool:
    k = len(w) // 2
    return k >= 1 and w == "a" * k + "b" * k


def es_palindromo_par(w: str) -> bool:
    return len(w) % 2 == 0 and w == w[::-1]


def es_balanceada(w: str) -> bool:
    nivel = 0
    for c in w:
        nivel += 1 if c == "a" else -1
        if nivel < 0:
            return False
    return nivel == 0


TODAS = ["".join(t) for n in range(9) for t in product("ab", repeat=n)]


def test_anexo_reproduce_la_tabla_del_enunciado(anexo):
    filas = sp.tabla(sp.simular(anexo, "aabb"))
    assert [f[:3] for f in filas] == [
        ["0", "aabb", "X"], ["0", "abb", "XY"], ["0", "bb", "XYY"],
        ["1", "b", "XY"], ["1", "λ", "X"], ["2", "λ", "X"]]
    assert "se apila Y al leer a" in filas[1][3]
    assert "se desapila Y al leer b" in filas[3][3]
    assert "transicion λ, sin modificar la pila" in filas[5][3]


def test_anexo_con_regreso_a_0_acepta_concatenaciones(anexo, anbn):
    # La transicion 2 -> 0 del diagrama del anexo permite repetir a^n b^n.
    assert sp.simular(anexo, "abaabb").aceptada
    assert not sp.simular(anbn, "abaabb").aceptada


@pytest.mark.parametrize("nombre, oraculo", [
    ("anbn", es_anbn), ("palindromos-par", es_palindromo_par), ("balanceadas", es_balanceada)])
def test_coincide_con_el_lenguaje_hasta_longitud_8(nombre, oraculo):
    ap = ap_.leer_archivo(AUTOMATAS / f"{nombre}.jff")
    for w in TODAS:
        assert sp.simular(ap, w).aceptada == oraculo(w), w


def _casos():
    for ruta in sorted(CASOS.glob("*.txt")):
        criterio, casos = ap_.leer_casos(ruta.read_text(encoding="utf-8"))
        for w, esperado in casos:
            yield pytest.param(ruta.stem, criterio, w, esperado, id=f"{ruta.stem}-{w or 'λ'}")


@pytest.mark.parametrize("nombre, criterio, cadena, esperado", list(_casos()))
def test_coincide_con_los_casos_de_jflap(nombre, criterio, cadena, esperado):
    ap = ap_.leer_archivo(AUTOMATAS / f"{nombre}.jff", criterio)
    assert sp.simular(ap, cadena).aceptada == esperado


@pytest.mark.parametrize("cadena", ["", "ab", "abba", "aba", "abab", "bbaabb", "abbbba", "aab"])
def test_el_camino_es_una_sucesion_valida_de_movimientos(palindromos, cadena):
    r = sp.simular(palindromos, cadena)
    actual = r.inicio
    for m in r.camino:
        assert m.antes == actual
        assert m in sp.siguientes(palindromos, cadena, actual)
        actual = m.despues
    assert actual == r.final
    assert sp.acepta(palindromos, cadena, r.final) == r.aceptada


def test_transicion_lambda_no_consume_entrada(palindromos):
    r = sp.simular(palindromos, "abba")
    lambdas = [m for m in r.camino if m.transicion.lee == ""]
    assert lambdas
    assert all(m.despues.posicion == m.antes.posicion for m in lambdas)
    assert all(m.despues.posicion == m.antes.posicion + 1 for m in r.camino if m.transicion.lee)


def test_no_determinismo_explora_varias_configuraciones(palindromos):
    r = sp.simular(palindromos, "abba")
    assert max(len(p.configuraciones) for p in r.niveles) > 1
    assert r.aceptada and r.niveles[-1].aceptadas


def test_configuraciones_no_se_repiten(palindromos):
    r = sp.simular(palindromos, "aabbaa")
    vistas = [c for p in r.niveles for c in p.configuraciones]
    assert len(vistas) == len(set(vistas)) == r.explorados


def test_niveles_resaltan_las_transiciones_usadas(palindromos):
    for p in sp.simular(palindromos, "abba").niveles[1:]:
        assert {m.despues for m in p.movimientos} == set(p.configuraciones)
        assert p.aristas == {(m.transicion.origen, m.transicion.destino) for m in p.movimientos}
        assert p.activos == {c.estado for c in p.configuraciones}


def test_recorrido_avanza_una_transicion_por_paso(anbn):
    r = sp.simular(anbn, "aaabbb")
    pasos = r.recorrido()
    assert len(pasos) == len(r.camino) + 1 == 8
    assert pasos[0].configuraciones == (r.inicio,) and not pasos[0].movimientos
    for anterior, paso in zip(pasos, pasos[1:]):
        (m,) = paso.movimientos
        assert m.antes == anterior.configuraciones[0] and paso.configuraciones == (m.despues,)
    assert pasos[-1].aceptadas and not any(p.aceptadas for p in pasos[:-1])


def test_rechazo_muestra_el_camino_que_llego_mas_lejos(anbn):
    r = sp.simular(anbn, "aabbb")
    assert not r.aceptada
    assert r.final.posicion == 4 and r.final.pila == ("Z",)
    assert sp.veredicto(r) == "La cadena se RECHAZA"


def test_criterio_de_aceptacion_cambia_el_lenguaje(balanceadas, anbn):
    por_final = balanceadas.con_criterio("final")
    assert not any(sp.simular(por_final, w).aceptada for w in ["", "ab", "aabb"])
    por_vacia = anbn.con_criterio("vacia")
    assert not any(sp.simular(por_vacia, w).aceptada for w in ["ab", "aabb"])


def test_aceptacion_exige_consumir_toda_la_cadena(balanceadas):
    # Con "abb" la pila se vacia despues de "ab", pero queda una b sin leer.
    r = sp.simular(balanceadas, "abb")
    assert not r.aceptada
    assert any(not c.pila for p in r.niveles for c in p.configuraciones)


def test_ciclo_lambda_sin_cambios_termina():
    ap = desde_texto("p, f", "p", "f", "p, λ, λ, λ, p\np, a, Z, Z, f")
    assert sp.simular(ap, "a").aceptada
    assert not sp.simular(ap, "aa").aceptada


def test_ciclo_lambda_que_apila_sin_fin_se_corta():
    ap = desde_texto("p, f", "p", "f", "p, λ, λ, A, p\np, b, A, λ, f")
    r = sp.simular(ap, "bb")
    assert not r.aceptada
    assert r.limite and "pila" in r.limite
    assert "limites" in sp.veredicto(r)


def test_limite_de_configuraciones():
    ap = desde_texto("p", "p", "", "p, λ, λ, A, p\np, λ, λ, B, p")
    r = sp.simular(ap, "a", max_configuraciones=50)
    assert not r.aceptada and "configuraciones" in r.limite


def test_cadena_vacia(palindromos, balanceadas, anbn):
    assert sp.simular(palindromos, "").aceptada
    assert sp.simular(balanceadas, "").aceptada
    assert not sp.simular(anbn, "").aceptada


def test_simbolo_fuera_del_alfabeto_se_rechaza(anbn):
    assert not sp.simular(anbn, "acb").aceptada


def test_configuracion_muestra_pila_y_entrada():
    c = sp.Configuracion("q", 2, ("Z", "Y"))
    assert c.tope == "Y" and c.texto_pila == "ZY" and c.pendiente("aabb") == "bb"
    vacia = sp.Configuracion("q", 4, ())
    assert vacia.tope is None and vacia.texto_pila == "λ" and vacia.pendiente("aabb") == "λ"


@pytest.mark.parametrize("lee, saca, mete, texto", [
    ("a", "Z", "YZ", "se apila Y al leer a"),
    ("b", "Y", "", "se desapila Y al leer b"),
    ("", "Z", "Z", "transicion λ, sin modificar la pila"),
    ("a", "", "a", "se apila a al leer a"),
    ("a", "A", "B", "se cambia A por B al leer a"),
])
def test_describir(lee, saca, mete, texto):
    assert sp.describir(ap_.TransicionPila("p", lee, saca, mete, "q")) == texto
