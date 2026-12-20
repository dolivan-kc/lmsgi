"""Avance del alumno y siguiente paso del recorrido."""

from __future__ import annotations

from lib.catalogo import GUIADOS, MINIMOS, ORDEN, PRACTICAS, TITULOS, TODOS_CODIGOS
from lib.examen import listar_intentos
from lib.progreso import cargar

UNIDADES = {
    "ud01": {
        "codigo": "ud01",
        "nombre": "UD01",
        "titulo": "XML",
        "peso": "20 %",
        "frase": "Documentos que el programa puede leer sin dudar.",
    },
    "ud02": {
        "codigo": "ud02",
        "nombre": "UD02",
        "titulo": "HTML y CSS",
        "peso": "70 %",
        "frase": "La mayor parte del tiempo va aquí. Una página cada vez.",
    },
    "ud03": {
        "codigo": "ud03",
        "nombre": "UD03",
        "titulo": "Sindicación",
        "peso": "10 %",
        "frase": "Canales RSS y Atom, y la página que los anuncia.",
    },
}

GUIADOS_SET = {c for c, _ in GUIADOS}
PRACTICAS_SET = {c for c, _ in PRACTICAS}


def _hechos() -> dict:
    return cargar().get("hechos", {})


def _tests() -> dict:
    return cargar().get("tests", {})


def ejercicio_listo(codigo: str) -> bool:
    return bool(_hechos().get(codigo, {}).get("aprobado"))


def test_alcanzado(unidad: str) -> bool:
    dato = _tests().get(unidad) or {}
    if "aciertos" not in dato:
        return False
    minimo, _ = MINIMOS[f"{unidad}-c"]
    return int(dato.get("aciertos") or 0) >= minimo


def ejercicios_de(unidad: str) -> list[str]:
    return [c for c in TODOS_CODIGOS if c.startswith(unidad)]


def pasos_unidad(unidad: str) -> list[str]:
    return ejercicios_de(unidad) + [f"test-{unidad}"]


def resumen() -> dict:
    listos = sum(1 for c in TODOS_CODIGOS if ejercicio_listo(c))
    tests_ok = sum(1 for u in UNIDADES if test_alcanzado(u))
    intentos = listar_intentos()
    return {
        "ejercicios_listos": listos,
        "ejercicios_total": len(TODOS_CODIGOS),
        "tests_ok": tests_ok,
        "tests_total": 3,
        "intentos": len(intentos),
    }


def estado_unidad(unidad: str) -> dict:
    codigos = ejercicios_de(unidad)
    listos = sum(1 for c in codigos if ejercicio_listo(c))
    minimo_a, total_a = MINIMOS[f"{unidad}-a"]
    minimo_b, total_b = MINIMOS[f"{unidad}-b"]
    guiados = [c for c in codigos if c in GUIADOS_SET]
    practicas = [c for c in codigos if c in PRACTICAS_SET]
    a_ok = sum(1 for c in guiados if ejercicio_listo(c))
    b_ok = sum(1 for c in practicas if ejercicio_listo(c))
    test = _tests().get(unidad) or {}
    return {
        "listos": listos,
        "total": len(codigos),
        "guiados_ok": a_ok,
        "guiados_min": minimo_a,
        "guiados_total": total_a,
        "practicas_ok": b_ok,
        "practicas_min": minimo_b,
        "practicas_total": total_b,
        "test": test,
        "test_ok": test_alcanzado(unidad),
    }


def siguiente_paso() -> dict:
    """Primer paso incompleto del orden de estudio."""
    for paso in ORDEN:
        if paso.startswith("test-"):
            unidad = paso.split("-", 1)[1]
            if not test_alcanzado(unidad):
                dato = _tests().get(unidad) or {}
                return {
                    "tipo": "test",
                    "unidad": unidad,
                    "codigo": paso,
                    "titulo": f"Test de {UNIDADES[unidad]['nombre']} · {UNIDADES[unidad]['titulo']}",
                    "reintento": "aciertos" in dato,
                }
        elif paso == "examen":
            return {
                "tipo": "examen",
                "unidad": None,
                "codigo": "examen",
                "titulo": "Examen de práctica",
                "reintento": bool(listar_intentos()),
            }
        elif not ejercicio_listo(paso):
            unidad = paso.split("-", 1)[0]
            return {
                "tipo": "ejercicio",
                "unidad": unidad,
                "codigo": paso,
                "titulo": TITULOS.get(paso, paso),
                "reintento": False,
            }
    return {
        "tipo": "listo",
        "unidad": None,
        "codigo": "",
        "titulo": "Recorrido visto",
        "reintento": False,
    }


def etiqueta_estado(codigo: str) -> str:
    if codigo.startswith("test-"):
        unidad = codigo.split("-", 1)[1]
        if test_alcanzado(unidad):
            return "hecho"
        if unidad in _tests():
            return "repasar"
        return "pendiente"
    if ejercicio_listo(codigo):
        return "hecho"
    return "pendiente"


def barra(hechos: int, total: int, ancho: int = 16) -> str:
    if total <= 0:
        return "░" * ancho
    llenos = round(ancho * hechos / total)
    llenos = max(0, min(ancho, llenos))
    return "█" * llenos + "░" * (ancho - llenos)
