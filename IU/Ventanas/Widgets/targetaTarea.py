from IU.recursos import recurso
from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QCheckBox, QFrame, QPushButton, QSizePolicy
from PySide6.QtGui import QIcon
from IU.Ventanas.Widgets.Style.styles import (estilo_tarea_normal,
    estilo_tarea_en_sesion,
    estilo_tarea_completada,
    estilo_label_normal,
    estilo_label_completada)

class tareaTarget(QFrame):

    estadoCambiado = Signal(object, bool)
    solicitudEliminar = Signal(object)
    contador_id = 0

    def __init__(self, texto="No Asignada", id_tarea=None, completada=False):
        super().__init__()

        if id_tarea is None:
            tareaTarget.contador_id += 1
            id_tarea = tareaTarget.contador_id
        self.id_tarea = id_tarea

        self.completada = bool(completada)
        self.en_sesion = False

        self.setStyleSheet('''
        QFrame{
        background-color: rgba(255,255,255,40);
        border: 1px solid rgba(255,255,255,80);
        border-radius: 14px;
        
         }
         
         QFrame:hover {
         background-color: rgba(255,255,255,60);
         }
        ''')


        self.setMaximumHeight(40)

        self.tareasLayout = QHBoxLayout(self)
        self.tareasLayout.setContentsMargins(15,3,10,3)

        self.trabajoLabel = QLabel(texto)
        self.trabajoLabel.setTextFormat(Qt.TextFormat.PlainText)
        self.trabajoLabel.setToolTip(texto)
        self.trabajoLabel.setMinimumWidth(0)
        self.trabajoLabel.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.trabajoLabel.setStyleSheet('''
        font-size:12px;
        border-color: transparent;
        font-weight:bold;
        background-color: transparent;
        
        ''')
        self.checkTrabajo = QCheckBox()
        self.checkTrabajo.setChecked(self.completada)
        self.checkTrabajo.setAccessibleName(f"Completar {texto}")


        self.iconNormal = QIcon(recurso("pictures/delete.svg"))
        self.iconHover = QIcon(recurso("pictures/deleteRed.svg"))


        self.deleteButton = QPushButton()
        self.deleteButton.setIcon(self.iconNormal)
        self.deleteButton.setAccessibleName(f"Eliminar {texto}")
        self.deleteButton.setIconSize(QSize(17, 17))
        self.deleteButton.setFixedWidth(28)
        self.deleteButton.setFixedHeight(28)
        self.deleteButton.enterEvent = lambda e: self.deleteButton.setIcon(self.iconHover)
        self.deleteButton.leaveEvent = lambda e: self.deleteButton.setIcon(self.iconNormal)

        self.deleteButton.setStyleSheet('''
        QPushButton {
        background-color: transparent;
        border: none;
        }
        QPushButton:hover {
        background-color: transparent;
        border: none;
        }
        ''')



        self.tareasLayout.addWidget(self.trabajoLabel, 1)
        self.tareasLayout.addWidget(self.checkTrabajo)
        self.tareasLayout.addWidget(self.deleteButton)

        self.checkTrabajo.stateChanged.connect(self._checkbox_cambiado)
        self.deleteButton.clicked.connect(self.eliminarTarea)
        self.actualizarEstilo()

    def marcar_en_sesion(self, activo: bool):
        self.en_sesion = activo
        self.actualizarEstilo()

    def _checkbox_cambiado(self, state):
        self.completada = bool(state)
        self.estadoCambiado.emit(self, self.completada)
        self.actualizarEstilo()

    def actualizarEstilo(self):
        if self.completada:
            self.trabajoLabel.setStyleSheet(estilo_label_completada())
            self.setStyleSheet(estilo_tarea_completada())
        elif self.en_sesion:
            self.trabajoLabel.setStyleSheet(estilo_label_normal())
            self.setStyleSheet(estilo_tarea_en_sesion())
        else:
            self.trabajoLabel.setStyleSheet(estilo_label_normal())
            self.setStyleSheet(estilo_tarea_normal())

    def eliminarTarea(self):
        self.solicitudEliminar.emit(self)



