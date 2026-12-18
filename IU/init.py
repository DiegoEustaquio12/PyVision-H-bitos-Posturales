from IU.recursos import recurso
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QHBoxLayout, QVBoxLayout, QFrame, QLabel, QToolButton, QStackedWidget, QScrollArea)
from PySide6.QtGui import (QPixmap, QIcon, QColor)
from PySide6.QtCore import Qt, QSize, QPropertyAnimation, QEasingCurve
import sys
from IU.estilosProject import estilo1, imagenes, buttonSide
from IU.Ventanas.WEstadisticas import WidEstadisticas
from IU.Ventanas.WDashboard import WidDashboard
from IU.Ventanas.WObjetivos import WidObjetivos
from IU.Ventanas.WConsejos import WidConsejos
from IU.Ventanas.WUsers import WidUsers
from IU.Ventanas.WConfig import WidConfiguracion
from secciones.historial import Historial


class PyVisionWindow(QMainWindow):
    def __init__(self, historial=None):
        super().__init__()
        self.setWindowTitle("PyVision")
        self.historial = historial if historial is not None else Historial()
        self.setWindowIcon(QIcon(recurso("pictures/logoLab.svg")))
        self.setMinimumSize(620, 420)
        disponible = QApplication.primaryScreen().availableGeometry()
        self.resize(min(1170, disponible.width() - 30), min(750, disponible.height() - 40))
        self.setStyleSheet(estilo1)

        # Widget central
        central = QWidget(objectName = "main")
        self.setCentralWidget(central)

        # Layout raíz: horizontal (sidebar | contenido)
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(5, 10, 0, 15)
        root_layout.setSpacing(10)

        # --- Frame 1: Sidebar ---
        self.sidebar = QFrame(objectName = "Sidebar")
        self.sidebar.setMaximumWidth(60)
        self.sidebar.setMinimumWidth(60)


        self.sidebarLayout = QVBoxLayout()
        self.sidebarLayout.setContentsMargins(7, 8, 7, 8)
        self.sidebarLayout.setSpacing(5)
        self._menu_expandido = False
        #self.sidebarLayout.setContentsMargins(0,0,0,0)


        self.logo = QLabel()
        self.logo.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.logo.setStyleSheet(imagenes)
        self._logo = QPixmap(recurso("pictures/logo3.png"))
        self.logo.setFixedHeight(60)
        self._actualizar_logo()

        #self.logo.setScaledContents(True)
        buttonToggle = QToolButton()
        buttonToggle.setAccessibleName("Expandir o contraer menú")
        buttonToggle.setToolTip(buttonToggle.accessibleName())
        buttonToggle.setIcon(QIcon(recurso("pictures/column.svg")))
        buttonToggle.setStyleSheet(buttonSide)
        buttonToggle.setIconSize(QSize(23, 23))
        buttonToggle.setMinimumHeight(38)

        buttonDash = self._boton_navegacion("Dashboard", "dash.svg")
        buttonEstadisticas = self._boton_navegacion("Estadísticas", "statistics.svg")
        buttonObjetivos = self._boton_navegacion("Objetivos", "goals.svg")
        buttonConsejos = self._boton_navegacion("Consejos", "health.svg")
        buttonUsuarios = self._boton_navegacion("Usuarios", "users.svg")
        buttonConfiguracion = self._boton_navegacion("Configuración", "settings.svg")

        self._botones_navegacion = (
            buttonDash, buttonEstadisticas, buttonObjetivos, buttonConsejos, buttonUsuarios, buttonConfiguracion
        )
        self.sidebarLayout.addWidget(self.logo, alignment=Qt.AlignHCenter | Qt.AlignTop)
        buttonToggle.clicked.connect(self.moveToggle)

        self.sidebarLayout.addWidget(buttonToggle)
        self.sidebarLayout.addWidget(buttonDash)
        #self.sidebarLayout.addSpacing(60)
        self.sidebarLayout.addWidget(buttonEstadisticas)
        #self.sidebarLayout.addSpacing(10)
        #self.sidebarLayout.addWidget(buttonObjetivos)
        self.sidebarLayout.addWidget(buttonObjetivos)
        #self.sidebarLayout.addSpacing(10)
        #self.sidebarLayout.addWidget(buttonConsejos)
        self.sidebarLayout.addWidget(buttonConsejos)
        self.sidebarLayout.addStretch()
        #self.sidebarLayout.addWidget(buttonUsuarios)
        self.sidebarLayout.addWidget(buttonUsuarios)
        self.sidebarLayout.addWidget(buttonConfiguracion)



        self.sidebar.setLayout(self.sidebarLayout)


        # --- Contenido derecho: vertical (frame2 arriba | frames 3+4 abajo) ---

        self.pilaFrames = QStackedWidget(objectName="pila")


        self.ventanaDashboard = WidDashboard(self.historial)
        self.ventanaEstadisticas = WidEstadisticas(self.historial, self.ventanaDashboard)
        self.ventanaObjetivos = WidObjetivos(self.historial)
        self.ventanaConsejos = WidConsejos()
        self.ventanaUsuarios = WidUsers(self.historial)
        self.ventanaConfiguracion = WidConfiguracion(self.historial, self.ventanaDashboard)

        for pagina in (self.ventanaDashboard, self.ventanaEstadisticas, self.ventanaObjetivos,
                       self.ventanaConsejos, self.ventanaUsuarios, self.ventanaConfiguracion):
            scroll = QScrollArea()
            scroll.setFrameShape(QFrame.Shape.NoFrame)
            scroll.setWidgetResizable(True)
            scroll.setWidget(pagina)
            self.pilaFrames.addWidget(scroll)

        root_layout.addWidget(self.sidebar)
        root_layout.addWidget(self.pilaFrames)

        buttonDash.clicked.connect(lambda: self.cambiarVentana(0))
        buttonEstadisticas.clicked.connect(lambda: self.cambiarVentana(1))
        buttonObjetivos.clicked.connect(lambda: self.cambiarVentana(2))
        buttonConsejos.clicked.connect(lambda: self.cambiarVentana(3))
        buttonUsuarios.clicked.connect(lambda: self.cambiarVentana(4))
        buttonConfiguracion.clicked.connect(lambda: self.cambiarVentana(5))


    def _boton_navegacion(self, texto, archivo):
        boton = QToolButton()
        boton.setText(f"  {texto}")
        boton.setAccessibleName(texto)
        boton.setToolTip(texto)
        boton.setIcon(QIcon(recurso(f"pictures/{archivo}")))
        boton.setIconSize(QSize(23, 23))
        boton.setMinimumHeight(38)
        boton.setStyleSheet(buttonSide)
        return boton

    def moveToggle(self):
        self._menu_expandido = not self._menu_expandido
        ancho = self.sidebar.width()
        destino = 210 if self._menu_expandido else 60
        if hasattr(self, "anim_min"):
            self.anim_min.stop()
            self.anim_max.stop()
        if not self._menu_expandido:
            self._actualizar_menu()

        self.anim_min = QPropertyAnimation(self.sidebar, b"minimumWidth")
        self.anim_max = QPropertyAnimation(self.sidebar, b"maximumWidth")
        for animacion in (self.anim_min, self.anim_max):
            animacion.setDuration(250)
            animacion.setStartValue(ancho)
            animacion.setEndValue(destino)
            animacion.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self.anim_max.finished.connect(self._actualizar_menu)
        self.anim_min.start()
        self.anim_max.start()

    def _actualizar_menu(self):
        estilo = Qt.ToolButtonStyle.ToolButtonTextBesideIcon if self._menu_expandido else Qt.ToolButtonStyle.ToolButtonIconOnly
        for boton in self._botones_navegacion:
            boton.setToolButtonStyle(estilo)
        self._actualizar_logo()

    def _actualizar_logo(self):
        lado = 150 if self._menu_expandido else 100
        self.logo.setFixedWidth(150 if self._menu_expandido else 34)
        self.logo.setPixmap(self._logo.scaled(lado, lado, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def cambiarVentana(self, indice):
        self.pilaFrames.setCurrentIndex(indice)



    def closeEvent(self, event):
        self.ventanaDashboard.desactivar_camara()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("PyVision")
    app.setApplicationDisplayName("PyVision")
    window = PyVisionWindow()
    app.aboutToQuit.connect(window.ventanaDashboard.desactivar_camara)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
