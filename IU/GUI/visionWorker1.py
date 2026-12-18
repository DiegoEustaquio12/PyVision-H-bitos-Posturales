from time import monotonic

from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QImage
import cv2

from IU.GUI import visonAdapter


class VisionWorker(QThread):
    frame_ready = Signal(QImage)
    estado_actualizado = Signal(str, float)
    error_camara = Signal(str)

    def run(self):
        ultimo_frame = None
        limite = monotonic() + 15
        while not self.isInterruptionRequested():
            datos = visonAdapter.obtener_estado_postura()
            #print(f"datos: {datos}")
            ahora = monotonic()
            if not visonAdapter.captura_activa() or ahora >= limite:
                self.error_camara.emit("Cámara no disponible")
                return
            if datos is None or datos["frame"] is ultimo_frame:
                self.msleep(15)
                continue

            ultimo_frame = datos["frame"]
            limite = ahora + 3
            frame_rgb = cv2.cvtColor(ultimo_frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame_rgb.shape
            qimg = QImage(frame_rgb.data, w, h, ch * w, QImage.Format_RGB888)

            self.frame_ready.emit(qimg.copy())  # .copy() evita corrupción de memoria
            self.estado_actualizado.emit(datos["estado_postura"], ahora)
            self.msleep(30)

    def stop(self):
        self.requestInterruption()
        self.wait()
        visonAdapter.liberar_camara()
