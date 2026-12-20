from __future__ import annotations

from lib.catalogo import FICHEROS, TITULOS, normalizar_codigo
from lib.comprobar_ud01 import CHECKS as C1
from lib.comprobar_ud02 import CHECKS as C2
from lib.comprobar_ud03 import CHECKS as C3
from lib.progreso import marcar
from lib.resultado import Resultado
from lib.rutas import RAIZ
from lib.texto import primera_tarea

TODOS = {}
TODOS.update(C1)
TODOS.update(C2)
TODOS.update(C3)


def mostrar_encargo(codigo: str) -> None:
    titulo = TITULOS.get(codigo, codigo)
    rutas = FICHEROS.get(codigo, [])
    print(f"\n=== {codigo}  ·  {titulo} ===")
    if not rutas:
        print("Abre el fichero del ejercicio, complétalo y vuelve a comprobar.")
        return
    print("Abre y edita:")
    for rel in rutas:
        print(f"  {rel}")
    primera = RAIZ / rutas[0]
    tarea = ""
    if primera.is_file():
        tarea = primera_tarea(primera.read_text(encoding="utf-8"))
    if tarea:
        print(f"Tarea: {tarea}")
    if len(rutas) > 1:
        print("Si hay más de un fichero, completa todos los que pide el comentario.")
    print("Cuando lo hayas guardado, se comprueba el resultado.")


def encargo(codigo: str) -> dict:
    """Datos del ejercicio para cualquier pantalla. No incluye la solución."""
    titulo = TITULOS.get(codigo, codigo)
    rutas = list(FICHEROS.get(codigo, []))
    tarea = ""
    if rutas:
        primera = RAIZ / rutas[0]
        if primera.is_file():
            tarea = primera_tarea(primera.read_text(encoding="utf-8"))
    return {"codigo": codigo, "titulo": titulo, "ficheros": rutas, "tarea": tarea}


def comprobar(codigo: str, mostrar: bool = True, silencio: bool = False) -> Resultado:
    pedido = (codigo or "").strip()
    codigo = normalizar_codigo(pedido)
    if codigo not in TODOS:
        visto = pedido or "(vacío)"
        if not silencio:
            print(f"No hay ejercicio {visto}. Mira INDICE.md.")
        r = Resultado(codigo or visto, "")
        r.fallo(f"no hay autocheck para {visto}")
        return r
    if mostrar and not silencio:
        mostrar_encargo(codigo)
    resultado = TODOS[codigo]()
    if not silencio:
        print(resultado.pintar())
    marcar(codigo, resultado.aprobado)
    return resultado
