import sys

from PySide6.QtCore import QObject, Signal, Slot


class PermisoCamara(QObject):
    resuelto = Signal(bool)
    _respuesta_sistema = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.pendiente = False
        self._respuesta_sistema.connect(self._resolver)

    def solicitar(self):
        if self.pendiente:
            return
        if sys.platform != "darwin":
            self.resuelto.emit(True)
            return

        import AVFoundation as av

        estado = av.AVCaptureDevice.authorizationStatusForMediaType_(av.AVMediaTypeVideo)
        if estado == av.AVAuthorizationStatusNotDetermined:
            self.pendiente = True
            av.AVCaptureDevice.requestAccessForMediaType_completionHandler_(
                av.AVMediaTypeVideo, self._respuesta_sistema.emit
            )
        else:
            self.resuelto.emit(estado == av.AVAuthorizationStatusAuthorized)

    def denegado(self):
        if sys.platform != "darwin":
            return False
        import AVFoundation as av
        estado = av.AVCaptureDevice.authorizationStatusForMediaType_(av.AVMediaTypeVideo)
        return estado in (av.AVAuthorizationStatusDenied, av.AVAuthorizationStatusRestricted)

    @Slot(bool)
    def _resolver(self, autorizado):
        self.pendiente = False
        self.resuelto.emit(autorizado)
