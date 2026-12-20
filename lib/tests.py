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


def preguntas_de(unidad: str) -> list[dict] | None:
    banco_todo = cargar_practica()
    if unidad not in banco_todo:
        return None
    return list(banco_todo[unidad])


def evaluar(unidad: str, respuestas: dict[str, str], guardar_nota: bool = True) -> dict | None:
    """Corrige un test. No devuelve la opción correcta."""
    banco = preguntas_de(unidad)
    if banco is None:
        return None
    aciertos = 0
    detalle = []
    for item in banco:
        bruto = (respuestas.get(item["id"]) or "").strip()
        texto = _texto_respuesta(item, bruto)
        ok = coincide(item["id"], texto)
        if not bruto:
            estado = "blanco"
        elif ok:
            estado = "acierto"
            aciertos += 1
        else:
            estado = "fallo"
        detalle.append({"id": item["id"], "estado": estado, "enunciado": item["enunciado"]})
    total = len(banco)
    minimo, maximo = MINIMOS[f"{unidad}-c"]
    if guardar_nota:
        datos = cargar()
        datos.setdefault("tests", {})[unidad] = {"aciertos": aciertos, "total": total}
        guardar(datos)
    return {
        "unidad": unidad,
        "aciertos": aciertos,
        "total": total,
        "minimo": minimo,
        "maximo": maximo,
        "alcanzado": aciertos >= minimo,
        "detalle": detalle,
    }


def correr(unidad: str, interactivo: bool = True, respuestas: dict | None = None) -> tuple[int, int]:
    banco = preguntas_de(unidad)
    if banco is None:
        print(f"No hay test para {unidad}. Usa ud01, ud02 o ud03.")
        return 0, 0
    print(f"Test de práctica {unidad.upper()}. No se muestra la clave.")
    hoja: dict[str, str] = {}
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
        hoja[item["id"]] = bruto
        texto = _texto_respuesta(item, bruto)
        ok = coincide(item["id"], texto)
        if not bruto:
            print(f"  {item['id']}: en blanco")
        elif ok:
            print(f"  {item['id']}: acierto")
        else:
            print(f"  {item['id']}: fallo")
    informe = evaluar(unidad, hoja, guardar_nota=True)
    assert informe is not None
    print(
        f"Resultado: {informe['aciertos']}/{informe['total']}. "
        f"Mínimo de este bloque: {informe['minimo']}/{informe['maximo']}."
    )
    return informe["aciertos"], informe["total"]


def demo_barajar(semilla: int = 1) -> None:
    random.seed(semilla)
