import time

class ContadorPostura:
    def __init__(self):
        self.tiempo_correcta = 0.0
        self.tiempo_incorrecta = 0.0
        self.racha_actual = 0.0
        self.racha_maxima = 0.0
        self._ultimo_tiemestamp = None
        self._ultimo_estado = None

    def registrar_estado(self, estado_postura, ahora=None):
        ahora = time.monotonic() if ahora is None else ahora
        if self._ultimo_tiemestamp is not None:
            delta = ahora - self._ultimo_tiemestamp
            if 0 <= delta <= 2:
                if self._ultimo_estado == "CORRECTA":
                    self.tiempo_correcta += delta
                    self.racha_actual += delta
                    self.racha_maxima = max(self.racha_actual, self.racha_maxima)
                elif self._ultimo_estado in ("INCORRECTA", "ALERTA"):
                    self.tiempo_incorrecta += delta
            else:
                self.racha_actual = 0.0

        if estado_postura != "CORRECTA":
            self.racha_actual = 0.0
        self._ultimo_estado = estado_postura
        self._ultimo_tiemestamp = ahora

    def interrumpir(self):
        self._ultimo_tiemestamp = None
        self._ultimo_estado = None
        self.racha_actual = 0.0

    def obtener_resumen(self):
        return {
            "tiempo_correcta": self.tiempo_correcta,
            "tiempo_incorrecta": self.tiempo_incorrecta,
            "racha_actual": self.racha_actual,
            "racha_maxima": self.racha_maxima,
        }

    def reiniciar(self):
        self.tiempo_correcta = 0.0
        self.tiempo_incorrecta = 0.0
        #self.racha_maxima = 0.0
        self.interrumpir()
