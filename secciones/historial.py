from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path
import json
import sqlite3

from PySide6.QtCore import QStandardPaths

from IU.Ventanas.sessionStats import ResumenSesion


class Historial:
    def __init__(self, ruta=None):
        if ruta is None:
            directorio = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation)
            ruta = Path(directorio) / "pyvision.sqlite3"
        self.ruta = Path(ruta)
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        with self._conexion() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS tareas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    texto TEXT NOT NULL,
                    completada INTEGER NOT NULL DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS preferencias (
                    clave TEXT PRIMARY KEY,
                    valor TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS temporizadores (
                    nombre TEXT PRIMARY KEY,
                    trabajo INTEGER NOT NULL,
                    descanso INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS objetivos_locales (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    texto TEXT NOT NULL,
                    completado INTEGER NOT NULL DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS resumen_sesiones (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    inicio TEXT NOT NULL,
                    fin TEXT NOT NULL,
                    duracion INTEGER NOT NULL,
                    postura_buena REAL NOT NULL,
                    postura_mala REAL NOT NULL,
                    tareas TEXT NOT NULL,
                    racha REAL NOT NULL
                );
            """)

    @contextmanager
    def _conexion(self):
        with closing(sqlite3.connect(self.ruta)) as db, db:
            yield db

    def tareas(self):
        with self._conexion() as db:
            return db.execute("SELECT id, texto, completada FROM tareas ORDER BY id").fetchall()

    def crear_tarea(self, texto):
        with self._conexion() as db:
            return db.execute("INSERT INTO tareas (texto) VALUES (?)", (texto,)).lastrowid

    def completar_tarea(self, id_tarea, completada):
        with self._conexion() as db:
            db.execute("UPDATE tareas SET completada = ? WHERE id = ?", (completada, id_tarea))

    def borrar_tarea(self, id_tarea):
        with self._conexion() as db:
            db.execute("DELETE FROM tareas WHERE id = ?", (id_tarea,))

    def preferencia(self, clave, valor_predeterminado):
        with self._conexion() as db:
            fila = db.execute("SELECT valor FROM preferencias WHERE clave = ?", (clave,)).fetchone()
        return json.loads(fila[0]) if fila else valor_predeterminado

    def guardar_preferencia(self, clave, valor):
        with self._conexion() as db:
            db.execute("INSERT OR REPLACE INTO preferencias VALUES (?, ?)", (clave, json.dumps(valor)))

    def temporizadores(self):
        with self._conexion() as db:
            return db.execute("SELECT nombre, trabajo, descanso FROM temporizadores ORDER BY nombre").fetchall()

    def guardar_temporizador(self, nombre, trabajo, descanso):
        with self._conexion() as db:
            db.execute("INSERT OR REPLACE INTO temporizadores VALUES (?, ?, ?)", (nombre, trabajo, descanso))

    def objetivos(self):
        with self._conexion() as db:
            return db.execute("SELECT id, texto, completado FROM objetivos_locales ORDER BY id").fetchall()

    def crear_objetivo(self, texto):
        with self._conexion() as db:
            db.execute("INSERT INTO objetivos_locales (texto) VALUES (?)", (texto,))

    def completar_objetivo(self, id_objetivo, completado):
        with self._conexion() as db:
            db.execute("UPDATE objetivos_locales SET completado = ? WHERE id = ?", (completado, id_objetivo))

    def borrar_objetivo(self, id_objetivo):
        with self._conexion() as db:
            db.execute("DELETE FROM objetivos_locales WHERE id = ?", (id_objetivo,))

    def guardar_sesion(self, sesion, racha):
        with self._conexion() as db:
            db.execute(
                """INSERT INTO resumen_sesiones (inicio, fin, duracion, postura_buena, postura_mala, tareas, racha)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (sesion.fecha_inicio.isoformat(), sesion.fecha_fin.isoformat(), sesion.duracion_segundos,
                 sesion.minutos_buena_postura, sesion.minutos_mala_postura, json.dumps(sesion.tareas_completadas), racha),
            )

    def sesiones(self):
        with self._conexion() as db:
            filas = db.execute(
                "SELECT inicio, fin, duracion, postura_buena, postura_mala, tareas FROM resumen_sesiones ORDER BY inicio"
            ).fetchall()
        return [
            ResumenSesion(datetime.fromisoformat(inicio), datetime.fromisoformat(fin), duracion,
                          buena, mala, json.loads(tareas))
            for inicio, fin, duracion, buena, mala, tareas in filas
        ]

    def racha_maxima(self):
        with self._conexion() as db:
            return db.execute("SELECT COALESCE(MAX(racha), 0) FROM resumen_sesiones").fetchone()[0]
