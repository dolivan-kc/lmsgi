#!/usr/bin/env python3
"""Repaso LMSGI: un solo punto de entrada para el alumno."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from lib.catalogo import GUIADOS, MINIMOS, ORDEN, PRACTICAS, TITULOS, normalizar_codigo, siguiente_de
from lib.correr import comprobar, mostrar_encargo
from lib.examen import corregir, sortear
from lib.progreso import cargar
from lib.rutas import INTENTOS
from lib.tests import correr as correr_test


def _lista(pares: list[tuple[str, str]]) -> None:
    hechos = cargar().get("hechos", {})
    for i, (codigo, titulo) in enumerate(pares, 1):
        marca = "hecho" if hechos.get(codigo, {}).get("aprobado") else "pendiente"
        print(f"  {i:2}. [{marca}] {codigo}  {titulo}")


def _preguntar(mensaje: str) -> str:
    try:
        return input(mensaje).strip()
    except EOFError:
        print("\nSesión cerrada.")
        raise
    except KeyboardInterrupt:
        print("\nSesión cerrada.")
        raise


def _abrir_y_comprobar(codigo: str, pares: list[tuple[str, str]]) -> None:
    mostrar_encargo(codigo)
    print("Si aún no lo has editado, ábrelo, complétalo y guarda.")
    try:
        seguir = _preguntar("Pulsa Intro para comprobar. 0 vuelve: ")
    except (EOFError, KeyboardInterrupt):
        return
    if seguir in {"0", "q"}:
        return
    resultado = comprobar(codigo, mostrar=False)
    if resultado.aprobado:
        sig = siguiente_de(codigo)
        if sig:
            tipo = "guiados, opción 1" if sig in {c for c, _ in GUIADOS} else "prácticos, opción 2"
            print(f"Siguiente: {sig}. Entra en {tipo} y elige ese código o su número.")
        else:
            print("Siguiente: el test de la unidad, opción 3, o el examen, opción 4.")
    try:
        _preguntar("Pulsa Intro para ver otra vez la lista. ")
    except (EOFError, KeyboardInterrupt):
        return


def menu_guiados() -> None:
    while True:
        print("\nEjercicios guiados (rellenar huecos). UD01, luego UD02, luego UD03.")
        print("Elige un número. Abre el fichero que te indique, complétalo y vuelve a pulsar el mismo número.")
        _lista(GUIADOS)
        print("  0. Volver")
        try:
            op = _preguntar("Número o código: ")
        except (EOFError, KeyboardInterrupt):
            return
        if op in {"0", ""}:
            return
        codigo = _resolver(op, GUIADOS)
        if codigo:
            _abrir_y_comprobar(codigo, GUIADOS)


def menu_practicas() -> None:
    while True:
        print("\nEjercicios prácticos (hacer la página o el documento).")
        print("Elige un número. Abre el fichero que te indique, complétalo y vuelve a pulsar el mismo número.")
        _lista(PRACTICAS)
        print("  0. Volver")
        try:
            op = _preguntar("Número o código: ")
        except (EOFError, KeyboardInterrupt):
            return
        if op in {"0", ""}:
            return
        codigo = _resolver(op, PRACTICAS)
        if codigo:
            _abrir_y_comprobar(codigo, PRACTICAS)


def _resolver(op: str, pares: list[tuple[str, str]]) -> str | None:
    if op.isdigit():
        i = int(op)
        if 1 <= i <= len(pares):
            return pares[i - 1][0]
        print("No reconozco esa opción.")
        return None
    codigo = normalizar_codigo(op)
    for c, _ in pares:
        if c == codigo:
            return c
    print(f"No reconozco {op}. Prueba el número de la lista o el código de INDICE.md.")
    return None


def menu_tests() -> None:
    print("\nTest de una unidad. Hazlo después de los ejercicios de esa unidad.")
    print("Mínimos: UD01 5/6, UD02 12/16, UD03 4/5.")
    print("  1. UD01")
    print("  2. UD02")
    print("  3. UD03")
    print("  0. Volver")
    try:
        op = _preguntar("Unidad: ")
    except (EOFError, KeyboardInterrupt):
        return
    if op in {"0", ""}:
        return
    mapa = {"1": "ud01", "2": "ud02", "3": "ud03", "ud01": "ud01", "ud02": "ud02", "ud03": "ud03"}
    if op.lower() in mapa:
        correr_test(mapa[op.lower()])
    else:
        print("Unidad no válida. Elige 1, 2, 3 o 0.")


def _listar_intentos() -> list[Path]:
    if not INTENTOS.is_dir():
        return []
    return sorted(
        [p for p in INTENTOS.iterdir() if p.is_dir() and (p / "intento.json").is_file()],
        key=lambda p: p.name,
    )


def menu_examen() -> None:
    print("\nExamen de práctica (al final del recorrido)")
    print("  1. Sortear un intento nuevo")
    print("  2. Corregir un intento")
    print("  0. Volver")
    try:
        op = _preguntar("Opción: ")
    except (EOFError, KeyboardInterrupt):
        return
    if op in {"0", ""}:
        return
    if op == "1":
        print("La semilla déjala vacía. Solo sirve para repetir el mismo examen.")
        try:
            sem = _preguntar("Semilla (vacío = al azar): ")
        except (EOFError, KeyboardInterrupt):
            return
        try:
            carpeta = sortear(int(sem) if sem else None)
        except ValueError:
            print("La semilla tiene que ser un número, o vacía.")
            return
        print(f"El enunciado está en {carpeta / 'enunciado.md'}.")
        print("Las respuestas, en respuestas.json. Cuando acabes, opción 4 y luego 2.")
    elif op == "2":
        intentos = _listar_intentos()
        if not intentos:
            print("No hay intentos. Primero sortea uno con la opción 1.")
            return
        print("Intentos:")
        for i, p in enumerate(intentos, 1):
            print(f"  {i}. {p.name}")
        print("  0. Volver")
        try:
            elegido = _preguntar("Número, o Intro para el último: ")
        except (EOFError, KeyboardInterrupt):
            return
        if elegido in {"0"}:
            return
        if not elegido:
            corregir(intentos[-1])
            return
        if elegido.isdigit() and 1 <= int(elegido) <= len(intentos):
            corregir(intentos[int(elegido) - 1])
            return
        ruta = Path(elegido)
        if not ruta.is_absolute():
            candidato = INTENTOS / elegido
            if candidato.is_dir():
                ruta = candidato
        corregir(ruta)
    else:
        print("Opción no válida.")


def indice() -> None:
    print("Orden de trabajo (este es el orden, no el del menú agrupado):")
    n = 1
    guiados = {c for c, _ in GUIADOS}
    practicas = {c for c, _ in PRACTICAS}
    for paso in ORDEN:
        if paso in guiados or paso in practicas:
            print(f"  {n:2}. {paso}  {TITULOS[paso]}")
        else:
            print(f"  {n:2}. {paso}")
        n += 1
    print("Para hacerlo: pulsa 1 o 2 y el número de esa lista, o ejecuta:")
    print("  python3 repaso.py comprobar CODIGO")
    print("Códigos y ficheros: INDICE.md.")


def menu() -> None:
    while True:
        print(
            """
LMSGI — recuperación
Empieza por 1, ejercicio 1. Abre el fichero que te indique, complétalo y vuelve a pulsar el mismo número para comprobar.
El orden de estudio está en la opción 5 y en INDICE.md. El menú agrupa guiados, prácticas, tests y examen.
  1. Guiados (rellenar huecos)
  2. Prácticas (hacer la página)
  3. Test de una unidad
  4. Examen de práctica (al final)
  5. Índice y orden
  0. Salir
"""
        )
        try:
            op = _preguntar("Elige: ")
        except (EOFError, KeyboardInterrupt):
            return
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
            codigo = normalizar_codigo(op)
            if codigo in TITULOS:
                comprobar(codigo)
            else:
                print("Opción no válida.")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Repaso LMSGI para el alumno")
    p.add_argument("orden", nargs="?", help="comprobar | examen | corregir | test | indice")
    p.add_argument("resto", nargs="*")
    p.add_argument("--semilla", type=int, default=None)
    args = p.parse_args(argv)
    try:
        if not args.orden:
            menu()
            return 0
        if args.orden == "comprobar":
            if not args.resto:
                print("Indica el código. Ejemplo: python3 repaso.py comprobar ud01-a1")
                print("Los códigos están en INDICE.md.")
                return 2
            r = comprobar(args.resto[0])
            return 0 if r.aprobado else 1
        if args.orden == "examen":
            sortear(args.semilla)
            return 0
        if args.orden == "corregir":
            ruta = Path(args.resto[0]) if args.resto else None
            return corregir(ruta)
        if args.orden == "test":
            if not args.resto:
                print("Indica la unidad: python3 repaso.py test ud01")
                return 2
            unidad = args.resto[0].strip().lower()
            aciertos, total = correr_test(unidad, interactivo=True)
            if total == 0:
                return 1
            minimo, _ = MINIMOS.get(f"{unidad}-c", (0, 0))
            return 0 if aciertos >= minimo else 1
        if args.orden == "indice":
            indice()
            return 0
        p.print_help()
        return 2
    except (EOFError, KeyboardInterrupt):
        print("Sesión cerrada.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
