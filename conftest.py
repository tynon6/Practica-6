"""Automatas de uso comun en varias pruebas."""
from pathlib import Path

import pytest

import automata_pila as ap_
from automata import Automata

PILA = Path(__file__).resolve().parent.parent / "automatas" / "practica6"


@pytest.fixture
def afd_pares_a():
    """AFD sobre {a,b}: numero par de a."""
    return Automata(["p", "i"], ["a", "b"], "p", {"p"},
                    {("p", "a"): {"i"}, ("p", "b"): {"p"}, ("i", "a"): {"p"}, ("i", "b"): {"i"}})


@pytest.fixture
def afn_lambda_anexo():
    """AFND-lambda de dos estados que solo acepta "bb" gracias a la transicion lambda."""
    return Automata(["q0", "q1"], ["a", "b"], "q0", {"q1"},
                    {("q0", "a"): {"q1"}, ("q0", "b"): {"q0"}, ("q0", ""): {"q1"}})


@pytest.fixture
def afn_termina_ab():
    """AFN-lambda: (a+b)*ab, con una transicion lambda superflua."""
    a = Automata(["0", "1", "2", "3"], ["a", "b"], "0", {"3"})
    for o, s, d in [("0", "a", "0"), ("0", "b", "0"), ("0", "", "1"),
                    ("1", "a", "2"), ("2", "b", "3")]:
        a.agregar_transicion(o, s, d)
    return a


@pytest.fixture
def anbn():
    """Automata de pila del anexo con Z como fondo: a^n b^n, n >= 1, por estado final."""
    return ap_.leer_archivo(PILA / "anbn.jff")


@pytest.fixture
def palindromos():
    """No determinista: palindromos de longitud par sobre {a,b}, por estado final."""
    return ap_.leer_archivo(PILA / "palindromos-par.jff")


@pytest.fixture
def balanceadas():
    """Cadenas balanceadas (a abre, b cierra), por pila vacia."""
    return ap_.leer_archivo(PILA / "balanceadas.jff")


@pytest.fixture
def anexo():
    """Automata del anexo 2 tal como aparece en el enunciado (fondo X, regreso 2 -> 0)."""
    return ap_.leer_archivo(PILA / "anexo.json")
