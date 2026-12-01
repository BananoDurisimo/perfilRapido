"""Límite de intentos en memoria (T07, RNF-02).

Cuenta los intentos por clave (por ejemplo, correo o IP) dentro de una ventana de
tiempo. Al superar el máximo, bloquea hasta que el intento más antiguo sale de la
ventana e informa cuántos segundos faltan.

Limitación: vive en la memoria del proceso. Con una sola instancia del backend
(plan actual en Render) es suficiente; con varias, cada una lleva su propia cuenta.
"""

import threading
import time
from collections import defaultdict, deque
from collections.abc import Callable

from app.domain.errors import DemasiadosIntentos


class LimitadorEnMemoria:
    def __init__(
        self,
        maximo: int,
        ventana_segundos: int,
        reloj: Callable[[], float] = time.monotonic,
    ) -> None:
        self._maximo = maximo
        self._ventana = ventana_segundos
        self._reloj = reloj
        self._intentos: dict[str, deque[float]] = defaultdict(deque)
        self._candado = threading.Lock()

    def _limpiar(self, clave: str, ahora: float) -> deque[float]:
        intentos = self._intentos[clave]
        while intentos and ahora - intentos[0] >= self._ventana:
            intentos.popleft()
        if not intentos:
            del self._intentos[clave]
            return deque()
        return intentos

    def verificar(self, clave: str) -> None:
        with self._candado:
            ahora = self._reloj()
            intentos = self._limpiar(clave, ahora)
            if len(intentos) >= self._maximo:
                raise DemasiadosIntentos(int(self._ventana - (ahora - intentos[0])) + 1)

    def registrar(self, clave: str) -> None:
        with self._candado:
            ahora = self._reloj()
            self._limpiar(clave, ahora)
            self._intentos[clave].append(ahora)

    def reiniciar(self, clave: str) -> None:
        with self._candado:
            self._intentos.pop(clave, None)
