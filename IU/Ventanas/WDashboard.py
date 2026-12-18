from IU.recursos import recurso
from PySide6.QtCore import Qt, QSize, QUrl, Signal, Slot, QTimer
from PySide6.QtGui import QAction, QIcon, QPixmap, QColor, QImage, QDesktopServices
from PySide6.QtWidgets import QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea, QPushButton, QMenu, \
    QSizePolicy, QComboBox, QDialog, QGraphicsDropShadowEffect
from IU.estilosProject import *
from IU.Ventanas.Widgets.BarProgressCircle import WidgetCirculo
from IU.Ventanas.Widgets.targetaTarea import tareaTarget
from IU.Ventanas.Widgets.dialogoTarea import dialogoNuevaTarea
from IU.Ventanas.Widgets.dialogNewSetTime import dialogNewTime
from IU.Ventanas.Widgets.structureTime import ContadorPostura
from PySide6.QtSvgWidgets import QSvgWidget
from IU.Ventanas.Widgets.dialogManegerTask import dialogSelectTask

from IU.GUI.camaraPermisos import PermisoCamara
from IU.GUI.visionWorker1 import VisionWorker
from IU.GUI import visonAdapter
from time import monotonic
from PySide6.QtMultimedia import QSoundEffect
from enum import Enum, auto


from IU.Ventanas.sessionStats import ResumenSesion
from datetime import datetime



class EstadoApp(Enum):
    INACTIVO = auto()
    LIBRE = auto()
    EN_SESION = auto()


class WidDashboard(QWidget):
    sesion_guardada = Signal()

    def __init__(self, historial):
        super().__init__()

        self.historial = historial
        self._estado_app = EstadoApp.INACTIVO
        self._sesion_tareas = set()
        self._sesion_completadas = set()
        self._sesion_fecha_inicio = None
        self._tramo_inicio = None
        self._duracion_acumulada = 0.0
        self._sonido_activo = historial.preferencia("sonido", True)
        self._usar_camara = historial.preferencia("camara", False)
        self._dispositivo_camara = historial.preferencia("dispositivo_camara", None)
        self._cerrado = False
        self._limite_reconexion = None
        self._reconexion_camara = QTimer(self)
        self._reconexion_camara.setInterval(100)
        self._reconexion_camara.timeout.connect(self._esperar_reconexion)
        self._record_previo = historial.racha_maxima()


        self.ciclosTerminados = 0

        self._sonido_alerta = QSoundEffect(self)
        ruta_wav = recurso("sounds/errorSound.wav")
        self._sonido_alerta.setSource(QUrl.fromLocalFile(ruta_wav))
        self._sonido_alerta.setLoopCount(QSoundEffect.Loop.Infinite.value)
        self._sonido_alerta.setVolume(1)

        self._estado_anterior = None

        self._sonido_ausencia = QSoundEffect(self)
        ruta_wav_2 = recurso("sounds/sindeteccion1.wav")
        self._sonido_ausencia.setSource(QUrl.fromLocalFile(ruta_wav_2))
        self._sonido_ausencia.setLoopCount(QSoundEffect.Loop.Infinite.value)
        self._sonido_ausencia.setVolume(1)



        right_layout = QVBoxLayout(self)
        right_layout.setContentsMargins(0, 0, 15, 0)
        right_layout.setSpacing(15)

        # Frame 2: Estatus + Cámara
        frame_status = QFrame()

        layoutSuperior = QHBoxLayout(frame_status)
        layoutSuperior.setContentsMargins(9, 15, 20, 15)
        #layoutSuperior.setSpacing(10)

        frameDetect = QFrame(objectName = "frameInterno")
        layoutDetect = QVBoxLayout(frameDetect)
        layoutDetect.setContentsMargins(12, 15, 18, 10)



        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)  # Qué tan difuminada
        shadow.setOffset(0, 6)  # x, y
        shadow.setColor(QColor(0, 0, 0, 120))
        frameDetect.setGraphicsEffect(shadow)
        frameDetect.graphicsEffect()

        self.estatusTxt = QLabel()
        self.estatusTxt.setText("Esperando...")
        self.estatusTxt.setMinimumHeight(38)
        self.estatusTxt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.estatusTxt.setStyleSheet("""
            background:#555;
            color:white;
            border-radius:20px;
            font-size:25px;
            font-weight:bold;
            """
            )


        widgetTiempos = QWidget()
        layoutTiempos = QHBoxLayout(widgetTiempos)
        layoutTiempos.setContentsMargins(0, 0, 0, 0)
        layoutTiempos.setSpacing(8)

        frameTiempo1=QFrame()
        frameTiempo1.setStyleSheet('''
        QFrame{
        background-color: #172928;
        border: 1px solid #1e5649;
        border-radius:20px;
         }
        ''')
        shadow2 = QGraphicsDropShadowEffect()
        shadow2.setBlurRadius(30)  # Qué tan difuminada
        shadow2.setOffset(0, 6)  # x, y
        shadow2.setColor(QColor(0, 50, 0, 120))

        frameTiempo1.setGraphicsEffect(shadow2)
        frameTiempo1.graphicsEffect()

        layoutFrame1 = QVBoxLayout(frameTiempo1)
        layoutFrame1.setContentsMargins(9, 6, 9, 6)
        layoutFrame1.setSpacing(3)

        frameTiempo2 =QFrame()
        frameTiempo2.setStyleSheet('''
        QFrame{
        background-color: #292021;
        border: 1px solid #61332e;
        border-radius:20px;
        }
        ''')

        shadow3 = QGraphicsDropShadowEffect()
        shadow3.setBlurRadius(30)  # Qué tan difuminada
        shadow3.setOffset(0, 6)  # x, y
        shadow3.setColor(QColor(50, 0, 0, 120))

        frameTiempo2.setGraphicsEffect(shadow3)
        frameTiempo2.graphicsEffect()

        layoutFrame2 = QVBoxLayout(frameTiempo2)
        layoutFrame2.setContentsMargins(9, 6, 9, 6)
        layoutFrame2.setSpacing(3)

        linea = QFrame()
        linea.setFrameShape(QFrame.Shape.HLine)
        linea.setFrameShadow(QFrame.Shadow.Sunken)
        linea.setFixedHeight(1)
        linea.setStyleSheet("""
        QFrame{
            background-color: #1e5649;
            border-color: transparent;
        }
        """)

        linea2 = QFrame()
        linea2.setFrameShape(QFrame.Shape.HLine)
        linea2.setFrameShadow(QFrame.Shadow.Sunken)
        linea2.setFixedHeight(1)
        linea2.setStyleSheet("""
         QFrame{
             background-color: #61332e;
             border-color: transparent;
         }
         """)

        linea3 = QFrame()
        linea3.setFrameShape(QFrame.Shape.VLine)
        linea3.setFrameShadow(QFrame.Shadow.Sunken)
        linea3.setFixedWidth(1)
        linea3.setStyleSheet("""
                 QFrame{
                     background-color: #dd9a3a;
                     border-color: transparent;
                 }
                 """)
        linea4 = QFrame()
        linea4.setFrameShape(QFrame.Shape.VLine)
        linea4.setFrameShadow(QFrame.Shadow.Sunken)
        linea4.setFixedWidth(1)
        linea4.setStyleSheet("""
                         QFrame{
                             background-color: #fdd502;
                             border-color: transparent;
                         }
                         """)
        widgetTiempo1 = QWidget()
        layoutIconString1 = QHBoxLayout(widgetTiempo1)
        layoutIconString1.setContentsMargins(0, 0, 0, 0)
        widgetTiempo1.setMinimumHeight(24)
        layoutIconString1.setSpacing(6)



        icon1 = QSvgWidget(recurso("pictures/posturaBuena.svg"))
        icon1.setFixedSize(22,22)

        postureGoodTxt1 = QLabel()
        postureGoodTxt1.setText("Buena Postura")
        postureGoodTxt1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        postureGoodTxt1.setStyleSheet(labelGood)

        layoutIconString1.addWidget(icon1)
        layoutIconString1.addWidget(postureGoodTxt1)


        self.postureGoodTxt2 = QLabel()
        self.postureGoodTxt2.setText("0:00")
        self.postureGoodTxt2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.postureGoodTxt2.setStyleSheet(contador1)


        layoutFrame1.addWidget(widgetTiempo1)
        layoutFrame1.addWidget(linea)
        layoutFrame1.addWidget(self.postureGoodTxt2)


        widgetTiempo2 = QWidget()
        layoutIconString2 = QHBoxLayout(widgetTiempo2)
        layoutIconString2.setContentsMargins(0, 0, 0, 0)
        widgetTiempo2.setMinimumHeight(24)
        layoutIconString2.setSpacing(6)


        icon2 = QSvgWidget(recurso("pictures/posturaMala.svg"))
        icon2.setFixedSize(22,22)

        postureBadTxt1 = QLabel()
        postureBadTxt1.setText("Mala Postura")
        postureBadTxt1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        postureBadTxt1.setStyleSheet(labelBad)

        layoutIconString2.addWidget(icon2)
        layoutIconString2.addWidget(postureBadTxt1)

        self.postureBadTxt2 = QLabel()
        self.postureBadTxt2.setText("0:00")
        self.postureBadTxt2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.postureBadTxt2.setStyleSheet(contador2)

        layoutFrame2.addWidget(widgetTiempo2)
        layoutFrame2.addWidget(linea2)
        layoutFrame2.addWidget(self.postureBadTxt2)

        layoutTiempos.addWidget(frameTiempo1)
        layoutTiempos.addWidget(frameTiempo2)

        frameRacha = QFrame()
        layoutRachaa = QHBoxLayout(frameRacha)

        frameRacha.setStyleSheet('''
                QFrame{
                background-color: black;
                border: None;
                border-radius:16px;
                }
                ''')
        shadowR = QGraphicsDropShadowEffect()
        shadowR.setBlurRadius(30)  # Qué tan difuminada
        shadowR.setOffset(0, 6)  # x, y
        shadowR.setColor(QColor(0, 0, 0, 120))
        frameRacha.setGraphicsEffect(shadowR)
        frameRacha.graphicsEffect()

        icon3 = QSvgWidget(recurso("pictures/rachaIcon.svg"))
        icon3.setFixedSize(22, 22)

        rachaTxt = QLabel()
        rachaTxt.setText("Racha")
        rachaTxt.setStyleSheet(labelRacha)
        rachaTxt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        #rachaTxt.setFixedWidth(300)


        self.rachaTxt2 = QLabel()
        self.rachaTxt2.setText("0:00")
        self.rachaTxt2.setStyleSheet(contador1)
        self.rachaTxt2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layoutRachaa.addSpacing(10)
        layoutRachaa.addWidget(icon3)

        layoutRachaa.addWidget(rachaTxt, stretch=1)
        layoutRachaa.addWidget(linea3)
        layoutRachaa.addStretch()
        layoutRachaa.addWidget(self.rachaTxt2, stretch=3)

        frameRecord = QFrame()
        layoutRecord = QHBoxLayout(frameRecord)

        frameRecord.setStyleSheet('''
                        QFrame{
                        background-color: black;
                        border: None;
                        border-radius:16px;
                        }
                        ''')
        shadowRec = QGraphicsDropShadowEffect()
        shadowRec.setBlurRadius(30)  # Qué tan difuminada
        shadowRec.setOffset(0, 6)  # x, y
        shadowRec.setColor(QColor(0, 0, 0, 120))
        frameRecord.setGraphicsEffect(shadowRec)
        frameRecord.graphicsEffect()

        icon4 = QSvgWidget(recurso("pictures/trophy.svg"))
        icon4.setFixedSize(22, 22)

        recordTxt = QLabel()
        recordTxt.setText("Tiempo mas alto")
        recordTxt.setStyleSheet(labelRecord)
        recordTxt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # rachaTxt.setFixedWidth(300)

        self.recordTxt2 = QLabel()
        self.recordTxt2.setText("0:00")
        self.recordTxt2.setStyleSheet(contador1)
        self.recordTxt2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.botonPrueba = QPushButton("Iniciar sesión")
        self.botonPrueba.clicked.connect(self.alternar_sesion)
        self.botonReintentar = QPushButton("Reintentar cámara")
        self.botonReintentar.setStyleSheet(botonSecion)
        self.botonReintentar.clicked.connect(self._reintentar_camara)
        self.botonCamara = QPushButton()
        self.botonCamara.setStyleSheet(botonSecion)
        self.botonCamara.clicked.connect(self._alternar_camara)
        self.botonReintentar.hide()
        self.setStyleSheet(botonSecion)



        layoutRecord.addSpacing(10)
        layoutRecord.addWidget(icon4)
        layoutRecord.addSpacing(14)
        layoutRecord.addWidget(recordTxt, stretch=1)
        layoutRecord.addSpacing(10)
        layoutRecord.addWidget(linea4)
        layoutRecord.addSpacing(20)
        layoutRecord.addWidget(self.recordTxt2, stretch=3)
        layoutRecord.addSpacing(20)




        layoutDetect.addWidget(self.estatusTxt, alignment= Qt.AlignmentFlag.AlignTop)
        layoutDetect.addSpacing(4)
        layoutDetect.addWidget(widgetTiempos)
        layoutDetect.addSpacing(4)
        layoutDetect.addWidget(frameRacha)
        layoutDetect.addSpacing(9)
        layoutDetect.addWidget(frameRecord)

        layoutDetect.addSpacing(10)
        layoutDetect.addWidget(self.botonPrueba)
        layoutDetect.addWidget(self.botonReintentar)
        layoutDetect.addWidget(self.botonCamara)
        self._actualizar_boton_camara()
        #layoutDetect.addWidget(timeSeccionTxt)
        #layoutDetect.addWidget(self.visionButton, alignment= Qt.AlignmentFlag.AlignLeft)



        frameVision = QFrame()
        frameVision.setStyleSheet("""
        QFrame{
        border-color: transparent;
        border-radius: 120px;
        }
        """)
        visionLayout = QVBoxLayout(frameVision)
        visionLayout.setContentsMargins(0, 0, 0, 0)

        shadowS = QGraphicsDropShadowEffect()
        shadowS.setBlurRadius(35)  # Qué tan difuminada
        shadowS.setOffset(0, 8)  # x, y
        shadowS.setColor(QColor(0,0, 0, 140))

        frameVision.setGraphicsEffect(shadowS)
        frameVision.graphicsEffect()



        #visonAdapter.iniciar_vision()

        self.labelCamara = QLabel()
        self.labelCamara.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.labelCamara.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.labelCamara.setMinimumSize(1, 1)  # evita que colapse a 0
        self._placeholder = QPixmap(recurso("pictures/placeholder.png"))
        self.labelCamara.setPixmap(self._placeholder.scaled(320, 180, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.labelCamara.setStyleSheet("""
                    background: black;
                    border-radius:20px;
                """)

        visionLayout.addWidget(self.labelCamara)

        self.vision_worker = None
        self.permiso_camara = PermisoCamara(self)
        self.permiso_camara.resuelto.connect(self._abrir_camara_con_permiso)
        self.contador_postura = ContadorPostura()

        #self.activar_vision()




        layoutSuperior.addWidget(frameDetect, stretch=5)
        layoutSuperior.addSpacing(15)
        layoutSuperior.addWidget(frameVision, stretch=6)

        # Fila inferior: Frame 3 + Frame 4 lado a lado
        bottom_widget = QWidget()
        bottom_layout = QHBoxLayout(bottom_widget)
        bottom_layout.setContentsMargins(0, 0, 0, 0)
        bottom_layout.setSpacing(10)

        frame_timer = QFrame()
        layoutTimer = QVBoxLayout(frame_timer)

        tareaTxt = QLabel("Tareas")
        tareaTxt.setStyleSheet('''
        QLabel{
        border: transparent;
        font-size: 20px;
        font-weight: bold;

        }
        
        ''')
        tareaTxt.setAlignment(Qt.AlignmentFlag.AlignLeft)
        tareaTxt.setContentsMargins(10, 0, 0, 0)

        self.scrollTareas = QScrollArea()
        self.contenidoScroll = QWidget()
        self.contenidoLayout = QVBoxLayout(self.contenidoScroll)

        self.contenidoLayout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scrollTareas.setStyleSheet('''
        QScrollArea {
    border: none;
    background: transparent;
}

QScrollArea > QWidget > QWidget {
    background: #1f1f1f;
    border-radius: 15px;
}

        ''')

        self.listaTareas = []



        for id_tarea, descripcion, completada in historial.tareas():
            self.agregar_tarjeta(id_tarea, descripcion, completada)

        self.scrollTareas.setWidget(self.contenidoScroll)
        self.scrollTareas.setWidgetResizable(True)
        self.scrollTareas.setMinimumHeight(84)



        botonTareaWidget = QWidget()
        layoutBotones = QHBoxLayout(botonTareaWidget)
        layoutBotones.setContentsMargins(6, 0, 6, 0)

        self.buttonAgregar = QPushButton("Agregar tarea")
        self.buttonAgregar.setStyleSheet(botonAgregar)
        self.buttonMarcar = QPushButton("Eliminar completadas")
        self.buttonMarcar.setStyleSheet(botonCompletar)
        layoutBotones.addWidget(self.buttonAgregar, stretch= 2)
        layoutBotones.addWidget(self.buttonMarcar, stretch= 3)

        self.buttonAgregar.clicked.connect(self.accionAgregarTarea)
        self.buttonMarcar.clicked.connect(self.accioneLimpiarCompletas)

        cabeceraTareas = QHBoxLayout()
        cabeceraTareas.addWidget(tareaTxt, 1)
        self.buttonElegirTareas = QPushButton("Elegir tareas")
        self.buttonElegirTareas.clicked.connect(self.editar_tareas_sesion)
        cabeceraTareas.addWidget(self.buttonElegirTareas)

        layoutTimer.addLayout(cabeceraTareas)
        layoutTimer.addWidget(botonTareaWidget)
        layoutTimer.addWidget(self.scrollTareas, 1)



        frame_prefs = QFrame()
        layoutPomodoro = QVBoxLayout(frame_prefs)

        self.progressTime = WidgetCirculo()
        self.progressTime.sonido_activo = self._sonido_activo
        self.progressTime.finished.connect(self.pomodoroTerminado)
        self.progressTime.cambioFase.connect(self.al_cambiar_fase)

        widgetStart = QWidget()
        layoutStart = QHBoxLayout(widgetStart)

        self.estatatusModo = QLabel()
        self.estatatusModo.setText("Trabajando")
        self.estatatusModo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.estatatusModo.setStyleSheet(modo1)

        shadowL2 = QGraphicsDropShadowEffect()
        shadowL2.setBlurRadius(30)  # Qué tan difuminada
        shadowL2.setOffset(0, 6)  # x, y
        shadowL2.setColor(QColor(0, 0, 0, 120))
        self.estatatusModo.setGraphicsEffect(shadowL2)
        self.estatatusModo.graphicsEffect()


        self.buttonStart = QPushButton()
        self.buttonStart.setAccessibleName("Iniciar temporizador")
        self.buttonStart.setMinimumSize(53, 37)
        self.buttonStart.setIcon(QIcon(recurso("pictures/play.svg")))
        self.buttonStart.setIconSize(QSize(21, 21))
        self.buttonStart.setStyleSheet(botonSecion)
        #self.buttonStart.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        self.buttonStart.clicked.connect(self.accionBotonPomodoro)

        self.buttonRefresh = QPushButton()
        self.buttonRefresh.setAccessibleName("Reiniciar temporizador")
        self.buttonRefresh.setToolTip("Reiniciar temporizador")
        self.buttonRefresh.setMinimumSize(53, 37)
        self.buttonRefresh.setIcon(QIcon(recurso("pictures/refresh.svg")))
        self.buttonRefresh.setIconSize(QSize(21, 21))
        self.buttonRefresh.setStyleSheet(botonSecion)
        #self.buttonRefresh.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        self.buttonRefresh.clicked.connect(self.accionBotonRefresh)
        self.buttonRefresh.setEnabled(False)



        layoutStart.addWidget(self.estatatusModo, stretch= 3)
        layoutStart.addWidget(self.buttonStart, stretch= 1)
        layoutStart.addWidget(self.buttonRefresh, stretch= 1)

        SelectModeBar = QWidget()
        layoutSelect = QHBoxLayout(SelectModeBar)


        self.buttonMode = QPushButton("Temporizadores", self)
        self.buttonMode.setAccessibleName("Elegir temporizador")
        self.buttonMode.setIcon(QIcon(recurso("pictures/menu.svg")))
        self.buttonMode.setIconSize(QSize(18, 18))
        self.buttonMode.setMinimumHeight(36)
        self.buttonMode.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        self.buttonMode.setStyleSheet(botonSecion + """
            QPushButton::menu-indicator { width: 0; }
        """)

        self.modoTxt = QLabel(self)
        self.modoTxt.setText("Modo")
        self.modoTxt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.modoTxt.setWordWrap(True)
        self.modoTxt.setStyleSheet(modo1)


        shadowL1 = QGraphicsDropShadowEffect()
        shadowL1.setBlurRadius(30)  # Qué tan difuminada
        shadowL1.setOffset(0, 6)  # x, y
        shadowL1.setColor(QColor(0, 0, 0, 120))
        self.modoTxt.setGraphicsEffect(shadowL1)
        self.modoTxt.graphicsEffect()


        self.selecMenu = QMenu(self)
        self.accionPomodoro = self.selecMenu.addAction("Enfoque largo (50 / 25 min)")
        self.accionEnfoque = self.selecMenu.addAction("Enfoque (40 / 20 min)")

        self.separador = self.selecMenu.addSeparator()
        self.accionAgregar = self.selecMenu.addAction("Personalizar tiempos…")

        self._acciones_personalizadas = {}

        self.accionPomodoro.triggered.connect(lambda :self.selectorTiempo("Enfoque largo", 50 * 60, 25 * 60))
        self.accionEnfoque.triggered.connect(lambda : self.selectorTiempo("Enfoque", 40 * 60, 20 * 60))
        self.accionAgregar.triggered.connect(self.agregarSetTiempos)
        for nombre, trabajo, descanso in historial.temporizadores():
            self._acciones_personalizadas[nombre] = self._agregar_accion_temporizador(nombre, trabajo, descanso)



        self.selecMenu.setStyleSheet("""
        QMenu {
            background-color: #2b2d31;
            color: white;
            border: 1px solid #444;
        }

        QMenu::item {
            padding: 8px 30px;
        }

        QMenu::item:selected {
            background-color: #5865F2;
        }
        """)
        self.buttonMode.setMenu(self.selecMenu)
        self.buttonMode.show()

        self.ShowTimeWork = QFrame(self)




        self.buttonPersonalizar = QPushButton("Personalizar tiempos")
        self.buttonPersonalizar.clicked.connect(self.agregarSetTiempos)
        layoutSelect.setContentsMargins(0, 0, 0, 0)
        layoutSelect.addWidget(self.buttonPersonalizar, 1)
        layoutSelect.addWidget(self.buttonMode)

        layoutPomodoro.addWidget(SelectModeBar)
        layoutPomodoro.addWidget(self.modoTxt)
        layoutPomodoro.addWidget(widgetStart)
        layoutPomodoro.addWidget(self.progressTime, 1)

        bottom_layout.addWidget(frame_timer, stretch=3)
        bottom_layout.addWidget(frame_prefs, stretch=2)

        right_layout.addWidget(frame_status)
        right_layout.addWidget(bottom_widget, stretch=1)

        nombre, trabajo, descanso = historial.preferencia("temporizador", ["Predeterminado", 10 * 60, 5 * 60])
        self.selectorTiempo(nombre, trabajo, descanso, guardar=False)
        self._cambiar_estado(EstadoApp.INACTIVO)
        self.actualizarLabelsContador(self.contador_postura.obtener_resumen())

    def selectorTiempo(self, etiqueta, trabajo, descanso, guardar=True):
        self.progressTime.set_tiempos(trabajo, descanso, mantener_en_marcha=True)
        texto_trabajo = f"{trabajo // 60}:{trabajo % 60:02d}"
        texto_descanso = f"{descanso // 60}:{descanso % 60:02d}"
        duraciones = f"{texto_trabajo} de trabajo · {texto_descanso} de descanso"
        self.modoTxt.setTextFormat(Qt.TextFormat.PlainText)
        self.modoTxt.setText(duraciones if etiqueta == f"{texto_trabajo} / {texto_descanso}" else f"{etiqueta} · {duraciones}")
        if guardar:
            self.historial.guardar_preferencia("temporizador", [etiqueta, trabajo, descanso])

    def accionBotonRefresh(self):
        self.progressTime.reiniciar()

    def pomodoroTerminado(self):
        if self.progressTime.working:
            self.ciclosTerminados += 1

    def al_cambiar_fase(self, working):
        self.estatatusModo.setText("Trabajando" if working else "Descansando")
        self.actualizar_estado_vision()

    def _agregar_accion_temporizador(self, nombre, trabajo, descanso):
        accion = QAction(nombre, self)
        accion.triggered.connect(lambda: self.selectorTiempo(nombre, trabajo, descanso))
        self.selecMenu.insertAction(self.separador, accion)
        return accion

    def agregarSetTiempos(self):
        reloj = self.progressTime
        nombre = self.historial.preferencia("temporizador", ["", 0, 0])[0]
        dialogo = dialogNewTime(
            self, reloj.workSeconds, reloj.restSeconds,
            nombre if nombre in self._acciones_personalizadas else "", reloj.runningTime(),
        )
        if not dialogo.exec():
            return
        nombre = dialogo.nombreSet
        trabajo = dialogo.setTrabajo
        descanso = dialogo.setDescanso
        self.historial.guardar_temporizador(nombre, trabajo, descanso)
        accion_anterior = self._acciones_personalizadas.pop(nombre, None)
        if accion_anterior is not None:
            self.selecMenu.removeAction(accion_anterior)
            accion_anterior.deleteLater()
        self._acciones_personalizadas[nombre] = self._agregar_accion_temporizador(nombre, trabajo, descanso)
        self.selectorTiempo(nombre, trabajo, descanso)

    def _cambiar_estado(self, nuevo_estado):
        self._estado_app = nuevo_estado
        self._actualizar_controles()

    def _actualizar_controles(self):
        sesion_activa = self._estado_app != EstadoApp.INACTIVO
        en_marcha = self.progressTime.runningTime()
        self.buttonStart.setEnabled(sesion_activa)
        self.buttonStart.setIcon(QIcon(recurso("pictures/stop.svg" if en_marcha else "pictures/play.svg")))
        self.buttonStart.setAccessibleName("Pausar temporizador" if en_marcha else "Iniciar temporizador")
        self.buttonRefresh.setEnabled(sesion_activa and not en_marcha)
        self.buttonStart.setToolTip(self.buttonStart.accessibleName())
        self.buttonElegirTareas.setVisible(sesion_activa)
        self.botonPrueba.setText("Finalizar sesión" if sesion_activa else "Iniciar sesión")

    def cambioCheckout(self, tarjeta, completada):
        self.historial.completar_tarea(tarjeta.id_tarea, completada)
        if not completada:
            self._sesion_completadas.discard(tarjeta.id_tarea)
        if tarjeta.id_tarea not in self._sesion_tareas:
            return
        if completada:
            self._sesion_completadas.add(tarjeta.id_tarea)
        if self._sesion_tareas <= self._sesion_completadas:
            self._on_sesion_completado()

    def agregar_tarjeta(self, id_tarea, descripcion, completada=False):
        tarjeta = tareaTarget(texto=descripcion, id_tarea=id_tarea, completada=completada)
        self.contenidoLayout.addWidget(tarjeta)
        self.listaTareas.append(tarjeta)
        tarjeta.estadoCambiado.connect(self.cambioCheckout)
        tarjeta.solicitudEliminar.connect(self.eleminarFrameTarea)

    def accionAgregarTarea(self):
        dialogo = dialogoNuevaTarea(self)
        if dialogo.exec():
            self.crear_tarea(dialogo.texto_resultado)

    def crear_tarea(self, texto):
        id_tarea = self.historial.crear_tarea(texto)
        self.agregar_tarjeta(id_tarea, texto)
        return id_tarea

    def eleminarFrameTarea(self, tarjeta):
        self.historial.borrar_tarea(tarjeta.id_tarea)
        self.contenidoLayout.removeWidget(tarjeta)
        self.listaTareas.remove(tarjeta)
        self._sesion_tareas.discard(tarjeta.id_tarea)
        tarjeta.deleteLater()

    def accioneLimpiarCompletas(self):
        for tarjeta in [tarea for tarea in self.listaTareas if tarea.completada]:
            self.eleminarFrameTarea(tarjeta)

    @Slot(QImage)
    def _actualizar_camara(self, qimg):
        if self.sender() is not self.vision_worker:
            return
        self.labelCamara.setPixmap(
            QPixmap.fromImage(qimg).scaled(
                self.labelCamara.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
        )

    def _actualizar_pill(self, estado):
        colores = {
            "CORRECTA": "#4CAF50",
            "INCORRECTA": "#E53935",
            "ALERTA": "#FF6F00",
            "SIN_DETECCION": "#9E9E9E",
        }
        color = colores.get(estado, "#9E9E9E")
        self.estatusTxt.setText(estado)
        self.estatusTxt.setStyleSheet(f"""
            background:{color};
            color:white;
            border-radius:20px;
            font-size:25px;
            font-weight:bold;
        """)
        #self.procesar_estado(estado)

    def _iniciar_temporizador(self):
        if self.progressTime.runningTime():
            return
        self._tramo_inicio = monotonic()
        self.progressTime.iniciar()
        self._actualizar_controles()
        self.actualizar_estado_vision()

    def _pausar_temporizador(self):
        if self._tramo_inicio is not None:
            self._duracion_acumulada += monotonic() - self._tramo_inicio
            self._tramo_inicio = None
        self.progressTime.pausar()
        self._actualizar_controles()
        self.actualizar_estado_vision()

    def accionBotonPomodoro(self):
        if self.progressTime.runningTime():
            self._pausar_temporizador()
        else:
            self._iniciar_temporizador()

    def activar_vision(self):
        self.mostrar_placeholder_camera("Comprobando permiso…")
        self.permiso_camara.solicitar()

    @Slot(bool)
    def _abrir_camara_con_permiso(self, autorizado):
        if not self._usar_camara or self._cerrado or self.vision_worker is not None:
            return
        if not autorizado:
            self._mostrar_error_camara("Sin permiso de cámara")
            self.botonReintentar.setText("Abrir ajustes de cámara")
            return
        if not self._debe_usar_camara():
            self.mostrar_placeholder_camera("Cámara lista para la sesión")
            return

        self.botonReintentar.setText("Reintentar cámara")
        try:
            iniciada = visonAdapter.iniciar_vision(self._dispositivo_camara)
        except (FileNotFoundError, visonAdapter.CamaraNoDisponible) as error:
            self.mostrar_placeholder_camera(str(error), reintentar=True)
            return
        if not iniciada:
            self.mostrar_placeholder_camera("Reabriendo cámara…")
            self._limite_reconexion = monotonic() + 5
            self._reconexion_camara.start()
            return

        self.mostrar_placeholder_camera("Abriendo cámara…")
        self.vision_worker = VisionWorker()
        self.vision_worker.frame_ready.connect(self._actualizar_camara)
        self.vision_worker.estado_actualizado.connect(self.procesar_estado)
        self.vision_worker.error_camara.connect(self._error_camara)
        self.vision_worker.start()

    def _esperar_reconexion(self):
        if not self._debe_usar_camara():
            self._reconexion_camara.stop()
        elif not visonAdapter.captura_activa():
            self._reconexion_camara.stop()
            self.activar_vision()
        elif monotonic() >= self._limite_reconexion:
            self._reconexion_camara.stop()
            self._mostrar_error_camara("La cámara sigue ocupada")

    @Slot(str, float)
    def procesar_estado(self, estado, instante):
        if self.sender() is not self.vision_worker:
            return
        #actualizare el pill
        self._actualizar_pill(estado)

        #alimentar el contador
        self.contador_postura.registrar_estado(estado, instante)

        #tomar resumen y actualizar labels
        resumen = self.contador_postura.obtener_resumen()
        self.actualizarLabelsContador(resumen)

        if estado != self._estado_anterior:
            self._actualizar_sonido(estado)
        self._estado_anterior = estado

    def _actualizar_sonido(self, estado):
        for sonido, estado_objetivo in ((self._sonido_alerta, "ALERTA"), (self._sonido_ausencia, "SIN_DETECCION")):
            if self._sonido_activo and estado == estado_objetivo:
                sonido.play()
            else:
                sonido.stop()

    def configurar_sonido(self, activado):
        self._sonido_activo = activado
        self.progressTime.sonido_activo = activado
        if not activado:
            self.progressTime.sonidos_alerta.stop()
        self._actualizar_sonido(self._estado_anterior)

    def _actualizar_boton_camara(self):
        self.botonCamara.setText("Apagar cámara" if self._usar_camara else "Prender cámara")

    def _alternar_camara(self):
        self.historial.guardar_preferencia("camara", not self._usar_camara)
        activada = not self._usar_camara
        self.configurar_camara(activada)
        if activada and not self._debe_usar_camara():
            self.permiso_camara.solicitar()

    def _reintentar_camara(self):
        import sys
        if sys.platform == "darwin" and self.permiso_camara.denegado():
            QDesktopServices.openUrl(QUrl("x-apple.systempreferences:com.apple.preference.security?Privacy_Camera"))
            self.estatusTxt.setText("Autoriza la cámara en Ajustes y vuelve a intentar")
        else:
            self.actualizar_estado_vision()

    def configurar_camara(self, activada): #boton prendido/apagado MODULO VISION
        self._usar_camara = activada
        self._actualizar_boton_camara()
        self.actualizar_estado_vision()

    def seleccionar_camara(self, dispositivo):
        if dispositivo != self._dispositivo_camara:
            self._dispositivo_camara = dispositivo
            self._detener_worker_camara()
            self.actualizar_estado_vision()

    def actualizarLabelsContador(self, resumen):
        self.postureGoodTxt2.setText(self.formaterTime(resumen["tiempo_correcta"]))
        self.postureBadTxt2.setText(self.formaterTime(resumen["tiempo_incorrecta"]))
        self.rachaTxt2.setText(self.formaterTime(resumen["racha_actual"]))
        self.recordTxt2.setText(self.formaterTime(max(self._record_previo, resumen["racha_maxima"])))



    def formaterTime(self, time):

        minutesRemaining = int(time//60)
        secondsRemaining = int(time % 60)
        return f"{minutesRemaining}:{secondsRemaining:02d}"

    def mostrar_placeholder_camera(self, mensaje="Esperando…", reintentar=False):
        tamaño = self.labelCamara.size().boundedTo(QSize(320, 180))
        self.labelCamara.setPixmap(self._placeholder.scaled(tamaño, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.estatusTxt.setText(mensaje)
        self.estatusTxt.setStyleSheet("""
                    background:#555;
                    color:white;
                    border-radius:20px;
                    font-size:18px;
                    font-weight:bold;
                    """)
        self.botonReintentar.setVisible(reintentar)
        self._estado_anterior = None
        self._actualizar_sonido(None)

    def obtener_tareas_pendientes(self):
        return [(t.id_tarea, t.trabajoLabel.text()) for t in self.listaTareas if not t.completada]

    def alternar_sesion(self):
        if self._estado_app == EstadoApp.INACTIVO:
            self.on_start_clicked()
        else:
            self._on_sesion_completado()

    def on_start_clicked(self):
        dialogo = dialogSelectTask(
            self.obtener_tareas_pendientes(), parent=self, crear_tarea=self.crear_tarea,
        )
        if dialogo.exec() != QDialog.DialogCode.Accepted:
            return
        ids = [] if dialogo.sinAsignaciones else dialogo.tareas_seleccionadas()
        self._sesion_tareas = set(ids)
        self._sesion_completadas.clear()
        self._sesion_fecha_inicio = datetime.now()
        self._duracion_acumulada = 0.0
        self.contador_postura.reiniciar()
        self.ciclosTerminados = 0
        self.actualizarLabelsContador(self.contador_postura.obtener_resumen())
        self._marcar_tareas_sesion()
        self.accionBotonRefresh()
        self._cambiar_estado(EstadoApp.EN_SESION if ids else EstadoApp.LIBRE)
        self._iniciar_temporizador()  # ← arranca el timer al final, una sola vez

    def editar_tareas_sesion(self):
        dialogo = dialogSelectTask(
            self.obtener_tareas_pendientes(), parent=self, crear_tarea=self.crear_tarea,
            seleccionadas=self._sesion_tareas,
        )
        if dialogo.exec() != QDialog.DialogCode.Accepted:
            return
        self._sesion_tareas = set() if dialogo.sinAsignaciones else set(dialogo.tareas_seleccionadas())
        self._marcar_tareas_sesion()
        self._cambiar_estado(EstadoApp.EN_SESION if self._sesion_tareas else EstadoApp.LIBRE)

    def _marcar_tareas_sesion(self):
        for tarjeta in self.listaTareas:
            tarjeta.marcar_en_sesion(
                tarjeta.id_tarea in self._sesion_tareas or tarjeta.id_tarea in self._sesion_completadas
            )

    def resumen_sesion_actual(self):
        if self._sesion_fecha_inicio is None:
            return None
        duracion = self._duracion_acumulada
        if self._tramo_inicio is not None:
            duracion += monotonic() - self._tramo_inicio
        resumen = self.contador_postura.obtener_resumen()
        segundos_buena = resumen["tiempo_correcta"]  # ojo: van en SEGUNDOS, no minutos
        segundos_mala = resumen["tiempo_incorrecta"]  # el nombre del campo no importa, es solo proporción
        return ResumenSesion(
            self._sesion_fecha_inicio, datetime.now(), round(duracion),
            segundos_buena / 60, segundos_mala / 60,
            sorted(self._sesion_completadas),
        )

    def _on_sesion_completado(self):
        if self._sesion_fecha_inicio is None:
            return
        self._pausar_temporizador()
        resumen = self.resumen_sesion_actual()
        racha = self.contador_postura.racha_maxima
        self.historial.guardar_sesion(resumen, racha)
        self._record_previo = max(self._record_previo, racha)
        self.contador_postura.racha_maxima = 0.0
        self._sesion_fecha_inicio = None
        for tarjeta in self.listaTareas:
            tarjeta.marcar_en_sesion(False)
        self._sesion_tareas.clear()
        self._sesion_completadas.clear()
        self._cambiar_estado(EstadoApp.INACTIVO)
        self.accionBotonRefresh()
        self.sesion_guardada.emit()

    @Slot(str)
    def _error_camara(self, mensaje):
        if self.sender() is self.vision_worker:
            self._detener_worker_camara()
            self._mostrar_error_camara(mensaje)

    def _mostrar_error_camara(self, mensaje):
        self.mostrar_placeholder_camera(mensaje, reintentar=True)
        self.botonReintentar.setToolTip("Revisa el permiso de cámara en Ajustes del Sistema y vuelve a intentar.")

    def _detener_worker_camara(self):
        """Apaga el worker de visión sin tocar _estado_app (para uso interno/pausa)."""
        self._reconexion_camara.stop()
        if self.vision_worker is not None:
            worker = self.vision_worker
            self.vision_worker = None
            worker.stop()
            worker.deleteLater()
        self.contador_postura.interrumpir()
        self.actualizarLabelsContador(self.contador_postura.obtener_resumen())

    def desactivar_camara(self):
        """Apaga la cámara Y marca la app como inactiva (fin de sesión real)."""
        if self._cerrado:
            return
        self._cerrado = True
        self._on_sesion_completado()
        self._detener_worker_camara()
        visonAdapter.esperar_cierre()

    def _debe_usar_camara(self):
        return (
            not self._cerrado and self._usar_camara
            and self.progressTime.working and self.progressTime.runningTime()
        )

    def actualizar_estado_vision(self):
        if self._debe_usar_camara():
            if (self.vision_worker is None and not self.permiso_camara.pendiente
                    and not self._reconexion_camara.isActive()):
                self.activar_vision()
        else:
            self._detener_worker_camara()  # ← sin tocar _estado_app
            self.mostrar_placeholder_camera("Cámara desactivada" if not self._usar_camara else "Esperando…")
