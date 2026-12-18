from pathlib import Path
import sys

import cv2
import vision.visionCopy as visionModule


_hilo_captura = None


def _dispositivos_avfoundation():
    import AVFoundation as av
    from Foundation import NSSortDescriptor

    video = av.AVCaptureDevice.devicesWithMediaType_(av.AVMediaTypeVideo)
    combinados = av.AVCaptureDevice.devicesWithMediaType_(av.AVMediaTypeMuxed)
    # OpenCV ordena las cámaras por identificador antes de asignarles un índice.
    orden = NSSortDescriptor.sortDescriptorWithKey_ascending_("uniqueID", True)
    return video.arrayByAddingObjectsFromArray_(combinados).sortedArrayUsingDescriptors_([orden])


def camaras_disponibles():
    if sys.platform != "darwin":
        return []
    return list({str(d.uniqueID()): str(d.localizedName()) for d in _dispositivos_avfoundation()}.items())


class CamaraNoDisponible(Exception):
    pass


class _OpenCVConCamara:
    def __init__(self, dispositivo):
        self.dispositivo = dispositivo

    def __getattr__(self, nombre):
        return getattr(cv2, nombre)

    def VideoCapture(self, _indice_original, _backend_original):
        for indice, dispositivo in enumerate(_dispositivos_avfoundation()):
            if dispositivo.uniqueID() == self.dispositivo:
                return cv2.VideoCapture(indice, cv2.CAP_AVFOUNDATION)
        return cv2.VideoCapture()


def iniciar_vision(dispositivo=None):
    global _hilo_captura
    if _hilo_captura is not None and _hilo_captura.is_alive():
        return False
    if not Path(visionModule.MODEL_PATH).is_file():
        raise FileNotFoundError("Falta el modelo de detección de postura.")

    if dispositivo is not None and dispositivo not in dict(camaras_disponibles()):
        raise CamaraNoDisponible("La cámara seleccionada no está disponible")
    visionModule.cv2 = cv2 if dispositivo is None else _OpenCVConCamara(dispositivo)

    visionModule._datos_dashboard.update(frame=None, estado_postura="SIN_DETECCION", tiempo_postura=0.0)
    visionModule.buffer_hombro_izq.clear()
    visionModule.buffer_hombro_der.clear()
    visionModule.buffer_cadera_izq.clear()
    visionModule.buffer_cadera_der.clear()
    visionModule.iniciar_vision()
    _hilo_captura = visionModule._hilo_vision
    return True


def captura_activa():
    return _hilo_captura is not None and _hilo_captura.is_alive()


def obtener_estado_postura():
    datos = visionModule.obtener_datos_dashboard()
    if datos["frame"] is None:
        return None
    return datos


def liberar_camara():
    visionModule.detener_vision()


def esperar_cierre(timeout=3):
    if _hilo_captura is not None:
        _hilo_captura.join(timeout=timeout)
