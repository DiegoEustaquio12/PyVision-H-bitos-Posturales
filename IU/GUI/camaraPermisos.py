import sys

from PySide6.QtCore import QCameraPermission, QCoreApplication, QObject, Qt, Signal


class PermisoCamara(QObject):
    resuelto = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.pendiente = False

    def solicitar(self):
        if self.pendiente:
            return
        if sys.platform != "darwin":
            self.resuelto.emit(True)
            return

        app = QCoreApplication.instance()
        permiso = QCameraPermission()
        estado = app.checkPermission(permiso)
        if estado == Qt.PermissionStatus.Undetermined:
            self.pendiente = True
            app.requestPermission(permiso, self, self._resolver)
        else:
            self.resuelto.emit(estado == Qt.PermissionStatus.Granted)

    def denegado(self):
        return (
            sys.platform == "darwin"
            and QCoreApplication.instance().checkPermission(QCameraPermission())
            == Qt.PermissionStatus.Denied
        )

    def _resolver(self, permiso):
        self.pendiente = False
        self.resuelto.emit(permiso.status() == Qt.PermissionStatus.Granted)
