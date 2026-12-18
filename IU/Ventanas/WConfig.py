from PySide6.QtCore import Qt, QSignalBlocker
from PySide6.QtMultimedia import QMediaDevices
from PySide6.QtWidgets import QWidget, QFrame, QVBoxLayout, QLabel, QCheckBox, QComboBox

from IU.GUI.visonAdapter import camaras_disponibles


class WidConfiguracion(QWidget):
    def __init__(self, historial, dashboard):
        super().__init__()
        self.historial = historial
        self.dashboard = dashboard

        configuracionLayout = QVBoxLayout(self)
        configuracionLayout.setContentsMargins(0, 0, 15, 0)
        configuracionLayout.setSpacing(15)

        frameConfiguracion = QFrame()
        layout = QVBoxLayout(frameConfiguracion)
        layout.setContentsMargins(24, 24, 24, 24)

        etiqueta = QLabel("Configuración")
        etiqueta.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(etiqueta)

        self.sonido = QCheckBox("Reproducir avisos sonoros")
        self.sonido.setChecked(historial.preferencia("sonido", True))
        self.sonido.toggled.connect(self.cambiar_sonido)
        layout.addWidget(self.sonido)

        self.camara = QCheckBox("Usar cámara durante los bloques de trabajo")
        self.camara.setChecked(historial.preferencia("camara", False))
        self.camara.toggled.connect(self.cambiar_camara)
        layout.addWidget(self.camara)

        etiqueta_camara = QLabel("Cámara")
        self.selector_camara = QComboBox()
        self.selector_camara.setAccessibleName("Cámara")
        etiqueta_camara.setBuddy(self.selector_camara)
        layout.addWidget(etiqueta_camara)
        layout.addWidget(self.selector_camara)

        self.dispositivos = QMediaDevices(self)
        self.dispositivos.videoInputsChanged.connect(self.actualizar_camaras)
        self.actualizar_camaras()
        self.selector_camara.currentIndexChanged.connect(self.seleccionar_camara)
        layout.addStretch()

        configuracionLayout.addWidget(frameConfiguracion)

    def showEvent(self, event):
        super().showEvent(event)
        with QSignalBlocker(self.camara):
            self.camara.setChecked(self.historial.preferencia("camara", False))
        self.actualizar_camaras()

    def actualizar_camaras(self):
        camaras = camaras_disponibles()
        guardada = self.historial.preferencia("dispositivo_camara", None)
        with QSignalBlocker(self.selector_camara):
            self.selector_camara.clear()
            self.selector_camara.addItem("Automática", None)
            for identificador, nombre in camaras:
                self.selector_camara.addItem(nombre, identificador)
            indice = self.selector_camara.findData(guardada)
            if guardada is not None and indice < 0:
                self.selector_camara.addItem("Cámara seleccionada (no disponible)", guardada)
                indice = self.selector_camara.count() - 1
                self.selector_camara.model().item(indice).setEnabled(False)
            self.selector_camara.setCurrentIndex(max(0, indice))

    def seleccionar_camara(self, indice):
        if indice < 0:
            return
        dispositivo = self.selector_camara.itemData(indice)
        self.historial.guardar_preferencia("dispositivo_camara", dispositivo)
        self.dashboard.seleccionar_camara(dispositivo)

    def cambiar_sonido(self, activado):
        self.historial.guardar_preferencia("sonido", activado)
        self.dashboard.configurar_sonido(activado)

    def cambiar_camara(self, activada):
        self.historial.guardar_preferencia("camara", activada)
        self.dashboard.configurar_camara(activada)
