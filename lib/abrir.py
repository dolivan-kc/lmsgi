"""Abre un fichero con el programa del sistema, si se puede."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def abrir_ruta(ruta: Path) -> str | None:
    destino = Path(ruta)
    if not destino.exists():
        return f"No encuentro {destino}. Comprueba que el fichero sigue en su sitio."
    try:
        if sys.platform == "darwin":
            subprocess.Popen(["open", str(destino)])
        elif sys.platform.startswith("win"):
            os.startfile(str(destino))  # type: ignore[attr-defined]
        else:
            subprocess.Popen(
                ["xdg-open", str(destino)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        return None
    except OSError:
        return f"Ábrelo tú: {destino}"
