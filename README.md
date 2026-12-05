**[English version ↓](#english-version)**

# Práctica 6

## Datos generales

- **Unidad de Aprendizaje:** Teoría de la Computación
- **Carrera:** Ingeniería en Sistemas Computacionales
- **Profesor:** Gabriel Hurtado Aviles
- **Fecha de entrega:** la indicada en Classroom

## Nombres de los integrantes del equipo

- Iker Gael Cruz Vargas
- Maria Fernanda Santos Fuentes
- Perla Santos Martinez
-

---

## Contenido de la práctica

**Implementación de autómatas de pila en JFLAP y simulación en el software interactivo.**

| Ejercicio | Documento | Archivos |
|---|---|---|
| 1. Autómatas de pila en JFLAP | [docs/practica6/01-automatas-de-pila-jflap.md](docs/practica6/01-automatas-de-pila-jflap.md) | [`automatas/practica6/`](automatas/practica6/): `anbn.jff`, `palindromos-par.jff`, `balanceadas.jff`, `anexo.json` · listas de cadenas en [`casos/practica6/`](casos/practica6/) |
| 2. Simulación de autómatas de pila en el software | [docs/practica6/02-simulacion-pila.md](docs/practica6/02-simulacion-pila.md) | `src/automata_pila.py`, `src/simulacion_pila.py`, `src/dibujo.py`, `src/app.py` |
| Puntaje adicional: aplicación Android | [docs/practica6/03-android.md](docs/practica6/03-android.md) | `main.py`, `pyproject.toml` |

### Índice de evidencias

| Evidencia | Ubicación |
|---|---|
| Diseño de cada autómata, pruebas y recorridos paso a paso de una cadena aceptada y una rechazada | [Ejercicio 1](docs/practica6/01-automatas-de-pila-jflap.md) |
| Capturas de JFLAP (diseño, Multiple Run y Step by State) | [`evidencias/practica6/jflap/`](evidencias/practica6/jflap/) |
| Capturas del simulador: definición, paso a paso, aceptación, rechazo, no determinismo, pila vacía, anexo y arrastre de estados | [`evidencias/practica6/`](evidencias/practica6/) · descritas en el [Ejercicio 2](docs/practica6/02-simulacion-pila.md#capturas-del-software-en-funcionamiento) |
| Comparación entre el software y los resultados de JFLAP | [Pruebas del Ejercicio 2](docs/practica6/02-simulacion-pila.md#23-pruebas-automatizadas) y pestaña **Actions** del repositorio |
| Aplicación en Android | [`evidencias/practica6/android/`](evidencias/practica6/android/) · [Puntaje adicional](docs/practica6/03-android.md) |

Herramientas de apoyo:

- [`scripts/pila.py`](scripts/pila.py): prueba la lista de cadenas de un autómata con el simulador y
  genera en Markdown su definición y los recorridos paso a paso.
- [DOCKER.md](DOCKER.md): guía completa para ejecutar el software y las pruebas con Docker.

Prácticas anteriores: [docs/practica5/](docs/practica5/) · [docs/practica4/](docs/practica4/).

---

## Cómo usar el software

### Requisitos

- Python 3.11, 3.12 o 3.13, **o** Docker Desktop.
- Git, o descargar el repositorio desde **Code → Download ZIP**.

### Opción 1. En tu computadora

Windows (PowerShell), desde la carpeta del repositorio:

```powershell
py -3.12 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install "flet[all]==0.86.5"
python src\app.py
```

Linux o macOS:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install "flet[all]==0.86.5"
python src/app.py
```

`flet[all]` agrega el componente de escritorio y abre la aplicación en una ventana. Para abrirla en el
navegador, en PowerShell ejecuta `$env:FLET_FORCE_WEB_SERVER="true"` (en Linux:
`export FLET_FORCE_WEB_SERVER=true`) antes de `python src/app.py` y abre <http://localhost:8550>.

### Opción 2. Con Docker

Desde la carpeta `entorno/`:

```bash
docker compose build
docker compose up py312
```

Abre <http://localhost:8550>. Los detalles, los requisitos y la solución de problemas están en
[DOCKER.md](DOCKER.md).

### Opción 3. Desde GitHub, sin instalar nada

En la página del repositorio: **Code → Codespaces → Create codespace on main**. Al terminar de preparar
el entorno, ejecuta `python src/app.py` en la terminal y abre el puerto 8550 cuando aparezca el aviso.

### Cargar autómatas

El software no abre un diálogo para elegir archivos de tu computadora, porque también funciona en el
navegador y en contenedores. Para usar un archivo tuyo, cópialo a `automatas/` y pulsa **↻** junto a
la lista de archivos de la sección. Las secciones de autómatas finitos solo muestran autómatas
finitos, y la sección **Pila** solo muestra autómatas de pila (`.jff` de tipo *pda* o `.json` de pila).

Todo lo que exporta el software se guarda en `salidas/`.

### Funciones nuevas: sección Pila

1. En la barra lateral, abre **Pila**. Se carga `anbn.jff` como ejemplo.
2. Para usar otro autómata, elígelo en la lista y pulsa **Cargar**, o abre **Definir o editar el
   autómata** y escribe:
   - estados, estado inicial, estados finales y símbolo inicial de pila;
   - una transición por renglón con el formato `origen, lee, saca, mete, destino`, por ejemplo
     `q0, a, Z, YZ, q0`. Usa `λ` o deja el campo vacío para leer, sacar o meter nada. En *saca* y
     *mete* el primer símbolo es el tope, como en JFLAP.

   Luego pulsa **Aplicar definición**. **Guardar .jff y .json** lo guarda en `salidas/pila/`.
3. Elige el **criterio de aceptación**: estado final o pila vacía.
4. **Arrastra** cualquier estado para reubicarlo. **Reacomodar estados** regresa a la posición
   calculada.
5. Escribe una cadena, elige el modo de **Avance** y pulsa **Iniciar**:
   - **Recorrido: una transición por paso**: sigue el recorrido que acepta o, si la cadena se rechaza,
     el que llegó más lejos.
   - **Todas las configuraciones por paso**: muestra a la vez todas las configuraciones del autómata no
     determinista.
6. Avanza o retrocede con **◀ ▶**, o salta al inicio o al final con **|◀ ▶|**. En cada paso se resaltan
   el estado y la transición usada, se marca la parte leída de la cadena, se muestra la pila con el
   tope resaltado y la tabla de configuraciones. Al final se indica si la cadena se acepta o se
   rechaza.

La sección **Visualizar** de la Práctica 5 sigue disponible para los autómatas finitos.

### Ejecutar las pruebas

```bash
pytest -q
```

En Docker: `docker compose run --rm py311 pytest -q` (y `py312`, `py313`). En GitHub, la pestaña
**Actions** las ejecuta con Python 3.11, 3.12 y 3.13 en cada *push*.

Las pruebas de autómatas de pila comparan el software con las listas de `casos/practica6/`, que tienen
el resultado esperado de JFLAP para cada cadena. Para revisar un solo autómata:

```bash
python scripts/pila.py anbn
```

### Aplicación Android

```bash
flet build apk
```

Los requisitos, la instalación en el teléfono y una forma de probar sin compilar están en
[docs/practica6/03-android.md](docs/practica6/03-android.md).

---

## Estructura del repositorio

```
.
├── README.md  DOCKER.md  requirements.txt  pytest.ini
├── main.py  pyproject.toml           entrada y configuracion para flet build
├── .github/workflows/pruebas.yml     pruebas en Python 3.11, 3.12 y 3.13
├── entorno/                          Dockerfile y compose.yml
├── src/
│   ├── lenguajes.py                  cadenas y lenguajes
│   ├── automata.py  formatos.py      automata finito y archivos .jff/.json/.xml
│   ├── conversiones.py               cerradura λ, subconjuntos, minimizacion, equivalencia
│   ├── expresiones.py  thompson.py  eliminacion_estados.py  validadores.py
│   ├── automata_pila.py              automata de pila y archivos .jff/.json (sin Flet)
│   ├── simulacion_pila.py            configuraciones y simulacion de la pila (sin Flet)
│   ├── disposicion.py                posiciones y geometria del dibujo (sin Flet)
│   ├── simulacion_grafica.py         simulacion grafica de automatas finitos (sin Flet)
│   ├── dibujo.py                     dibujo en el lienzo de Flet
│   └── app.py                        interfaz
├── tests/                            pruebas con pytest
├── automatas/practica6/              automatas de pila (.jff y .json)
├── casos/practica6/                  listas de cadenas con el resultado de JFLAP
├── scripts/                          pila.py, gramaticas.py y generar_evidencias.py
├── gramaticas/                       gramaticas de la Practica 5
├── docs/practica6/                   reporte de la Practica 6
└── evidencias/practica6/             capturas del software, de JFLAP y de Android
```

---

<a id="english-version"></a>

# English version

# Lab 6

## General information

- **Course:** Theory of Computation
- **Degree program:** Computer Systems Engineering
- **Professor:** Gabriel Hurtado Aviles
- **Due date:** as posted in Classroom

## Team members

- Iker Gael Cruz Vargas
- Maria Fernanda Santos Fuentes
- Perla Santos Martinez
-

---

## Lab contents

**Implementing pushdown automata in JFLAP and simulating them in the interactive software.**

| Exercise | Document | Files |
|---|---|---|
| 1. Pushdown automata in JFLAP | [docs/practica6/01-automatas-de-pila-jflap.md](docs/practica6/01-automatas-de-pila-jflap.md) | [`automatas/practica6/`](automatas/practica6/): `anbn.jff`, `palindromos-par.jff`, `balanceadas.jff`, `anexo.json` · string lists in [`casos/practica6/`](casos/practica6/) |
| 2. Pushdown automata simulation in the software | [docs/practica6/02-simulacion-pila.md](docs/practica6/02-simulacion-pila.md) | `src/automata_pila.py`, `src/simulacion_pila.py`, `src/dibujo.py`, `src/app.py` |
| Extra credit: Android app | [docs/practica6/03-android.md](docs/practica6/03-android.md) | `main.py`, `pyproject.toml` |

### Evidence index

| Evidence | Location |
|---|---|
| Design of each automaton, tests, and step-by-step traces of one accepted and one rejected string | [Exercise 1](docs/practica6/01-automatas-de-pila-jflap.md) |
| JFLAP screenshots (design, Multiple Run and Step by State) | [`evidencias/practica6/jflap/`](evidencias/practica6/jflap/) |
| Simulator screenshots: definition, step by step, acceptance, rejection, nondeterminism, empty stack, annex, and dragging states | [`evidencias/practica6/`](evidencias/practica6/) · described in [Exercise 2](docs/practica6/02-simulacion-pila.md#capturas-del-software-en-funcionamiento) |
| Comparison between the software and JFLAP's results | [Exercise 2 tests](docs/practica6/02-simulacion-pila.md#23-pruebas-automatizadas) and the repository's **Actions** tab |
| Android app | [`evidencias/practica6/android/`](evidencias/practica6/android/) · [Extra credit](docs/practica6/03-android.md) |

Supporting tools:

- [`scripts/pila.py`](scripts/pila.py): tests an automaton's string list with the simulator and
  writes its definition and step-by-step traces in Markdown.
- [DOCKER.md](DOCKER.md): full guide to running the software and the tests with Docker (in Spanish).

Previous labs: [docs/practica5/](docs/practica5/) · [docs/practica4/](docs/practica4/).

The lab documents are written in Spanish.

---

## How to use the software

### Requirements

- Python 3.11, 3.12 or 3.13, **or** Docker Desktop.
- Git, or download the repository with **Code → Download ZIP**.

### Option 1. On your computer

Windows (PowerShell), from the repository folder:

```powershell
py -3.12 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install "flet[all]==0.86.5"
python src\app.py
```

Linux or macOS:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install "flet[all]==0.86.5"
python src/app.py
```

`flet[all]` adds the desktop component and opens the app in a window. To open it in the browser instead,
run `$env:FLET_FORCE_WEB_SERVER="true"` in PowerShell (Linux: `export FLET_FORCE_WEB_SERVER=true`)
before `python src/app.py`, then open <http://localhost:8550>.

### Option 2. With Docker

From the `entorno/` folder:

```bash
docker compose build
docker compose up py312
```

Open <http://localhost:8550>. Details, requirements and troubleshooting are in [DOCKER.md](DOCKER.md).

### Option 3. From GitHub, with nothing to install

On the repository page: **Code → Codespaces → Create codespace on main**. When the environment is ready,
run `python src/app.py` in the terminal and open port 8550 when prompted.

### Loading automata

The software does not open a file picker for your computer, because it also runs in the browser and in
containers. To use your own file, copy it into `automatas/` and press **↻** next to the section's file
list. The finite automata sections only list finite automata, and the **Pila** section only lists
pushdown automata (`.jff` files of type *pda* or pushdown `.json` files).

Everything the software exports is saved in `salidas/`.

### New features: the Pila section

1. In the side bar, open **Pila**. `anbn.jff` is loaded as an example.
2. To use another automaton, pick it from the list and press **Cargar**, or open **Definir o editar el
   automata** and enter:
   - the states, initial state, final states and initial stack symbol;
   - one transition per line in the format `origin, read, pop, push, target`, for example
     `q0, a, Z, YZ, q0`. Use `λ` or leave the field empty to read, pop or push nothing. In *pop* and
     *push* the first symbol is the top, as in JFLAP.

   Then press **Aplicar definicion**. **Guardar .jff y .json** saves it in `salidas/pila/`.
3. Choose the **acceptance criterion**: final state or empty stack.
4. **Drag** any state to move it. **Reacomodar estados** restores the computed layout.
5. Type a string, choose the **Avance** mode and press **Iniciar**:
   - **Recorrido: una transicion por paso** (one transition per step): follows the accepting run or,
     if the string is rejected, the run that got the furthest.
   - **Todas las configuraciones por paso** (all configurations per step): shows every configuration
     of a nondeterministic automaton at once.
6. Step forward or back with **◀ ▶**, or jump to the start or end with **|◀ ▶|**. Each step highlights
   the state and the transition used, marks the part of the string already read, and shows the stack
   with its top highlighted and the configuration table. At the end it shows whether the string is
   accepted or rejected.

The **Visualizar** section from Lab 5 is still available for finite automata.

### Running the tests

```bash
pytest -q
```

With Docker: `docker compose run --rm py311 pytest -q` (and `py312`, `py313`). On GitHub, the
**Actions** tab runs them with Python 3.11, 3.12 and 3.13 on every push.

The pushdown automata tests compare the software with the lists in `casos/practica6/`, which hold
JFLAP's expected result for each string. To check a single automaton:

```bash
python scripts/pila.py anbn
```

### Android app

```bash
flet build apk
```

Requirements, installing on a phone, and a way to try it without building are in
[docs/practica6/03-android.md](docs/practica6/03-android.md).

---

## Repository layout

```
.
├── README.md  DOCKER.md  requirements.txt  pytest.ini
├── main.py  pyproject.toml           entry point and settings for flet build
├── .github/workflows/pruebas.yml     tests on Python 3.11, 3.12 and 3.13
├── entorno/                          Dockerfile and compose.yml
├── src/
│   ├── lenguajes.py                  strings and languages
│   ├── automata.py  formatos.py      finite automaton and .jff/.json/.xml files
│   ├── conversiones.py               λ-closure, subset construction, minimization, equivalence
│   ├── expresiones.py  thompson.py  eliminacion_estados.py  validadores.py
│   ├── automata_pila.py              pushdown automaton and .jff/.json files (no Flet)
│   ├── simulacion_pila.py            configurations and stack simulation (no Flet)
│   ├── disposicion.py                layout and drawing geometry (no Flet)
│   ├── simulacion_grafica.py         graphical simulation of finite automata (no Flet)
│   ├── dibujo.py                     drawing on the Flet canvas
│   └── app.py                        user interface
├── tests/                            pytest tests
├── automatas/practica6/              pushdown automata (.jff and .json)
├── casos/practica6/                  string lists with JFLAP's results
├── scripts/                          pila.py, gramaticas.py and generar_evidencias.py
├── gramaticas/                       Lab 5 grammars
├── docs/practica6/                   Lab 6 report
└── evidencias/practica6/             software, JFLAP and Android screenshots
```
