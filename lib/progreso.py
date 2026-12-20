from __future__ import annotations

import json

from lib.rutas import PROGRESO


def cargar() -> dict:
    if not PROGRESO.is_file():
        return {"hechos": {}, "tests": {}, "examenes": []}
    return json.loads(PROGRESO.read_text(encoding="utf-8"))


def guardar(datos: dict) -> None:
    PROGRESO.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def marcar(codigo: str, aprobado: bool, detalle: str = "") -> None:
    datos = cargar()
    datos.setdefault("hechos", {})[codigo] = {"aprobado": aprobado, "detalle": detalle}
    guardar(datos)
