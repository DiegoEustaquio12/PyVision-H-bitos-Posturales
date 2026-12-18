from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QDialog,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QMessageBox,
    QAbstractSpinBox
)
import sys
from PySide6.QtWidgets import QApplication
from IU.estilosProject import dialogSetTiempo



class dialogNewTime(QDialog):

    def __init__(self, parent=None, trabajo=25 * 60, descanso=5 * 60, nombre='', en_marcha=False):
        super().__init__(parent)

        self.nombreSet = None
        self.setTrabajo = None
        self.setDescanso = None

        self.setWindowTitle("Personalizar tiempos")
        self.setMinimumWidth(370)

        self.setStyleSheet(dialogSetTiempo)

        mainLayout = QVBoxLayout(self)
        mainLayout.setContentsMargins(25, 20, 25, 20)
        mainLayout.setSpacing(12)

        # ------------------------
        # Título
        # ------------------------

        lblTitle = QLabel("Personalizar tiempos")
        lblTitle.setObjectName("title")
        lblTitle.setAlignment(Qt.AlignCenter)

        mainLayout.addWidget(lblTitle)

        linea = QFrame()
        linea.setFrameShape(QFrame.Shape.HLine)
        linea.setFrameShadow(QFrame.Shadow.Sunken)
        linea.setFixedHeight(2)
        linea.setStyleSheet("""
                QFrame{
                    background-color: #2F6FE5;
                    border-color: #2F6FE5;
                }
                """)
        mainLayout.addWidget(linea)

        # ------------------------
        # Nombre
        # ------------------------

        lblNombre = QLabel(objectName = "subtitle")
        lblNombre.setText("Nombre del temporizador")

        self.txtNombre = QLineEdit()
        self.txtNombre.setText(nombre)
        self.txtNombre.setPlaceholderText("Opcional")
        self.txtNombre.setMaxLength(60)
        lblNombre.setBuddy(self.txtNombre)

        mainLayout.addWidget(lblNombre)
        mainLayout.addWidget(self.txtNombre)

        # ------------------------
        # Trabajo
        # ------------------------

        lblTrabajo = QLabel(objectName = "subtitle")
        lblTrabajo.setText("Tiempo de trabajo")

        gridTrabajo = QGridLayout()

        self.spMinTrabajo = QSpinBox()
        self.spMinTrabajo.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.spMinTrabajo.setAccessibleName("Minutos de trabajo")
        self.spMinTrabajo.setKeyboardTracking(False)
        self.spMinTrabajo.setRange(0, 999)
        self.spMinTrabajo.setValue(trabajo // 60)

        self.spSegTrabajo = QSpinBox()
        self.spSegTrabajo.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.spSegTrabajo.setAccessibleName("Segundos de trabajo")
        self.spSegTrabajo.setKeyboardTracking(False)
        self.spSegTrabajo.setRange(0, 59)
        self.spSegTrabajo.setValue(trabajo % 60)

        gridTrabajo.addWidget(self.spMinTrabajo, 0, 0)
        gridTrabajo.addWidget(self.spSegTrabajo, 0, 1)

        lblMin = QLabel()
        lblMin.setText("Minutos")
        lblMin.setAlignment(Qt.AlignmentFlag.AlignRight)

        lblSeg = QLabel("Segundos")
        lblSeg.setAlignment(Qt.AlignmentFlag.AlignRight)

        gridTrabajo.addWidget(lblMin, 1, 0)
        gridTrabajo.addWidget(lblSeg, 1, 1)

        mainLayout.addWidget(lblTrabajo)
        mainLayout.addLayout(gridTrabajo)

        # ------------------------
        # Descanso
        # ------------------------

        lblDescanso = QLabel(objectName = "subtitle")
        lblDescanso.setText("Tiempo de descanso")
        gridDescanso = QGridLayout()

        self.spMinDescanso = QSpinBox()
        self.spMinDescanso.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.spMinDescanso.setAccessibleName("Minutos de descanso")
        self.spMinDescanso.setKeyboardTracking(False)
        self.spMinDescanso.setRange(0, 999)
        self.spMinDescanso.setValue(descanso // 60)

        self.spSegDescanso = QSpinBox()
        self.spSegDescanso.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.spSegDescanso.setAccessibleName("Segundos de descanso")
        self.spSegDescanso.setKeyboardTracking(False)
        self.spSegDescanso.setRange(0, 59)
        self.spSegDescanso.setValue(descanso % 60)

        gridDescanso.addWidget(self.spMinDescanso, 0, 0)
        gridDescanso.addWidget(self.spSegDescanso, 0, 1)

        lblMin2 = QLabel("Minutos")
        lblMin2.setAlignment(Qt.AlignmentFlag.AlignRight)

        lblSeg2 = QLabel("Segundos")
        lblSeg2.setAlignment(Qt.AlignmentFlag.AlignRight)

        gridDescanso.addWidget(lblMin2, 1, 0)
        gridDescanso.addWidget(lblSeg2, 1, 1)

        mainLayout.addWidget(lblDescanso)
        mainLayout.addLayout(gridDescanso)

        indicacion = QLabel("Deja el descanso en 0:00 para omitirlo.")
        indicacion.setWordWrap(True)
        mainLayout.addWidget(indicacion)
        if en_marcha:
            cambio = QLabel("Al aplicar, empieza un nuevo bloque de trabajo dentro de la misma sesión.")
            cambio.setWordWrap(True)
            mainLayout.addWidget(cambio)

        # ------------------------
        # Botón
        # ------------------------

        self.btnAgregar = QPushButton("Guardar y aplicar")
        self.btnAgregar.setCursor(Qt.PointingHandCursor)

        self.btnAgregar.clicked.connect(self.accept)

        cancelar = QPushButton("Cancelar")
        cancelar.setAutoDefault(False)
        cancelar.clicked.connect(self.reject)
        botones = QHBoxLayout()
        botones.addWidget(cancelar)
        botones.addWidget(self.btnAgregar)
        self.btnAgregar.setDefault(True)
        mainLayout.addLayout(botones)

    @property
    def nombreTemporizador(self) -> str:
        return self.txtNombre.text().strip()

    @property
    def minTrabajo(self) -> int:
        return self.spMinTrabajo.value()

    @property
    def segTrabajo(self) -> int:
        return self.spSegTrabajo.value()

    @property
    def minDescanso(self) -> int:
        return self.spMinDescanso.value()

    @property
    def segDescanso(self) -> int:
        return self.spSegDescanso.value()

    def accept(self):
        for campo in (self.spMinTrabajo, self.spSegTrabajo, self.spMinDescanso, self.spSegDescanso):
            if not campo.hasAcceptableInput():
                campo.setFocus()
                return
            campo.interpretText()

        trabajo = self.minTrabajo * 60 + self.segTrabajo
        # Validar tiempo de trabajo
        if trabajo == 0:
            QMessageBox.warning(self, "Tiempo inválido", "El tiempo de trabajo debe durar al menos un segundo.")
            self.spMinTrabajo.setFocus()
            return

        # Validar tiempo de descanso
        descanso = self.minDescanso * 60 + self.segDescanso

        # Validar nombre
        nombre = self.nombreTemporizador or f"{self.minTrabajo}:{self.segTrabajo:02d} / {self.minDescanso}:{self.segDescanso:02d}"

        #all correct
        self.setTrabajo = trabajo
        self.setDescanso = descanso
        self.nombreSet = nombre
        super().accept()


#app = QApplication(sys.argv)
#dialogo = dialogNewTime()
#dialogo.exec()
