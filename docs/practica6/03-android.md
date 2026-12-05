# Puntaje adicional. Aplicación Android con Flet

El software ya está preparado para empaquetarse con `flet build`. El paquete `.apk` se genera y se
prueba en la computadora del equipo, porque necesita Flutter, el SDK de Android y un teléfono.

## Qué se preparó en el repositorio

| Archivo | Para qué sirve |
|---|---|
| [`main.py`](../../main.py) | Punto de entrada que busca `flet build`: agrega `src/` a la ruta e inicia la misma aplicación que `src/app.py` |
| [`pyproject.toml`](../../pyproject.toml) | Nombre, versión y dependencias de la aplicación para `flet build` |
| `src/app.py` | En Android la carpeta de la aplicación es de solo lectura. Si Flet define `FLET_APP_STORAGE_DATA`, las exportaciones se guardan ahí en lugar de `salidas/` |
| `.gitignore` | Excluye la carpeta `build/` que genera la compilación |

La simulación no cambia en el teléfono: la sección Pila usa los mismos módulos `automata_pila.py` y
`simulacion_pila.py` que las pruebas. Arrastrar un estado funciona con el dedo, y el lienzo se desplaza
horizontalmente si no cabe en la pantalla.

## Opción rápida: probar en el teléfono sin compilar

Sirve para comprobar que la interfaz funciona en un dispositivo móvil antes de generar el `.apk`.

1. Instalar en el teléfono la aplicación **Flet** desde Google Play.
2. Conectar la computadora y el teléfono a la misma red Wi-Fi.
3. En la carpeta del repositorio, con el entorno virtual activado:

   ```bash
   flet run --android main.py
   ```

4. Escanear con el teléfono el código QR que aparece en la terminal. La aplicación se abre dentro de
   la app Flet.

## Generar e instalar el `.apk`

1. Con el entorno virtual activado, instalar Flet con su herramienta de línea de comandos:

   ```bash
   pip install "flet[all]==0.86.5"
   ```

2. Desde la raíz del repositorio:

   ```bash
   flet build apk
   ```

   La primera vez tarda bastante. Las versiones recientes de Flet descargan solas Flutter, el JDK y el
   SDK de Android. Si la terminal indica que falta alguno, instálenlo como indique el mensaje y repitan
   el comando. `flet build --help` muestra las demás opciones.

3. El paquete queda en `build/apk/`. Para instalarlo:
   - **Con cable:** activar la *depuración USB* en las opciones de desarrollador del teléfono y ejecutar
     `adb install build/apk/<archivo>.apk`.
   - **Sin cable:** copiar el `.apk` al teléfono, abrirlo y permitir la instalación de aplicaciones de
     origen desconocido.

## Demostración

Para la evidencia, en el teléfono:

1. Abrir la sección **Pila**.
2. Cargar `automatas/practica6/anbn.jff`, simular `aabb` y avanzar paso a paso hasta el veredicto.
3. Cargar `palindromos-par.jff`, elegir *Todas las configuraciones por paso* y simular `abba`.

Guardar las capturas o un video corto en `evidencias/practica6/android/` y agregarlos a esta sección:

```markdown
![Simulación en Android](../../evidencias/practica6/android/anbn-aceptada.png)
```

> Nota: la compilación no se pudo probar en el entorno donde se preparó el código, porque no tiene el
> SDK de Android ni un dispositivo. Los archivos siguen la configuración estándar de `flet build`. Si
> la versión de Flet del equipo pide otro nombre de campo en `pyproject.toml`, el mensaje de error lo
> indica.
