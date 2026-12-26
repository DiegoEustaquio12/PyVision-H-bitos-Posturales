from pathlib import Path
import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QHBoxLayout, QVBoxLayout, QFrame, QLabel, QPushButton, QStackedWidget)
from PySide6.QtGui import (QPixmap, QIcon)
from PySide6.QtCore import (
    Qt, QSize, QPropertyAnimation, QParallelAnimationGroup, QEasingCurve
)

_IU_DIR = Path(__file__).resolve().parent
_ROOT_DIR = _IU_DIR.parent
if str(_ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(_ROOT_DIR))

from IU.estilosProject import *
from IU.Ventanas.WEstadisticas import WidEstadisticas
from IU.Ventanas.WDashboard import WidDashboard
from IU.Ventanas.WObjetivos import WidObjetivos
from IU.Ventanas.WConsejos import WidConsejos
from IU.Ventanas.WUsers import WidUsers
from IU.Ventanas.WConfig import WidConfiguracion

PICTURES_DIR = _IU_DIR / "pictures"


class PyVisionWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(" ")
        self.setWindowIcon(QIcon(str(PICTURES_DIR / "logoLab.svg")))
        self.setMinimumSize(1170, 750)
        self.setStyleSheet(estilo1)
        self._sidebar_expanded = False
        self._anim_group = None

        # Widget central
        central = QWidget(objectName="main")
        self.setCentralWidget(central)

        # Layout raíz: horizontal (sidebar | contenido)
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(5, 10, 0, 15)
        root_layout.setSpacing(10)

        # --- Frame 1: Sidebar ---
        self.sidebar = QFrame(objectName="Sidebar")
        self.sidebar.setMaximumWidth(60)
        self.sidebar.setMinimumWidth(60)

        self.sidebarLayout = QVBoxLayout()

        self._logo_pixmap = QPixmap(str(PICTURES_DIR / "logo3.png"))
        self.logo = QLabel()
        self.logo.setStyleSheet(imagenes)
        if not self._logo_pixmap.isNull():
            self.logo.setPixmap(self._logo_pixmap.scaled(
                100, 100,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))
        self.logo.setFixedHeight(60)

        buttonToggle = QPushButton()
        buttonDash = QPushButton("    Dashboard")
        buttonEstadisticas = QPushButton("    Estadísticas")
        buttonObjetivos = QPushButton("    Objetivos")
        buttonConsejos = QPushButton("    Consejos")
        buttonUsuarios = QPushButton("    Usuarios")
        buttonConfiguracion = QPushButton("    Configuración")

        self.sidebarLayout.addWidget(
            self.logo,
            alignment=Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
        )

        botonesLayout = [
            buttonToggle, buttonDash, buttonEstadisticas, buttonObjetivos,
            buttonConsejos, buttonUsuarios, buttonConfiguracion,
        ]

        buttonToggle.setIcon(QIcon(str(PICTURES_DIR / "column.svg")))
        buttonDash.setIcon(QIcon(str(PICTURES_DIR / "dash.svg")))
        buttonEstadisticas.setIcon(QIcon(str(PICTURES_DIR / "statistics.svg")))
        buttonObjetivos.setIcon(QIcon(str(PICTURES_DIR / "goals.svg")))
        buttonConsejos.setIcon(QIcon(str(PICTURES_DIR / "health.svg")))
        buttonUsuarios.setIcon(QIcon(str(PICTURES_DIR / "users.svg")))
        buttonConfiguracion.setIcon(QIcon(str(PICTURES_DIR / "settings.svg")))

        for i in botonesLayout:
            i.setStyleSheet(buttonSide)
            i.setIconSize(QSize(24, 24))
        buttonToggle.clicked.connect(self.moveToggle)

        self.sidebarLayout.addWidget(buttonToggle, alignment=Qt.AlignmentFlag.AlignRight)
        self.sidebarLayout.addSpacing(10)
        self.sidebarLayout.addWidget(buttonDash)
        self.sidebarLayout.addSpacing(10)
        self.sidebarLayout.addWidget(buttonEstadisticas)
        self.sidebarLayout.addStretch()
        self.sidebarLayout.addWidget(buttonConfiguracion)

        self.sidebar.setLayout(self.sidebarLayout)

        # --- Contenido derecho: vertical (frame2 arriba | frames 3+4 abajo) ---
        self.pilaFrames = QStackedWidget(objectName="pila")

        self.ventanaDashboard = WidDashboard()
        self.ventanaEstadisticas = WidEstadisticas()
        self.ventanaEstadisticas.set_contador_postura(self.ventanaDashboard.contador_postura)
        self.ventanaObjetivos = WidObjetivos()
        self.ventanaConsejos = WidConsejos()
        self.ventanaUsuarios = WidUsers()
        self.ventanaConfiguracion = WidConfiguracion()

        self.pilaFrames.addWidget(self.ventanaDashboard)
        self.pilaFrames.addWidget(self.ventanaEstadisticas)
        self.pilaFrames.addWidget(self.ventanaObjetivos)
        self.pilaFrames.addWidget(self.ventanaConsejos)
        self.pilaFrames.addWidget(self.ventanaUsuarios)
        self.pilaFrames.addWidget(self.ventanaConfiguracion)

        root_layout.addWidget(self.sidebar)
        root_layout.addWidget(self.pilaFrames)

        buttonDash.clicked.connect(lambda: self.cambiarVentana(0))
        buttonEstadisticas.clicked.connect(lambda: self.cambiarVentana(1))
        buttonObjetivos.clicked.connect(lambda: self.cambiarVentana(2))
        buttonConsejos.clicked.connect(lambda: self.cambiarVentana(3))
        buttonUsuarios.clicked.connect(lambda: self.cambiarVentana(4))
        buttonConfiguracion.clicked.connect(lambda: self.cambiarVentana(5))

    def moveToggle(self):
        if self._anim_group is not None and self._anim_group.state() == QParallelAnimationGroup.State.Running:
            self._anim_group.stop()

        self._sidebar_expanded = not self._sidebar_expanded
        ancho_actual = self.sidebar.width()
        ancho_fin = 210 if self._sidebar_expanded else 60

        if not self._logo_pixmap.isNull():
            tam_logo = 150 if self._sidebar_expanded else 100
            self.logo.setPixmap(self._logo_pixmap.scaled(
                tam_logo, tam_logo,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))

        self.anim_min = QPropertyAnimation(self.sidebar, b"minimumWidth")
        self.anim_min.setDuration(250)
        self.anim_min.setStartValue(ancho_actual)
        self.anim_min.setEndValue(ancho_fin)
        self.anim_min.setEasingCurve(QEasingCurve.Type.InOutCubic)

        self.anim_max = QPropertyAnimation(self.sidebar, b"maximumWidth")
        self.anim_max.setDuration(250)
        self.anim_max.setStartValue(ancho_actual)
        self.anim_max.setEndValue(ancho_fin)
        self.anim_max.setEasingCurve(QEasingCurve.Type.InOutCubic)

        self._anim_group = QParallelAnimationGroup(self)
        self._anim_group.addAnimation(self.anim_min)
        self._anim_group.addAnimation(self.anim_max)
        self._anim_group.start()

    def cambiarVentana(self, indice):
        self.pilaFrames.setCurrentIndex(indice)

    def closeEvent(self, event):
        self.ventanaDashboard.desactivar_camara()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PyVisionWindow()
    window.show()
    sys.exit(app.exec())
