from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QFrame, QVBoxLayout, QLabel, QHBoxLayout

from IU.estilosProject import *
from datetime import date

from IU.Ventanas.dataEstaditicas.headmap import HeatmapActividad
from IU.Ventanas.dataEstaditicas.DonutWidget import DonutPostura
from IU.Ventanas.dataEstaditicas.tendenciaWidget import TendenciaWidget
from PySide6.QtCore import QTimer



class WidEstadisticas(QWidget):
    def __init__(self, historial, dashboard, parent: QWidget | None = None):
        super().__init__(parent)
        self.historial = historial
        self.dashboard = dashboard
        self._sesiones = []
        self._anio = date.today().year
        self.setStyleSheet(estadisticas)
        self._construir_ui()
        self.dashboard.sesion_guardada.connect(self.recargar_historial)
        self.recargar_historial()


    def _construir_ui(self) -> None:

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(24, 24, 24, 24)
        layout_principal.setSpacing(20)

        # --- Título ---
        titulo = QLabel("Estadísticas", objectName = "Titulo")


        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout_principal.addWidget(titulo, stretch=6)

        # --- Heatmap (ancho completo) ---
        self.heatmap = HeatmapActividad(anio=self._anio)


        layout_principal.addWidget(self.heatmap, stretch= 40)

        # --- Fila inferior: Dona | Línea 14 días ---
        fila_inferior = QHBoxLayout()
        fila_inferior.setSpacing(20)

        self.dona_placeholder = DonutPostura()
        self.setObjectName("Widgets")
        self._timer_dona = QTimer(self)
        self._timer_dona.setInterval(1000)  # se actualiza cada segundo
        self._timer_dona.timeout.connect(self._actualizar_dona_en_vivo)

        self.linea_placeholder = TendenciaWidget()

        # Proporción 35 / 65 vía stretch factors
        fila_inferior.addWidget(self.dona_placeholder, 35)
        fila_inferior.addWidget(self.linea_placeholder, 65)

        layout_principal.addLayout(fila_inferior, stretch=55)

        self.setLayout(layout_principal)

    def showEvent(self, event):
        super().showEvent(event)
        self.recargar_historial()
        self._timer_dona.start()

    def hideEvent(self, event):
        self._timer_dona.stop()
        super().hideEvent(event)

    def recargar_historial(self):
        self._sesiones = self.historial.sesiones()
        self._anio = date.today().year
        self.heatmap.set_sesiones(self._sesiones, anio=self._anio)
        self.linea_placeholder.set_sesiones(self._sesiones)
        self._actualizar_dona_en_vivo()

    def _actualizar_dona_en_vivo(self):
        if date.today().year != self._anio:
            self.recargar_historial()
            return
        actual = self.dashboard.resumen_sesion_actual()
        sesiones = self._sesiones
        if actual and (actual.minutos_buena_postura or actual.minutos_mala_postura):
            sesiones = [*sesiones, actual]
        self.dona_placeholder.set_sesiones(sesiones)
