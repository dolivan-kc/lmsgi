#!/usr/bin/env python3
"""Repaso LMSGI: un solo punto de entrada para el alumno."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from lib.catalogo import GUIADOS, ORDEN, PRACTICAS
from lib.correr import comprobar
from lib.examen import corregir, sortear
from lib.progreso import cargar
from lib.tests import correr as correr_test


def _lista(pares: list[tuple[str, str]]) -> None:
    hechos = cargar().get("hechos", {})
    for i, (codigo, titulo) in enumerate(pares, 1):
        marca = "hecho" if hechos.get(codigo, {}).get("aprobado") else "pendiente"
        print(f"  {i:2}. [{marca}] {codigo}  {titulo}")


def menu_guiados() -> None:
    while True:
        print("\nEjercicios guiados (relleno). UD01, luego UD02, luego UD03.")
        _lista(GUIADOS)
        print("  0. Volver")
        op = input("Número o código: ").strip()
        if op in {"0", ""}:
            return
        codigo = _resolver(op, GUIADOS)
        if codigo:
            comprobar(codigo)


def menu_practicas() -> None:
    while True:
        print("\nEjercicios prácticos.")
        _lista(PRACTICAS)
        print("  0. Volver")
        op = input("Número o código: ").strip()
        if op in {"0", ""}:
            return
        codigo = _resolver(op, PRACTICAS)
        if codigo:
            comprobar(codigo)


def _resolver(op: str, pares: list[tuple[str, str]]) -> str | None:
    if op.isdigit():
        i = int(op)
        if 1 <= i <= len(pares):
            return pares[i - 1][0]
    for codigo, _ in pares:
        if codigo == op:
            return codigo
    print("No reconozco esa opción.")
    return None


def menu_tests() -> None:
    print("\nTests de práctica. Mínimos: UD01 5/6, UD02 12/16, UD03 4/5.")
    print("  1. UD01")
    print("  2. UD02")
    print("  3. UD03")
    op = input("Unidad: ").strip()
    mapa = {"1": "ud01", "2": "ud02", "3": "ud03", "ud01": "ud01", "ud02": "ud02", "ud03": "ud03"}
    if op in mapa:
        correr_test(mapa[op])


def menu_examen() -> None:
    print("\nExamen de práctica")
    print("  1. Sortear un intento nuevo")
    print("  2. Corregir un intento")
    op = input("Opción: ").strip()
    if op == "1":
        sem = input("Semilla (vacío = al azar): ").strip()
        sortear(int(sem) if sem else None)
    elif op == "2":
        ruta = input("Carpeta del intento: ").strip()
        corregir(Path(ruta))


def indice() -> None:
    print("Orden de trabajo:")
    for i, paso in enumerate(ORDEN, 1):
        print(f"  {i:2}. {paso}")
    print("Detalle en INDICE.md y README.md.")


def menu() -> None:
    while True:
        print(
            """
LMSGI — recuperación
  1. Ejercicios guiados
  2. Ejercicios prácticos
  3. Tests tipo examen
  4. Examen de práctica
  5. Índice y orden
  0. Salir
"""
        )
        op = input("Elige: ").strip()
        if op == "1":
            menu_guiados()
        elif op == "2":
            menu_practicas()
        elif op == "3":
            menu_tests()
        elif op == "4":
            menu_examen()
        elif op == "5":
            indice()
        elif op in {"0", "q", "salir"}:
            return
        else:
            print("Opción no válida.")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Repaso LMSGI para el alumno")
    p.add_argument("orden", nargs="?", help="comprobar | examen | corregir | test | indice")
    p.add_argument("resto", nargs="*")
    p.add_argument("--semilla", type=int, default=None)
    args = p.parse_args(argv)
    if not args.orden:
        menu()
        return 0
    if args.orden == "comprobar" and args.resto:
        r = comprobar(args.resto[0])
        return 0 if r.aprobado else 1
    if args.orden == "examen":
        sortear(args.semilla)
        return 0
    if args.orden == "corregir" and args.resto:
        corregir(Path(args.resto[0]))
        return 0
    if args.orden == "test" and args.resto:
        correr_test(args.resto[0], interactivo=True)
        return 0
    if args.orden == "indice":
        indice()
        return 0
    p.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
