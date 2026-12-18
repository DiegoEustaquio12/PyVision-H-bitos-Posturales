"""
Fase 4: Línea de tendencia de % de buena postura en los últimos 14 días,
con QPainter.

Decisión de diseño: los días SIN sesión registrada no se rellenan con
un valor inventado (ni 0%, ni el valor del día anterior). La línea se
corta en esos huecos, para no dar a entender que hay un dato donde no
lo hay. Los días con dato real se marcan con un punto sólido.

No sabe nada de SQLite - solo recibe una lista de ResumenSesion y pinta.
"""

import sys
from datetime import date, datetime, timedelta

from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget

MESES_ES = [
    "Ene", "Feb", "Mar", "Abr", "May", "Jun",
    "Jul", "Ago", "Sep", "Oct", "Nov", "Dic",
]

COLOR_LINEA = QColor("#4caf50")


def _porcentaje_por_dia(sesiones: list, dias: int = 14) -> list[tuple[date, int | None]]:
    """
    Devuelve una lista ordenada (más antiguo -> más reciente) de
    (fecha, porcentaje_buena_postura) para los últimos `dias` días,
    terminando hoy. porcentaje es None si ese día no tiene sesiones.
    """
    por_dia: dict[date, tuple[int, int]] = {}
    for s in sesiones:
        dia = s.fecha_inicio.date()
        buena, mala = por_dia.get(dia, (0, 0))
        por_dia[dia] = (buena + s.minutos_buena_postura, mala + s.minutos_mala_postura)

    hoy = datetime.now().date()
    resultado = []
    for offset in range(dias - 1, -1, -1):
        dia = hoy - timedelta(days=offset)
        if dia in por_dia:
            buena, mala = por_dia[dia]
            total = buena + mala
            pct = round((buena / total) * 100) if total > 0 else None
        else:
            pct = None
        resultado.append((dia, pct))
    return resultado


class GraficaTendencia(QWidget):
    def __init__(self):
        super().__init__()
        self.datos = []
        self.setMinimumHeight(165)

    def paintEvent(self, event):
        if not self.datos:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(48, 12, -12, -27)
        if rect.width() <= 0 or rect.height() <= 0:
            return

        fuente = painter.font()
        fuente.setPointSize(9)
        painter.setFont(fuente)

        for porcentaje in range(0, 101, 20):
            y = rect.bottom() - rect.height() * porcentaje / 100
            painter.setPen(QColor("#484c51"))
            painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
            painter.setPen(QColor("#eeeeee"))
            painter.drawText(QRectF(0, y - 9, 42, 18), Qt.AlignRight | Qt.AlignVCenter, f"{porcentaje}%")

        puntos = []
        paso = rect.width() / len(self.datos)
        mostrar_cada = max(1, int(22 / paso + 0.99))
        for indice, (dia, porcentaje) in enumerate(self.datos):
            x = rect.left() + (indice + 0.5) * paso
            if indice % mostrar_cada == 0:
                painter.drawText(QRectF(x - 11, rect.bottom() + 4, 22, 18), Qt.AlignCenter, str(dia.day))
            puntos.append(None if porcentaje is None else QPointF(x, rect.bottom() - rect.height() * porcentaje / 100))

        # --- Construir segmentos de línea, cortando en los huecos (días sin dato) ---
        painter.setPen(QPen(COLOR_LINEA, 2.5))
        for anterior, actual in zip(puntos, puntos[1:]):
            if anterior is not None and actual is not None:
                painter.drawLine(anterior, actual)

        # --- Puntos sólidos marcando días con dato real ---
        painter.setPen(QPen(QColor("#ffffff"), 1))
        painter.setBrush(COLOR_LINEA)
        for punto in puntos:
            if punto is not None:
                painter.drawEllipse(punto, 3.5, 3.5)


class TendenciaWidget(QWidget):
    def __init__(self, sesiones: list | None = None, dias: int = 14, parent=None):
        super().__init__(parent)
        self._dias = dias

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(4)

        self.titulo_label = QLabel("Tendencia de postura")
        #self.titulo_label.setStyleSheet("font-size: 14px; font-weight: 600; color: #333;")
        layout.addWidget(self.titulo_label)

        self.chart_view = GraficaTendencia()
        layout.addWidget(self.chart_view, stretch=1)

        self.set_sesiones(sesiones or [])

    def set_sesiones(self, sesiones: list) -> None:
        datos = _porcentaje_por_dia(sesiones, self._dias)
        self._actualizar_chart(datos)

    def _actualizar_chart(self, datos: list[tuple[date, int | None]]) -> None:
        self.chart_view.datos = datos if any(pct is not None for _, pct in datos) else []
        self.chart_view.update()

        valores_reales = [pct for _, pct in datos if pct is not None]
        if not valores_reales:
            self.titulo_label.setText("Tendencia de postura - sin datos")
            return

        promedio = round(sum(valores_reales) / len(valores_reales))
        fecha_inicio, _ = datos[0]
        fecha_fin, _ = datos[-1]
        rango_es = f"{fecha_inicio.day} {MESES_ES[fecha_inicio.month - 1]} - {fecha_fin.day} {MESES_ES[fecha_fin.month - 1]}"
        self.titulo_label.setText(f"Tendencia de postura ({rango_es}) · Promedio: {promedio}%")


def main():
    from Datapruba import generar_sesiones_prueba

    app = QApplication(sys.argv)
    hoy = datetime.now().date()
    dias_transcurridos = (hoy - date(hoy.year, 1, 1)).days + 1
    sesiones = generar_sesiones_prueba(dias_atras=dias_transcurridos)

    widget = TendenciaWidget(sesiones)
    widget.resize(650, 320)
    widget.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()