"""Simulacion de automatas de pila por configuraciones.

No depende de Flet. Una configuracion es (estado, posicion en la cadena, pila).
La busqueda es en anchura: cada nivel aplica una transicion a todas las
configuraciones del nivel anterior, asi que tambien sirve para los no
deterministas. Las transiciones lambda no avanzan la posicion.
"""

from __future__ import annotations

from dataclasses import dataclass

from automata import LAMBDA_VISIBLE
from automata_pila import AutomataPila, TransicionPila, aplicar_pila, ver

MAX_NIVELES = 400
MAX_CONFIGURACIONES = 20000


@dataclass(frozen=True)
class Configuracion:
    estado: str
    posicion: int
    pila: tuple[str, ...]

    @property
    def tope(self) -> str | None:
        return self.pila[-1] if self.pila else None

    @property
    def texto_pila(self) -> str:
        return "".join(self.pila) or LAMBDA_VISIBLE

    def pendiente(self, cadena: str) -> str:
        return cadena[self.posicion:] or LAMBDA_VISIBLE


@dataclass(frozen=True)
class Movimiento:
    antes: Configuracion
    transicion: TransicionPila
    despues: Configuracion


@dataclass(frozen=True)
class PasoPila:
    indice: int
    configuraciones: tuple[Configuracion, ...]
    movimientos: tuple[Movimiento, ...]
    aceptadas: tuple[Configuracion, ...]

    @property
    def activos(self) -> frozenset[str]:
        return frozenset(c.estado for c in self.configuraciones)

    @property
    def transiciones(self) -> frozenset[TransicionPila]:
        return frozenset(m.transicion for m in self.movimientos)

    @property
    def aristas(self) -> frozenset[tuple[str, str]]:
        return frozenset((t.origen, t.destino) for t in self.transiciones)


@dataclass
class ResultadoPila:
    cadena: str
    aceptada: bool
    niveles: list[PasoPila]
    camino: list[Movimiento]
    inicio: Configuracion
    final: Configuracion
    limite: str | None
    explorados: int

    def recorrido(self) -> list[PasoPila]:
        """Un paso por transicion a lo largo del camino aceptado (o del que llego mas lejos)."""
        pasos = [PasoPila(0, (self.inicio,), (), ())]
        for k, m in enumerate(self.camino, start=1):
            pasos.append(PasoPila(k, (m.despues,), (m,), ()))
        if self.aceptada:
            ultimo = pasos[-1]
            pasos[-1] = PasoPila(ultimo.indice, ultimo.configuraciones, ultimo.movimientos, (self.final,))
        return pasos


def siguientes(ap: AutomataPila, cadena: str, c: Configuracion) -> list[Movimiento]:
    movimientos = []
    for t in ap.desde(c.estado):
        if not cadena.startswith(t.lee, c.posicion):
            continue
        pila = aplicar_pila(c.pila, t.saca, t.mete)
        if pila is not None:
            movimientos.append(Movimiento(c, t, Configuracion(t.destino, c.posicion + len(t.lee), pila)))
    return movimientos


def acepta(ap: AutomataPila, cadena: str, c: Configuracion) -> bool:
    if c.posicion != len(cadena):
        return False
    return c.estado in ap.finales if ap.criterio == "final" else not c.pila


def simular(ap: AutomataPila, cadena: str, max_niveles: int = MAX_NIVELES,
            max_configuraciones: int = MAX_CONFIGURACIONES, max_pila: int | None = None) -> ResultadoPila:
    """Explora las configuraciones por niveles hasta hallar una que acepte o agotar las opciones.

    Una configuracion ya vista no se vuelve a explorar, asi que los ciclos lambda terminan.
    max_pila evita que un ciclo lambda que solo apila crezca sin fin.
    """
    max_pila = max_pila if max_pila is not None else 2 * len(cadena) + 20
    inicio = Configuracion(ap.inicial, 0, (ap.simbolo_inicial,))
    padre: dict[Configuracion, Movimiento | None] = {inicio: None}
    profundidad = {inicio: 0}
    nivel = [inicio]
    aceptadas = tuple(c for c in nivel if acepta(ap, cadena, c))
    niveles = [PasoPila(0, (inicio,), (), aceptadas)]
    limite = None

    while nivel and not aceptadas:
        if len(niveles) > max_niveles:
            limite = f"se alcanzo el maximo de {max_niveles} pasos"
            break
        nuevos, movimientos = [], []
        for c in nivel:
            for m in siguientes(ap, cadena, c):
                d = m.despues
                if len(d.pila) > max_pila:
                    limite = f"se descartaron configuraciones con mas de {max_pila} simbolos en la pila"
                    continue
                if d in padre:
                    continue
                padre[d], profundidad[d] = m, len(niveles)
                nuevos.append(d)
                movimientos.append(m)
        if not nuevos:
            break
        nivel = nuevos
        aceptadas = tuple(c for c in nivel if acepta(ap, cadena, c))
        niveles.append(PasoPila(len(niveles), tuple(nuevos), tuple(movimientos), aceptadas))
        if len(padre) > max_configuraciones:
            limite = f"se alcanzo el maximo de {max_configuraciones} configuraciones"
            break

    if aceptadas:
        final = aceptadas[0]
    else:
        final = max(padre, key=lambda c: (c.posicion, profundidad[c]))
    camino = []
    c = final
    while padre[c] is not None:
        camino.append(padre[c])
        c = padre[c].antes
    camino.reverse()
    return ResultadoPila(cadena, bool(aceptadas), niveles, camino, inicio, final,
                         None if aceptadas else limite, len(padre))


def describir(t: TransicionPila) -> str:
    """Efecto de una transicion en palabras, como en la tabla del anexo."""
    if t.saca == t.mete:
        efecto = "sin modificar la pila"
    elif t.mete.endswith(t.saca):
        efecto = f"se apila {t.mete[:len(t.mete) - len(t.saca)]}"
    elif not t.mete:
        efecto = f"se desapila {t.saca}"
    else:
        efecto = f"se cambia {t.saca} por {t.mete}"
    return f"{efecto} al leer {t.lee}" if t.lee else f"transicion λ, {efecto}"


def tabla(resultado: ResultadoPila) -> list[list[str]]:
    """Renglones (estado, entrada pendiente, pila, operacion) del recorrido; el tope va a la derecha."""
    cadena = resultado.cadena
    filas = [[resultado.inicio.estado, resultado.inicio.pendiente(cadena), resultado.inicio.texto_pila,
              "configuracion inicial"]]
    for m in resultado.camino:
        d = m.despues
        filas.append([d.estado, d.pendiente(cadena), d.texto_pila,
                      f"{ver(m.transicion.lee)}, {ver(m.transicion.saca)} ; {ver(m.transicion.mete)} · "
                      f"{describir(m.transicion)}"])
    return filas


def veredicto(resultado: ResultadoPila) -> str:
    if resultado.aceptada:
        return "La cadena se ACEPTA"
    if resultado.limite:
        return f"La cadena se RECHAZA dentro de los limites de busqueda ({resultado.limite})"
    return "La cadena se RECHAZA"
