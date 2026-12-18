from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QFrame, QVBoxLayout, QLabel


class WidConsejos(QWidget):
    def __init__(self):
        super().__init__()

        consejoslayout = QVBoxLayout(self)
        consejoslayout.setContentsMargins(0, 0, 15, 0)
        consejoslayout.setSpacing(15)

        frameConsejos = QFrame()
        layout = QVBoxLayout(frameConsejos)
        layout.setContentsMargins(0, 0, 0, 0)

        etiqueta = QLabel("Consejos")
        etiqueta.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(etiqueta)

        for consejo in (
            "Coloca la cámara frente a ti y deja visibles los hombros y el torso.",
            "Procura tener luz frontal para que la cámara pueda seguir tus movimientos.",
            "Usa los descansos del temporizador para cambiar de posición y alejarte de la pantalla.",
            "Si prefieres trabajar sin cámara o sin avisos sonoros, puedes desactivarlos en Configuración.",
        ):
            indicacion = QLabel(consejo)
            indicacion.setWordWrap(True)
            layout.addWidget(indicacion)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        layout.addStretch()

        consejoslayout.addWidget(frameConsejos)
