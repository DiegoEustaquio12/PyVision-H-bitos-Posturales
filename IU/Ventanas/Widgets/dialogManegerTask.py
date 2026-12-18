from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QDialog, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QScrollArea, QVBoxLayout, QWidget,
)

from IU.estilosProject import dialogSetTiempo


class CasillaTarea(QCheckBox):
    def hitButton(self, posicion):
        return self.rect().contains(posicion)


class dialogSelectTask(QDialog):
    def __init__(self, tareas_pendientes, parent=None, crear_tarea=None, seleccionadas=()):
        super().__init__(parent)

        self.checkboxs = {}
        self.sinAsignaciones = False #Bandera para distinguir el caso
        self.crear_tarea = crear_tarea
        self.setWindowTitle("Elegir tareas")
        self.setMinimumSize(380, 320)
        self.resize(520, 380)
        self.setStyleSheet(dialogSetTiempo)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(10)

        titulo = QLabel("Seleccionar tareas de la sesión")
        titulo.setObjectName("subtitle")
        layout.addWidget(titulo)

        self.scrollSeleccion = QScrollArea()
        self.contenidoScrollSeleccion = QWidget()
        self.contenidoLayout = QVBoxLayout(self.contenidoScrollSeleccion)
        self.contenidoLayout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.contenidoLayout.setSpacing(5)
        self.scrollSeleccion.setStyleSheet("""
            QScrollArea { border: 1px solid #3a3d42; border-radius: 10px; }
            QScrollArea > QWidget > QWidget { background: #242628; }
        """)
        self.vacio = QLabel("Todavía no hay tareas pendientes.")
        self.vacio.setWordWrap(True)
        self.contenidoLayout.addWidget(self.vacio)
        self.buttonAceptar = QPushButton()
        self.buttonAceptar.setDefault(True)
        self.buttonAceptar.setStyleSheet("""
            QPushButton:disabled { background: #30343b; color: #adb2bd; }
        """)
        self.buttonAceptar.clicked.connect(self.on_aceptar)

        for id_tarea, texto in tareas_pendientes:
            self.agregar_fila(id_tarea, texto, id_tarea in seleccionadas)

        self.scrollSeleccion.setWidget(self.contenidoScrollSeleccion)
        self.scrollSeleccion.setWidgetResizable(True)
        layout.addWidget(self.scrollSeleccion, 1)

        if self.crear_tarea is not None:
            entrada = QHBoxLayout()
            self.texto_tarea = QLineEdit()
            self.texto_tarea.setPlaceholderText("Nueva tarea")
            self.texto_tarea.setAccessibleName("Nueva tarea")
            self.texto_tarea.setMaxLength(160)
            self.buttonAgregar = QPushButton("Agregar tarea")
            self.buttonAgregar.setAutoDefault(False)
            self.buttonAgregar.setEnabled(False)
            self.texto_tarea.textChanged.connect(lambda texto: self.buttonAgregar.setEnabled(bool(texto.strip())))
            self.buttonAgregar.clicked.connect(self.crear_y_seleccionar)
            entrada.addWidget(self.texto_tarea, 1)
            entrada.addWidget(self.buttonAgregar)
            layout.addLayout(entrada)

        self.buttonNinguna = QPushButton("Continuar sin tareas")
        self.buttonNinguna.setAutoDefault(False)
        self.buttonNinguna.setStyleSheet("""
            QPushButton { background: #393d44; }
            QPushButton:hover { background: #4b5159; }
        """)
        self.buttonNinguna.clicked.connect(self.on_sinAsignacion)
        layout.addWidget(self.buttonAceptar)
        layout.addWidget(self.buttonNinguna)
        self.actualizar_aceptar()

    def agregar_fila(self, id_tarea, texto, seleccionada):
        casilla = CasillaTarea(texto.replace("&", "&&"))
        casilla.setAccessibleName(texto)
        casilla.setToolTip(texto)
        casilla.setCursor(Qt.CursorShape.PointingHandCursor)
        casilla.setChecked(seleccionada)
        casilla.setStyleSheet("""
            QCheckBox { color: #f0f1f3; padding: 7px; spacing: 9px; border: 1px solid transparent; }
            QCheckBox:hover, QCheckBox:checked { background: #303b39; border-radius: 8px; }
            QCheckBox:focus { border-color: #79aaff; border-radius: 8px; }
        """)
        casilla.toggled.connect(self.actualizar_aceptar)
        self.checkboxs[id_tarea] = casilla
        self.contenidoLayout.addWidget(casilla)
        casilla.show()
        self.vacio.hide()
        return casilla

    def crear_y_seleccionar(self):
        texto = self.texto_tarea.text().strip()
        if texto:
            casilla = self.agregar_fila(self.crear_tarea(texto), texto, True)
            self.texto_tarea.clear()
            self.contenidoLayout.activate()
            self.scrollSeleccion.ensureWidgetVisible(casilla)
            self.actualizar_aceptar()

    def tareas_seleccionadas(self):
        return [id_tarea for id_tarea, casilla in self.checkboxs.items() if casilla.isChecked()]

    def actualizar_aceptar(self):
        cantidad = len(self.tareas_seleccionadas())
        self.buttonAceptar.setEnabled(cantidad > 0)
        self.buttonAceptar.setText(f"Confirmar selección ({cantidad})" if cantidad else "Selecciona una tarea")

    def on_aceptar(self):
        if self.tareas_seleccionadas():
            self.accept()

    def on_sinAsignacion(self):
        self.sinAsignaciones = True
        self.accept()


#app = QApplication(sys.argv)
#dialogo = dialogSelectTask()
#dialogo.exec()
