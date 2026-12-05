"""Modelo del automata de pila: operaciones de pila, definicion y archivos."""
from pathlib import Path

import pytest

import automata_pila as ap_
from automata_pila import AutomataPila, ErrorPila, TransicionPila, aplicar_pila, desde_texto
from disposicion import aristas_en_renglones, geometria, posicion_etiqueta, posiciones_iniciales

RAIZ = Path(__file__).resolve().parent.parent
AUTOMATAS = RAIZ / "automatas" / "practica6"


@pytest.mark.parametrize("pila, saca, mete, esperado", [
    (("Z",), "Z", "YZ", ("Z", "Y")),
    (("Z", "Y"), "Y", "YY", ("Z", "Y", "Y")),
    (("Z", "Y"), "Y", "", ("Z",)),
    (("Z",), "", "a", ("Z", "a")),
    (("Z",), "", "", ("Z",)),
    (("Z",), "Z", "", ()),
    (("Z",), "Z", "ABZ", ("Z", "B", "A")),
    (("Z", "B", "A"), "AB", "C", ("Z", "C")),
])
def test_aplicar_pila_sigue_la_convencion_de_jflap(pila, saca, mete, esperado):
    assert aplicar_pila(pila, saca, mete) == esperado


@pytest.mark.parametrize("pila, saca", [(("Z",), "Y"), ((), "Z"), (("Z", "A"), "AA"), (("A", "Z"), "A")])
def test_aplicar_pila_rechaza_si_el_tope_no_coincide(pila, saca):
    assert aplicar_pila(pila, saca, "X") is None


def test_definicion_por_texto_acepta_sinonimos_de_lambda():
    ap = desde_texto("", "p", "f", "p, λ, Z, Z, f\np, ε, , eps, p\n# comentario\np, a, lambda, A, p")
    assert ap.estados == ["p", "f"]
    assert [(t.lee, t.saca, t.mete) for t in ap.transiciones] == [("", "Z", "Z"), ("", "", ""), ("a", "", "A")]
    assert ap.tiene_lambda()


@pytest.mark.parametrize("estados, inicial, finales, transiciones, simbolo, mensaje", [
    ("p", "p", "", "p, a, Z", "Z", "5 campos"),
    ("p", "x", "", "", "Z", "inicial"),
    ("p", "p", "f", "", "Z", "final"),
    ("p", "p", "", "p, a, Z, Z, q", "Z", "no esta definido"),
    ("p", "p", "", "", "ZZ", "un solo caracter"),
])
def test_definicion_invalida(estados, inicial, finales, transiciones, simbolo, mensaje):
    with pytest.raises(ErrorPila, match=mensaje):
        desde_texto(estados, inicial, finales, transiciones, simbolo)


def test_texto_ida_y_vuelta(anbn):
    campos = ap_.a_texto(anbn)
    otra = desde_texto(campos["estados"], campos["inicial"], campos["finales"], campos["transiciones"],
                       campos["simbolo_inicial"], campos["criterio"])
    assert otra.transiciones == anbn.transiciones and otra.finales == anbn.finales


@pytest.mark.parametrize("archivo", sorted(p.name for p in AUTOMATAS.glob("*.jff")))
def test_jff_ida_y_vuelta(archivo):
    ap = ap_.leer_archivo(AUTOMATAS / archivo)
    otra = ap_.leer_jff_texto(ap_.escribir_jff_texto(ap), criterio=ap.criterio)
    assert (otra.estados, otra.inicial, otra.finales, otra.transiciones) == \
           (ap.estados, ap.inicial, ap.finales, ap.transiciones)


def test_jff_sin_estados_finales_se_lee_por_pila_vacia():
    ap = ap_.leer_archivo(AUTOMATAS / "balanceadas.jff")
    assert ap.criterio == "vacia" and ap.simbolo_inicial == "Z"


def test_jff_de_automata_finito_no_es_de_pila():
    with pytest.raises(ErrorPila, match="type=fa"):
        ap_.leer_jff_texto("<structure><type>fa</type><automaton/></structure>")


def test_jff_exige_z_como_simbolo_inicial(anexo):
    with pytest.raises(ErrorPila, match="Z"):
        ap_.escribir_jff_texto(anexo)


def test_json_ida_y_vuelta(anexo):
    otra = ap_.leer_json_texto(ap_.escribir_json_texto(anexo))
    assert otra.transiciones == anexo.transiciones and otra.simbolo_inicial == "X"


def test_archivos_de_pila_se_distinguen_de_los_finitos():
    assert all(ap_.es_archivo_pila(p) for p in AUTOMATAS.iterdir())
    assert not any(ap_.es_archivo_pila(p) for p in (RAIZ / "automatas" / "practica3").rglob("*.jff"))


def test_leer_casos():
    criterio, casos = ap_.leer_casos("# x · criterio: pila vacia\nλ  acepta\nab   rechaza\nbasura\n")
    assert criterio == "vacia" and casos == [("", True), ("ab", False)]


def test_determinismo(anbn, palindromos, balanceadas):
    assert anbn.es_determinista()
    assert not palindromos.es_determinista()
    # a,Z;AZ y λ,Z;λ se pueden aplicar a la misma configuracion
    assert not balanceadas.es_determinista()


def test_tupla_describe_el_automata(anbn):
    texto = anbn.tupla()
    assert "Σ = {a, b}" in texto and "Γ = {Y, Z}" in texto and "F = {q2}" in texto and "estado final" in texto


def test_etiqueta_de_transicion():
    assert TransicionPila("p", "", "Z", "", "q").etiqueta == "λ, Z ; λ"


def test_aristas_de_pila_agrupan_en_renglones(anbn):
    aristas = aristas_en_renglones([(t.origen, t.etiqueta, t.destino) for t in anbn.transiciones])
    bucle = next(a for a in aristas if a.origen == a.destino == "q0")
    assert bucle.etiqueta == "a, Z ; YZ\na, Y ; YY"
    assert len(aristas) == 4


def test_etiquetas_de_varios_renglones_se_alejan_de_la_curva(palindromos):
    aristas = aristas_en_renglones([(t.origen, t.etiqueta, t.destino) for t in palindromos.transiciones])
    pos = posiciones_iniciales(palindromos.estados, palindromos.inicial, aristas)
    for t in geometria(aristas, pos, palindromos.inicial):
        assert posicion_etiqueta(t, 1) == t.etiqueta
        if t.tipo == "bucle":
            x0, y0 = pos[t.arista.origen]
            cerca, lejos = t.etiqueta, posicion_etiqueta(t, 3)
            assert (lejos[0] - x0) ** 2 + (lejos[1] - y0) ** 2 > (cerca[0] - x0) ** 2 + (cerca[1] - y0) ** 2


def test_estados_repetidos_se_eliminan():
    ap = AutomataPila(["p", "p", "q"], "p", set(), [])
    assert ap.estados == ["p", "q"]


def test_bucle_evita_las_curvas_que_pasan_cerca(anexo):
    # La curva 2 -> 0 pasa por arriba de 1, asi que el bucle de 1 debe ir hacia abajo.
    aristas = aristas_en_renglones([(t.origen, t.etiqueta, t.destino) for t in anexo.transiciones])
    pos = posiciones_iniciales(anexo.estados, anexo.inicial, aristas)
    trazos = geometria(aristas, pos, anexo.inicial)
    curva = next(t for t in trazos if (t.arista.origen, t.arista.destino) == ("2", "0"))
    bucle = next(t for t in trazos if t.arista.origen == t.arista.destino == "1")
    arriba = curva.puntos[1][1] < pos["1"][1]
    assert (bucle.etiqueta[1] > pos["1"][1]) == arriba
