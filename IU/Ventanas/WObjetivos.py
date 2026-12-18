from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton

from IU.Ventanas.Widgets.targetaTarea import tareaTarget


class WidObjetivos(QWidget):
    def __init__(self, historial):
        super().__init__()
        self.historial = historial

        objetivoslayout = QVBoxLayout(self)
        objetivoslayout.setContentsMargins(0, 0, 15, 0)
        objetivoslayout.setSpacing(15)

        frameObjetivos = QFrame()
        layout = QVBoxLayout(frameObjetivos)
        layout.setContentsMargins(24, 24, 24, 24)

        etiqueta = QLabel("Objetivos")
        etiqueta.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(etiqueta)

        entrada = QHBoxLayout()
        self.objetivo = QLineEdit()
        self.objetivo.setPlaceholderText("Describe tu objetivo")
        self.objetivo.setAccessibleName("Nuevo objetivo")
        self.objetivo.setMaxLength(160)
        self.objetivo.returnPressed.connect(self.agregar_objetivo)
        agregar = QPushButton("Agregar")
        agregar.clicked.connect(self.agregar_objetivo)
        entrada.addWidget(self.objetivo)
        entrada.addWidget(agregar)
        layout.addLayout(entrada)

        self.lista = QVBoxLayout()
        layout.addLayout(self.lista)
        layout.addStretch()
        objetivoslayout.addWidget(frameObjetivos)
        self.recargar()

    def agregar_objetivo(self):
        texto = self.objetivo.text().strip()
        if texto:
            self.historial.crear_objetivo(texto)
            self.objetivo.clear()
            self.recargar()

    def recargar(self):
        while self.lista.count():
            self.lista.takeAt(0).widget().deleteLater()
        for id_objetivo, texto, completado in self.historial.objetivos():
            tarjeta = tareaTarget(texto, id_objetivo, completado)
            tarjeta.estadoCambiado.connect(self.completar_objetivo)
            tarjeta.solicitudEliminar.connect(self.borrar_objetivo)
            self.lista.addWidget(tarjeta)

    def completar_objetivo(self, tarjeta, completado):
        self.historial.completar_objetivo(tarjeta.id_tarea, completado)

    def borrar_objetivo(self, tarjeta):
        self.historial.borrar_objetivo(tarjeta.id_tarea)
        self.lista.removeWidget(tarjeta)
        tarjeta.deleteLater()
