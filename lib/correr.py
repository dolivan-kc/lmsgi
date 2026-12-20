from __future__ import annotations

from lib.comprobar_ud01 import CHECKS as C1
from lib.comprobar_ud02 import CHECKS as C2
from lib.comprobar_ud03 import CHECKS as C3
from lib.progreso import marcar
from lib.resultado import Resultado

TODOS = {}
TODOS.update(C1)
TODOS.update(C2)
TODOS.update(C3)


def comprobar(codigo: str) -> Resultado:
    if codigo not in TODOS:
        r = Resultado(codigo, "")
        r.fallo(f"no hay autocheck para {codigo}")
        return r
    resultado = TODOS[codigo]()
    print(resultado.pintar())
    marcar(codigo, resultado.aprobado)
    return resultado
