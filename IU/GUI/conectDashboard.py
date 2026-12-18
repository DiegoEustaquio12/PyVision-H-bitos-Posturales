import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout,
    QLabel, QFrame
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

from IU.GUI.camaraPermisos import PermisoCamara
from IU.GUI.visionWorker1 import VisionWorker
from IU.GUI import visonAdapter


class Ventana(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Prueba VisionWorker")
        self.resize(900, 700)

        # ==========================
        # Frame principal
        # ==========================
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame{
                background:#2b2d31;
                border-radius:12px;
            }
        """)

        layout_frame = QVBoxLayout(frame)

        # Label donde irá la cámara
        self.label_camara = QLabel()
        self.label_camara.setFixedSize(800, 500)
        self.label_camara.setAlignment(Qt.AlignCenter)
        self.label_camara.setStyleSheet("""
            background: transparent;
            border-radius:20px;
        """)

        # Pill del estado
        self.pill_estado = QLabel("Esperando...")
        self.pill_estado.setAlignment(Qt.AlignCenter)
        self.pill_estado.setFixedHeight(40)
        self.pill_estado.setStyleSheet("""
            background:#555;
            color:white;
            border-radius:20px;
            font-size:18px;
            font-weight:bold;
        """)

        layout_frame.addWidget(self.label_camara)
        layout_frame.addWidget(self.pill_estado)

        layout = QVBoxLayout(self)
        layout.addWidget(frame)

        # ==========================
        # Vision Worker
        # ==========================

        self.vision_worker = VisionWorker()
        self.vision_worker.frame_ready.connect(self._actualizar_camara)
        self.vision_worker.estado_actualizado.connect(lambda estado, _: self._actualizar_pill(estado))
        self.vision_worker.error_camara.connect(self._actualizar_pill)
        self._captura_iniciada = False
        self.permiso_camara = PermisoCamara(self)
        self.permiso_camara.resuelto.connect(self._iniciar_camara)

    def _iniciar_camara(self, autorizado):
        if not self.isVisible():
            return
        if not autorizado:
            self._actualizar_pill("Sin permiso de cámara")
            return
        try:
            camara_iniciada = visonAdapter.iniciar_vision()
        except FileNotFoundError as error:
            self._actualizar_pill(str(error))
            return
        if camara_iniciada:
            self._captura_iniciada = True
            self.vision_worker.start()
        else:
            self._actualizar_pill("Cámara no disponible")

    def showEvent(self, event):
        super().showEvent(event)
        if not self.vision_worker.isRunning():
            self.permiso_camara.solicitar()

    def closeEvent(self, event):
        if self._captura_iniciada:
            self._captura_iniciada = False
            self.vision_worker.stop()
            visonAdapter.esperar_cierre()
        super().closeEvent(event)


    # ==========================
    # Slots
    # ==========================
    def _actualizar_camara(self, qimg):
        self.label_camara.setPixmap(
            QPixmap.fromImage(qimg).scaled(
                self.label_camara.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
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
        self.pill_estado.setText(estado)
        self.pill_estado.setStyleSheet(f"""
            background:{color};
            color:white;
            border-radius:20px;
            font-size:18px;
            font-weight:bold;
        """)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    ventana = Ventana()
    ventana.show()

    sys.exit(app.exec())
