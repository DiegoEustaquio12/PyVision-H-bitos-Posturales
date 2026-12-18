from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtTest import QSignalSpy, QTest
from PySide6.QtWidgets import QApplication, QDialog

from IU import recursos
from IU.GUI.visionWorker1 import VisionWorker
from IU.Ventanas.Widgets.BarProgressCircle import WidgetCirculo
from IU.Ventanas.Widgets.dialogManegerTask import dialogSelectTask
from IU.Ventanas.Widgets.dialogNewSetTime import dialogNewTime
from IU.Ventanas.Widgets.structureTime import ContadorPostura
from IU.Ventanas.sessionStats import ResumenSesion
from IU.init import PyVisionWindow
from secciones.historial import Historial


class AplicacionTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setApplicationName("PyVisionPruebas")

    def setUp(self):
        directorio = TemporaryDirectory()
        self.addCleanup(directorio.cleanup)
        self.ruta = Path(directorio.name) / "pruebas.sqlite3"
        self.historial = Historial(self.ruta)
        self.historial.guardar_preferencia("camara", False)
        self.historial.guardar_preferencia("sonido", False)
        self.ventana = PyVisionWindow(self.historial)
        self.ventana.show()
        self.addCleanup(self.ventana.close)

    def test_pantallas_y_recursos(self):
        self.assertEqual(self.ventana.pilaFrames.count(), 6)
        for indice in range(6):
            self.ventana.cambiarVentana(indice)
            self.app.processEvents()
            self.assertEqual(self.ventana.pilaFrames.currentIndex(), indice)
        for ruta in ("pictures/logoLab.svg", "pictures/placeholder.png", "sounds/alarmaPomodoro.wav"):
            self.assertTrue(Path(recursos.recurso(ruta)).is_file())
        self.assertFalse(self.ventana.ventanaDashboard._placeholder.isNull())

    def test_cerrar_ventana_guarda_sesion_libre_una_vez(self):
        dashboard = self.ventana.ventanaDashboard

        def continuar_sin_tareas(dialogo):
            dialogo.on_sinAsignacion()
            return dialogo.result()

        with patch.object(dialogSelectTask, "exec", continuar_sin_tareas):
            dashboard.botonPrueba.click()
        self.assertTrue(dashboard.progressTime.runningTime())
        self.assertIsNone(dashboard.vision_worker)
        self.ventana.close()
        self.assertFalse(dashboard.progressTime.runningTime())
        dashboard.desactivar_camara()
        self.assertEqual(len(Historial(self.ruta).sesiones()), 1)

    def test_tareas_de_sesion_y_preferencias_persisten(self):
        dashboard = self.ventana.ventanaDashboard
        primera = self.historial.crear_tarea("Leer")
        segunda = self.historial.crear_tarea("Anotar")
        dashboard.agregar_tarjeta(primera, "Leer")
        dashboard.agregar_tarjeta(segunda, "Anotar")

        def elegir_tareas(dialogo):
            for casilla in dialogo.checkboxs.values():
                casilla.setChecked(True)
            self.assertTrue(dialogo.buttonAceptar.isEnabled())
            return QDialog.DialogCode.Accepted

        with patch.object(dialogSelectTask, "exec", elegir_tareas):
            dashboard.botonPrueba.click()

        dashboard.listaTareas[0].checkTrabajo.setChecked(True)
        dashboard.listaTareas[0].checkTrabajo.setChecked(False)
        dashboard.listaTareas[1].checkTrabajo.setChecked(True)
        self.assertTrue(dashboard.progressTime.runningTime())
        dashboard.listaTareas[0].checkTrabajo.setChecked(True)
        self.assertFalse(dashboard.progressTime.runningTime())
        self.assertTrue(dashboard.progressTime.working)
        self.assertIsNone(dashboard.resumen_sesion_actual())
        self.ventana.ventanaConfiguracion.sonido.setChecked(True)
        reabierto = Historial(self.ruta)
        self.assertEqual(reabierto.sesiones()[0].tareas_completadas, [primera, segunda])
        self.assertEqual([fila[2] for fila in reabierto.tareas()], [1, 1])
        self.assertTrue(reabierto.preferencia("sonido", False))

    def test_elegir_tarea_con_click_en_fila_y_crear_desde_dialogo(self):
        dashboard = self.ventana.ventanaDashboard
        dialogo = dialogSelectTask([], self.ventana, crear_tarea=dashboard.crear_tarea)
        dialogo.show()
        self.addCleanup(dialogo.close)
        self.assertFalse(dialogo.buttonAceptar.isEnabled())
        QTest.keyClicks(dialogo.texto_tarea, "Tarea creada en la seleccion")
        QTest.mouseClick(dialogo.buttonAgregar, Qt.MouseButton.LeftButton)
        self.app.processEvents()
        id_tarea, casilla = next(iter(dialogo.checkboxs.items()))
        self.assertTrue(casilla.isVisible())
        self.assertEqual(dialogo.tareas_seleccionadas(), [id_tarea])
        QTest.mouseClick(casilla, Qt.MouseButton.LeftButton, pos=casilla.rect().center())
        self.assertFalse(dialogo.buttonAceptar.isEnabled())
        QTest.mouseClick(casilla, Qt.MouseButton.LeftButton, pos=casilla.rect().center())
        QTest.mouseClick(dialogo.buttonAceptar, Qt.MouseButton.LeftButton)
        self.assertEqual(dialogo.result(), QDialog.DialogCode.Accepted)
        self.assertEqual(self.historial.tareas()[0][0], id_tarea)

    def test_tiempos_editables_con_teclado_y_sin_descanso(self):
        dialogo = dialogNewTime(self.ventana)
        dialogo.show()
        self.addCleanup(dialogo.close)
        campos = (dialogo.spMinTrabajo, dialogo.spSegTrabajo, dialogo.spMinDescanso, dialogo.spSegDescanso)
        for campo, valor in zip(campos, ("17", "42", "0", "0")):
            campo.setFocus()
            campo.lineEdit().selectAll()
            QTest.keyClicks(campo.lineEdit(), valor)
        QTest.mouseClick(dialogo.btnAgregar, Qt.MouseButton.LeftButton)
        self.assertEqual(dialogo.result(), QDialog.DialogCode.Accepted)
        self.assertEqual((dialogo.setTrabajo, dialogo.setDescanso), (1062, 0))

        dashboard = self.ventana.ventanaDashboard
        dashboard._iniciar_temporizador()
        dashboard.selectorTiempo(dialogo.nombreSet, dialogo.setTrabajo, dialogo.setDescanso)
        self.assertTrue(dashboard.progressTime.runningTime())
        self.assertTrue(dashboard.buttonPersonalizar.isEnabled())
        dashboard.progressTime.alternarFase()
        self.assertTrue(dashboard.progressTime.working)
        self.assertEqual(dashboard.progressTime.get_time_text(), "17:42")
        dashboard._pausar_temporizador()

    def test_iconos_sin_recortes_en_el_tablero(self):
        dashboard = self.ventana.ventanaDashboard
        self.app.processEvents()
        for icono in dashboard.findChildren(QSvgWidget):
            self.assertTrue(icono.renderer().isValid())
            self.assertTrue(icono.parentWidget().rect().contains(icono.geometry()))
        for boton in self.ventana._botones_navegacion:
            self.assertFalse(boton.icon().pixmap(boton.iconSize()).isNull())

    def test_modo_personalizado_objetivos_perfil_y_graficas(self):
        dashboard = self.ventana.ventanaDashboard
        dashboard.accionPomodoro.trigger()
        self.assertEqual(dashboard.progressTime.workSeconds, 3000)
        self.assertEqual(dashboard.progressTime.restSeconds, 1500)
        self.historial.guardar_temporizador("Breve", 20, 10)
        self.assertEqual(Historial(self.ruta).temporizadores(), [("Breve", 20, 10)])

        objetivos = self.ventana.ventanaObjetivos
        objetivos.objetivo.setText("Terminar lectura")
        objetivos.agregar_objetivo()
        tarjeta = objetivos.lista.itemAt(0).widget()
        tarjeta.checkTrabajo.setChecked(True)
        self.assertEqual(self.historial.objetivos()[0][2], 1)
        tarjeta.deleteButton.click()
        self.assertEqual(self.historial.objetivos(), [])

        usuarios = self.ventana.ventanaUsuarios
        usuarios.nombre.setText("Jorge")
        usuarios.guardar_perfil()
        self.assertEqual(self.historial.preferencia("nombre", ""), "Jorge")

        ahora = datetime.now()
        self.historial.guardar_sesion(ResumenSesion(ahora, ahora, 120, 0.75, 0.25), 20)
        self.ventana.cambiarVentana(1)
        self.app.processEvents()
        graficas = self.ventana.ventanaEstadisticas
        self.assertEqual(graficas.dona_placeholder.pct_label.text(), "75%")
        self.assertEqual(graficas.heatmap._minutos_por_dia[ahora.date()], 2)
        self.assertEqual(graficas.linea_placeholder.chart_view.datos[-1], (ahora.date(), 75))
        self.assertFalse(graficas.grab().isNull())

    def test_temporizador_pausa_fase_y_cambio_de_modo(self):
        reloj = WidgetCirculo()
        reloj.sonido_activo = False
        reloj.set_tiempos(10, 5)
        fases = QSignalSpy(reloj.cambioFase)
        with patch("IU.Ventanas.Widgets.BarProgressCircle.monotonic", side_effect=[100, 103, 106, 200, 204, 204, 205]):
            reloj.iniciar()
            reloj.updateCirculo()
            self.assertEqual(reloj.remaining_seconds, 7000)
            reloj.pausar()
            self.assertEqual(reloj.remaining_seconds, 4000)
            reloj.iniciar()
            reloj.updateCirculo()
            self.assertFalse(reloj.working)
            self.assertEqual(reloj.remaining_seconds, 5000)
            reloj.set_tiempos(60, 30)
        self.assertTrue(reloj.working)
        self.assertFalse(reloj.runningTime())
        self.assertEqual(reloj.remaining_seconds, 60000)
        self.assertEqual(fases.count(), 2)

    def test_prender_camara_solicita_permiso_sin_iniciar_sesion(self):
        dashboard = self.ventana.ventanaDashboard
        self.assertEqual(dashboard.botonCamara.text(), "Prender cámara")
        with patch.object(dashboard.permiso_camara, "solicitar") as solicitar:
            dashboard.botonCamara.click()
            solicitar.assert_called_once()
            dashboard.permiso_camara.resuelto.emit(True)
            self.assertIsNone(dashboard.vision_worker)
            self.assertEqual(dashboard.botonCamara.text(), "Apagar cámara")
            dashboard.botonCamara.click()
            self.assertEqual(dashboard.botonCamara.text(), "Prender cámara")
            self.assertFalse(self.historial.preferencia("camara", True))

    def test_permiso_de_camara_denegado_y_respuesta_despues_de_pausar(self):
        dashboard = self.ventana.ventanaDashboard

        def continuar_sin_tareas(dialogo):
            dialogo.on_sinAsignacion()
            return dialogo.result()

        with patch.object(dashboard.permiso_camara, "solicitar") as solicitar, \
             patch.object(dialogSelectTask, "exec", continuar_sin_tareas), \
             patch("IU.Ventanas.WDashboard.visonAdapter.iniciar_vision") as iniciar:
            dashboard.configurar_camara(True)
            dashboard.botonPrueba.click()
            solicitar.assert_called_once()
            dashboard.permiso_camara.resuelto.emit(False)
            self.assertEqual(dashboard.estatusTxt.text(), "Sin permiso de cámara")
            self.assertFalse(dashboard.botonReintentar.isHidden())
            dashboard.accionBotonPomodoro()
            dashboard.permiso_camara.resuelto.emit(True)
            iniciar.assert_not_called()
            self.assertIsNone(dashboard.vision_worker)

    def test_worker_omite_fotograma_repetido_y_avisa_si_cierra(self):
        frame = np.zeros((10, 12, 3), dtype=np.uint8)
        worker = VisionWorker()
        fotogramas = QSignalSpy(worker.frame_ready)
        errores = QSignalSpy(worker.error_camara)
        with patch("IU.GUI.visionWorker1.visonAdapter.captura_activa", side_effect=[True, True, False]), \
             patch("IU.GUI.visionWorker1.visonAdapter.obtener_estado_postura",
                   return_value={"frame": frame, "estado_postura": "CORRECTA"}):
            worker.run()
        self.assertEqual(fotogramas.count(), 1)
        self.assertEqual(errores.count(), 1)

    def test_selector_camara_persiste_dispositivo_ausente(self):
        ajustes = self.ventana.ventanaConfiguracion
        with patch("IU.Ventanas.WConfig.camaras_disponibles",
                   return_value=[("integrada", "Integrada"), ("usb", "USB")]):
            ajustes.actualizar_camaras()
            ajustes.selector_camara.setCurrentIndex(ajustes.selector_camara.findData("usb"))
        self.assertEqual(Historial(self.ruta).preferencia("dispositivo_camara", None), "usb")

        with patch("IU.Ventanas.WConfig.camaras_disponibles", return_value=[("integrada", "Integrada")]):
            ajustes.actualizar_camaras()
        self.assertEqual(ajustes.selector_camara.currentData(), "usb")
        self.assertFalse(ajustes.selector_camara.model().item(ajustes.selector_camara.currentIndex()).isEnabled())
        ajustes.selector_camara.setCurrentIndex(0)
        self.assertIsNone(Historial(self.ruta).preferencia("dispositivo_camara", "usb"))


class ContadorTest(TestCase):
    def test_postura_incorrecta_y_pausa_cortan_racha(self):
        contador = ContadorPostura()
        contador.registrar_estado("CORRECTA", 100)
        contador.registrar_estado("INCORRECTA", 101)
        self.assertEqual(contador.racha_actual, 0)
        contador.registrar_estado("CORRECTA", 102)
        contador.registrar_estado("CORRECTA", 103)
        self.assertEqual(contador.racha_actual, 1)
        self.assertEqual(contador.tiempo_correcta, 2)
        self.assertEqual(contador.tiempo_incorrecta, 1)
        contador.interrumpir()
        contador.registrar_estado("CORRECTA", 300)
        self.assertEqual(contador.tiempo_correcta, 2)
