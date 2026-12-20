"""Color de terminal con caída limpia. Sin dependencias externas."""

from __future__ import annotations

import os
import sys


def _windows_vt() -> bool:
    if sys.platform != "win32":
        return True
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        modo = ctypes.c_uint()
        if not kernel32.GetConsoleMode(handle, ctypes.byref(modo)):
            return False
        # ENABLE_VIRTUAL_TERMINAL_PROCESSING
        return bool(kernel32.SetConsoleMode(handle, modo.value | 0x0004))
    except Exception:
        return False


def soporta_color(forzar: bool | None = None) -> bool:
    if forzar is True:
        _windows_vt()
        return True
    if forzar is False:
        return False
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR"):
        return _windows_vt()
    if not sys.stdout.isatty():
        return False
    # En Windows TERM suele venir vacío. PowerShell y Terminal sí admiten color
    # si se activa el modo VT. Si no se puede, se cae a texto sin color.
    if sys.platform == "win32":
        return _windows_vt()
    term = (os.environ.get("TERM") or "").lower()
    if term in {"", "dumb"}:
        return False
    return True


class Tinta:
    """Paleta corta: tinta, acento, hecho, espera. Sin rojo de alarma."""

    def __init__(self, activo: bool) -> None:
        self.activo = activo
        self._256 = activo and self._hay_256()

    def _hay_256(self) -> bool:
        term = (os.environ.get("TERM") or "").lower()
        colorterm = (os.environ.get("COLORTERM") or "").lower()
        if "256" in term or "color" in colorterm or "truecolor" in colorterm:
            return True
        if sys.platform == "win32":
            return True
        if sys.platform == "darwin":
            return True
        return False

    def _pinta(self, codigo: str, texto: str) -> str:
        if not self.activo or not texto:
            return texto
        return f"\033[{codigo}m{texto}\033[0m"

    def titulo(self, texto: str) -> str:
        if self._256:
            return self._pinta("1;38;5;23", texto)
        return self._pinta("1", texto)

    def acento(self, texto: str) -> str:
        if self._256:
            return self._pinta("38;5;30", texto)
        return self._pinta("36", texto)

    def hecho(self, texto: str) -> str:
        if self._256:
            return self._pinta("38;5;65", texto)
        return self._pinta("32", texto)

    def espera(self, texto: str) -> str:
        if self._256:
            return self._pinta("38;5;137", texto)
        return self._pinta("33", texto)

    def suave(self, texto: str) -> str:
        if self._256:
            return self._pinta("38;5;245", texto)
        return self._pinta("2", texto)

    def fuerte(self, texto: str) -> str:
        return self._pinta("1", texto)
