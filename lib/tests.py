"""Tests de práctica por unidad. No imprime la opción correcta."""

from __future__ import annotations

import json
import random

from lib.catalogo import MINIMOS
from lib.huellas import coincide
from lib.progreso import cargar, guardar
from lib.rutas import BANCO


def cargar_practica() -> dict:
    return json.loads((BANCO / "practica.json").read_text(encoding="utf-8"))


def _preguntar(item: dict) -> str:
    print()
    print(item["enunciado"])
    if item.get("linea"):
        return input("Respuesta: ").strip()
    for letra, texto in item["opciones"].items():
        print(f"  {letra}) {texto}")
    while True:
        bruto = input("Letra (a, b, c o d; 0 sale): ").strip()
        if bruto in {"0", "q", "salir"}:
            return "__salir__"
        if bruto in {"1", "2", "3", "4"}:
            print("Escribe la letra, no el número.")
            continue
        return bruto.lower()


def _texto_respuesta(item: dict, bruto: str) -> str:
    if item.get("linea"):
        return bruto
    opciones = item.get("opciones") or {}
    clave = bruto.strip().lower().strip("().")
    if clave in opciones:
        return opciones[clave]
    if bruto in opciones:
        return opciones[bruto]
    return bruto


def correr(unidad: str, interactivo: bool = True, respuestas: dict | None = None) -> tuple[int, int]:
    banco_todo = cargar_practica()
    if unidad not in banco_todo:
        print(f"No hay test para {unidad}. Usa ud01, ud02 o ud03.")
        return 0, 0
    banco = banco_todo[unidad]
    aciertos = 0
    print(f"Test de práctica {unidad.upper()}. No se muestra la clave.")
    detalle = []
    for item in banco:
        if interactivo:
            try:
                bruto = _preguntar(item)
            except (EOFError, KeyboardInterrupt):
                print("\nTest interrumpido. No se guarda nota.")
                return 0, 0
            if bruto == "__salir__":
                print("Sales del test. Las respuestas de este intento no cuentan.")
                return 0, 0
        else:
            bruto = (respuestas or {}).get(item["id"], "")
        texto = _texto_respuesta(item, bruto)
        ok = coincide(item["id"], texto)
        if not bruto:
            print(f"  {item['id']}: en blanco")
            detalle.append((item["id"], "blanco"))
        elif ok:
            print(f"  {item['id']}: acierto")
            aciertos += 1
            detalle.append((item["id"], "acierto"))
        else:
            print(f"  {item['id']}: fallo")
            detalle.append((item["id"], "fallo"))
    total = len(banco)
    minimo, maximo = MINIMOS[f"{unidad}-c"]
    print(f"Resultado: {aciertos}/{total}. Mínimo de este bloque: {minimo}/{maximo}.")
    datos = cargar()
    datos.setdefault("tests", {})[unidad] = {"aciertos": aciertos, "total": total}
    guardar(datos)
    return aciertos, total


def demo_barajar(semilla: int = 1) -> None:
    random.seed(semilla)
