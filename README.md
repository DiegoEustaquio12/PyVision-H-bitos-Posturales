#  PyVision: Corrección de Postura Inteligente
> **Tu asistente personal de ergonomía basado en Visión por Computadora.** 

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-OpenCV-green.svg?style=for-the-badge&logo=google&logoColor=white)](https://google.github.io/mediapipe/)
[![PySide6](https://img.shields.io/badge/UI-PySide6%20%2F%20Qt-darkneon.svg?style=for-the-badge&logo=qt&logoColor=white)](https://doc.qt.io/qtforpython-6/)
[![ODS 3](https://img.shields.io/badge/ODS%203-Salud%20%26%20Bienestar-emerald.svg?style=for-the-badge)](https://sdgs.un.org/goals/goal3)

---

## Descargar PyVision para macOS

**Mac con Apple Silicon (M1 o posterior), macOS 14 o superior.**

[⬇️ Descargar instalador .pkg](https://github.com/DiegoEustaquio12/PyVision-H-bitos-Posturales/releases/download/v0.1.1-pkg/PyVision-0.1.1-macos-arm64.pkg) · [Ver versión del instalador](https://github.com/DiegoEustaquio12/PyVision-H-bitos-Posturales/releases/tag/v0.1.1-pkg)

1. Descarga el archivo `.pkg` y ábrelo.
2. Sigue el asistente y pulsa **Continuar** e **Instalar**.
3. Abre **PyVision** desde Aplicaciones y pulsa **Prender cámara** para solicitar el permiso de cámara. Si ya lo concediste, el monitoreo comienza durante la sesión de trabajo. Si lo denegaste, usa **Abrir ajustes de cámara** para cambiarlo en macOS.

### Dar permiso al instalador si macOS lo bloquea

El instalador no está notarizado por Apple. Si confías en el archivo descargado del release oficial:

1. Abre el archivo `.pkg` una vez y cierra el aviso de bloqueo con **OK** o **Cancelar**, según tu versión de macOS.
2. Abre **Configuración del Sistema → Privacidad y seguridad**.
3. Baja hasta **Seguridad** y pulsa **Abrir igualmente** junto al aviso del instalador.
4. Confirma **Abrir** e introduce la contraseña de tu Mac o usa Touch ID si se solicita.
5. Sigue el asistente y pulsa **Continuar → Instalar**. Autoriza la instalación si macOS lo pide.

Si no aparece **Abrir igualmente**, intenta abrir el `.pkg` de nuevo y vuelve a esa sección. Si tu Mac está administrado, consulta al administrador.

Al abrir PyVision por primera vez, macOS puede pedir otra autorización en **Privacidad y seguridad**. El permiso de cámara se concede por separado cuando la aplicación lo solicita.

Consulta la [guía de Apple](https://support.apple.com/es-mx/102445) para más información.

También está disponible la [imagen .dmg](https://github.com/DiegoEustaquio12/PyVision-H-bitos-Posturales/releases/download/v0.1.1-macos-arm64/PyVision-0.1.1-macos-arm64.dmg).

---

## 📌 Resumen del Proyecto

**PyVision** es un sistema de software no invasivo diseñado para combatir los riesgos ergonómicos derivados de las largas jornadas frente al ordenador (habitualmente entre 8 y 10 horas diarias). Mediante el uso de una cámara web estándar y técnicas avanzadas de **visión por computadora**, PyVision analiza la alineación corporal del usuario en tiempo real. 

A diferencia de los costosos muebles ergonómicos o los incómodos correctores físicos, PyVision evalúa la postura de manera discreta y, al detectar anomalías sostenidas (como el encorvamiento o el "cuello de texto"), emite notificaciones inteligentes que no interrumpen el flujo de trabajo. El objetivo principal es **reentrenar la memoria muscular** y fomentar hábitos saludables a largo plazo.

---

## Interfaz de Usuario (Preview)

El sistema cuenta con un moderno dashboard oscuro diseñado en **PySide** que integra todas las herramientas necesarias para equilibrar salud y productividad:

* **Sesión de Enfoque:** Gestión del tiempo inspirada en la técnica Pomodoro con intervalos de trabajo configurables.
* **Monitoreo en Tiempo Real:** Visualización de la malla de puntos clave (MediaPipe) sobre el feed de la cámara.
* **Gestión de Objetivos:** Metas personalizadas a corto plazo con temporizadores y métricas de cumplimiento.
* **Preferencias:** Control de avisos sonoros y del uso de la cámara durante el enfoque.

---


## Problemática y Justificación Ergonómica

En México, entre el **25% y el 30% de la población ocupada** trabaja frente a una computadora, mientras que más del **85% de los estudiantes universitarios** la utilizan entre 4 y 5 horas diarias sin hábitos posturales adecuados. 

Estudios demuestran que los factores de riesgo ergonómico se distribuyen drásticamente en la tensión física diaria:
* **Postura:** 50% del impacto total de riesgo.
* **Duración:** 33% debido al tiempo prolongado de exposición.
* **Fuerza / Frecuencia:** 17% restante.

Esta acumulación de estrés físico no solo genera dolor crónico en cuello y columna, sino que reduce la concentración, eleva el estrés y disminuye directamente el rendimiento cognitivo y la productividad.

---

## 🇺🇳 Alineación con los Objetivos de Desarrollo Sostenible (ODS)

PyVision está directamente vinculado con el **ODS 3: Salud y Bienestar** de la ONU, atacando problemáticas de salud física y mental en entornos académicos y profesionales:

| Meta ONU | Descripción ODS | Vínculo Directo con PyVision |
| :---: | :--- | :--- |
| **3.4** | Reducir la mortalidad prematura y promover la salud mental y el bienestar. | Combate el estrés académico, la fatiga y la ansiedad mediante recordatorios de descanso activo y pausas de estiramiento. |
| **3.d** | Reforzar la alerta temprana y la reducción de riesgos para la salud a nivel global. | Actúa como un monitor preventivo que detecta posturas de riesgo físico en tiempo real *antes* de que se conviertan en lesiones crónicas o microlesiones de columna. |

---

## 🚀 Características Principales

* **Detección No Invasiva:** Cero sensores corporales. Solo requiere una cámara web estándar (integrada o externa).
* **Alertas Inteligentes:** Notificaciones diseñadas para avisar únicamente cuando la mala postura es *sostenida*, evitando falsos positivos por movimientos naturales.
* **Pausas de enfoque:** El temporizador alterna trabajo y descanso. La sección Consejos reúne indicaciones para usar la cámara y programar pausas.
* **Dashboard de Progreso:** Analíticas e historial de postura para observar la evolución y mejora de los hábitos a lo largo del tiempo.

---

## 💻 Requisitos del Sistema

### Prueba en macOS

La configuración de esta rama usa **Apple Silicon, macOS 14 o posterior y Python 3.12**.

Para probar una copia con el entorno `venv` listo, abre **Probar PyVision.command** o ejecuta `venv/bin/python main.py` desde la carpeta del proyecto.

Para preparar otra copia desde Terminal:

```sh
python3.12 -m venv venv
venv/bin/python -m pip install -r requirements.txt
venv/bin/python main.py
```

Al iniciar una sesión, macOS puede pedir permiso para la cámara. Puedes iniciar una sesión sin tareas y desactivar la cámara desde Configuración. Los ajustes, objetivos, tareas e historial se guardan en `~/Library/Application Support/PyVision/pyvision.sqlite3`. El historial contiene métricas, sin grabaciones de video.

En **Configuración → Cámara** puedes elegir una cámara disponible o dejar la detección **Automática**. La elección se guarda y se aplica también durante una sesión en curso.

Para ejecutar las pruebas automáticas en macOS:

```sh
QT_QPA_PLATFORM=offscreen venv/bin/python -m unittest discover -s tests -v
```

### Stack Tecnológico (Software)

* **Lenguaje:** Python 3.12
* **Visión Artificial:** OpenCV y MediaPipe.
* **Interfaz Gráfica:** PySide6 (Qt para Python).
* **Datos locales:** SQLite.

---

##  Desarrolladores (BUAP)

Este proyecto es desarrollado de forma colaborativa en la **Facultad de Ciencias de la Computación** de la **Benemérita Universidad Autónoma de Puebla** (Licenciatura en Ingeniería en Ciencias de la Computación):

* **Diego Barbosa R.**
* **Eustaquio Arriaga D. A.**
* **Santos Márquez J.**
* **Torres González M.**

---
*Facultad de Ciencias de la Computación, BUAP — 2026 *

### Compilar el DMG de macOS

Desde la rama `Apple-Silicon-Version`, en un Mac con Apple Silicon y el entorno `venv` preparado:

```sh
uv pip install --python venv/bin/python pyinstaller==6.22.3 dmgbuild==2.0.0
bash packaging/macos/build.sh
```

El script indica la ubicación del DMG mediante la salida de `hdiutil`. También acepta un directorio de salida como argumento. La aplicación tiene firma ad hoc. La primera apertura de una copia descargada puede requerir autorización en **Privacidad y seguridad**.

### Instalador de macOS (.pkg)

Para generar el asistente a partir de una aplicación ya compilada con `packaging/macos/build.sh`, ejecuta:

```bash
packaging/macos/build-pkg.sh /ruta/a/PyVision.app
```

El script genera un paquete con bienvenida y logo que instala en Aplicaciones. La app conserva su firma ad hoc. El paquete carece de firma Developer ID y de notarización, por lo que macOS puede bloquear su apertura. Para distribuir sin ese bloqueo se requieren certificados Developer ID y notarización.
