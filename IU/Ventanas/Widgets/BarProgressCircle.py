from time import monotonic

from IU.recursos import recurso
from PySide6.QtCore import Qt, QRectF, QTimer, Signal, QUrl
from PySide6.QtGui import QPainter, QPen, QColor
from PySide6.QtWidgets import QWidget
from PySide6.QtMultimedia import QSoundEffect


class WidgetCirculo(QWidget):
    finished = Signal()
    cambioFase = Signal(bool)
    def __init__(self):
        super().__init__()
        self.bar_width = 14
        self.textColor = QColor("#FFFFFF")
        self.setMinimumSize(145, 145)

        self.workSeconds = 10 * 60
        self.restSeconds = 5* 60
        self.working = True

        self.total_seconds = self.workSeconds
        self.remaining_seconds = self.total_seconds * 1000
        self._limite = None

        self.timer = QTimer(self)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.updateCirculo)
        #self.timer.start()


        self.sonidos_alerta = QSoundEffect(self)
        self.sonido_activo = True
        self.sonidos_alerta.setSource(QUrl.fromLocalFile(recurso("sounds/alarmaPomodoro.wav")))
        self.sonidos_alerta.setVolume(0.5)

        self.yaSonoAlerta = False

    def updateCirculo(self):
        if self._limite is None:
            return
        self.remaining_seconds = max(0, (self._limite - monotonic()) * 1000)

        if self.remaining_seconds <= 3600 and not self.yaSonoAlerta:
            if self.sonido_activo:
                self.sonidos_alerta.play()
            self.yaSonoAlerta = True

        if self.remaining_seconds <= 0:
            #self.remaining_seconds = 0
            self.finished.emit()
            self.alternarFase()
            #self.reiniciar()

        self.update()

    def set_tiempos(self, work_seconds, rest_seconds, mantener_en_marcha=False):
        """Se llama desde el QMenu al elegir una opción (Pomodoro/Enfoque/Predeterminado)."""
        self.workSeconds = work_seconds
        self.restSeconds = rest_seconds
        #self.working = True
        self.reiniciar(reanudar=mantener_en_marcha and self.runningTime())
        #self.timer.stop()
        #self.cambioFase.emit(self.working)

    def alternarFase(self):
        self.working = not self.working or self.restSeconds == 0
        self.total_seconds = self.workSeconds if self.working else self.restSeconds
        self.remaining_seconds = self.total_seconds * 1000
        self.yaSonoAlerta = False
        if self.timer.isActive():
            self._limite = monotonic() + self.total_seconds
        self.cambioFase.emit(self.working)


    def get_fraction(self):
        total_ms = self.total_seconds * 1000
        return self.remaining_seconds / total_ms

    def get_time_text(self):
        totalSeconsRemaining = round(self.remaining_seconds / 1000)
        minutesRemaining = totalSeconsRemaining // 60
        secondsRemaining = totalSeconsRemaining % 60
        return f"{minutesRemaining}:{secondsRemaining:02d}"

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        lado = min(self.width(), self.height()) - self.bar_width

        x = (self.width() - lado) / 2
        y = (self.height() - lado) / 2

        rect = QRectF(x, y, lado, lado)

        # Progreso
        fraction = self.get_fraction()
        angulo = int(fraction * 360 * 16)

        colorBackground = self.get_background_color(fraction)
        # Fondo
        pen_bg = QPen("#2c333a")
        pen_bg.setWidth(self.bar_width)
        pen_bg.setCapStyle(Qt.RoundCap)
        painter.setPen(pen_bg)
        painter.drawArc(rect, 0, 360 * 16)



        colorActual = self.get_progress_color(fraction)

        pen_progress = QPen(colorActual)
        pen_progress.setWidth(self.bar_width)
        pen_progress.setCapStyle(Qt.RoundCap)
        painter.setPen(pen_progress)
        painter.drawArc(rect, 90 * 16, -angulo)  # negativo para sentido horario

        # Texto
        painter.setPen(self.textColor)
        fuente = painter.font()
        fuente.setPointSize(max(1, int(lado * 0.18)))
        fuente.setBold(True)
        painter.setFont(fuente)
        painter.drawText(self.rect(), Qt.AlignCenter, self.get_time_text())

    def get_progress_color(self, fraction):
        # fraction: 1.0 (inicio, verde) -> 0.0 (final, rojo)
        hue = int(fraction * 120)  # 120=verde, 60=amarillo, 0=rojo
        color = QColor()
        color.setHsv(hue, 255, 150)  # value=200 para que no sea demasiado brillante
        return color
    def get_background_color(self, fraction):

        hue1 = int(fraction * 120)
        color2 = QColor()
        color2.setHsv(hue1, 255, 50)
        return color2

    def iniciar(self):
        if self.timer.isActive():
            return
        self._limite = monotonic() + self.remaining_seconds / 1000
        self.timer.start()

    def pausar(self):
        if self._limite is not None:
            self.remaining_seconds = max(0, (self._limite - monotonic()) * 1000)
        self.timer.stop()
        self._limite = None
        self.sonidos_alerta.stop()
        self.update()

    def reiniciar(self, reanudar=False):
        self.pausar()
        self.working = True
        self.total_seconds = self.workSeconds
        self.remaining_seconds = self.total_seconds * 1000
        self.yaSonoAlerta = False
        if reanudar:
            self.iniciar()
        self.cambioFase.emit(self.working)
        self.update()

    def runningTime(self):
        return self.timer.isActive()

