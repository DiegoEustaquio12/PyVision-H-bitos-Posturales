from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QFrame, QVBoxLayout, QLabel, QLineEdit, QPushButton


class WidUsers(QWidget):
    def __init__(self, historial):
        super().__init__()
        self.historial = historial

        userlayout = QVBoxLayout(self)
        userlayout.setContentsMargins(0, 0, 15, 0)
        userlayout.setSpacing(15)

        frameUser = QFrame()
        layout = QVBoxLayout(frameUser)
        layout.setContentsMargins(24, 24, 24, 24)

        etiqueta = QLabel("Perfil local")
        etiqueta.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(etiqueta)

        self.nombre = QLineEdit(historial.preferencia("nombre", ""))
        self.nombre.setMaxLength(80)
        self.nombre.setPlaceholderText("Nombre")
        self.nombre.setAccessibleName("Nombre del perfil")
        self.nombre.returnPressed.connect(self.guardar_perfil)
        layout.addWidget(self.nombre)

        guardar = QPushButton("Guardar")
        guardar.clicked.connect(self.guardar_perfil)
        layout.addWidget(guardar)
        self.estado = QLabel()
        self.nombre.textEdited.connect(self.estado.clear)
        layout.addWidget(self.estado)

        layout.addStretch()
        userlayout.addWidget(frameUser)

    def guardar_perfil(self):
        nombre = self.nombre.text().strip()
        self.historial.guardar_preferencia("nombre", nombre)
        self.nombre.setText(nombre)
        self.estado.setText("Perfil guardado.")
