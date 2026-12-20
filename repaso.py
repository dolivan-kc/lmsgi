#!/usr/bin/env python3
"""Repaso LMSGI: un solo punto de entrada para el alumno."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from lib.cli import indice, menu, orden_comprobar, orden_test
from lib.examen import corregir, sortear


def _color_pedido(args: argparse.Namespace) -> bool | None:
    if args.sin_color:
        return False
    if args.color:
        return True
    return None


def _arrancar_tui(color: bool | None) -> int:
    from lib.tui import arrancar

    arrancar(color)
    return 0


def _arrancar_gui() -> int:
    try:
        from lib.gui import arrancar
    except ImportError:
        print("La ventana no está disponible en este Python.")
        print("En Windows y en macOS, instala Python desde https://www.python.org/downloads/")
        print("Ese instalador incluye la ventana. No hace falta ningún paquete pip.")
        print("Mientras tanto puedes practicar con la terminal.")
        return 1
    try:
        arrancar()
    except RuntimeError:
        print("No se ha podido abrir la ventana.")
        print("Abre el programa desde Terminal o PowerShell, con la pantalla del ordenador encendida.")
        return 1
    except Exception as exc:
        # TclError y similares: mensaje corto, sin asustar.
        nombre = type(exc).__name__
        if nombre == "TclError" or "display" in str(exc).lower():
            print("No se ha podido abrir la ventana.")
            print("Abre el programa desde Terminal o PowerShell, con la pantalla del ordenador encendida.")
            return 1
        raise
    return 0


def _inicio(color: bool | None) -> int:
    """Primera pantalla: dos botones, terminal o interfaz."""
    modo = None
    try:
        from lib.gui import elegir_inicio, ventana_disponible

        if ventana_disponible():
            modo = elegir_inicio()
    except ImportError:
        modo = None
    except Exception as exc:
        nombre = type(exc).__name__
        if nombre != "TclError" and "display" not in str(exc).lower():
            raise
        modo = None
    if modo is None and sys.stdin.isatty():
        from lib.tui import portada

        modo = portada(color)
    elif modo is None and not sys.stdin.isatty():
        print("Abre Terminal o PowerShell en esta carpeta y ejecuta el arranque.")
        print("En macOS:  python3 repaso.py")
        print("En Windows:  py repaso.py")
        print("Si py no responde:  python repaso.py")
        return 0
    if modo == "tui":
        return _arrancar_tui(color)
    if modo == "gui":
        return _arrancar_gui()
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Repaso LMSGI para el alumno")
    p.add_argument("orden", nargs="?", help="comprobar | examen | corregir | test | indice")
    p.add_argument("resto", nargs="*")
    p.add_argument("--semilla", type=int, default=None)
    p.add_argument("--tui", action="store_true", help="abre la terminal con colores")
    p.add_argument("--gui", action="store_true", help="abre la ventana")
    p.add_argument("--cli", action="store_true", help="abre la consola sencilla")
    p.add_argument("--color", action="store_true", help="fuerza el color en la terminal")
    p.add_argument("--sin-color", action="store_true", help="apaga el color en la terminal")
    args = p.parse_args(argv)
    color = _color_pedido(args)
    try:
        if args.gui:
            return _arrancar_gui()
        if args.tui:
            return _arrancar_tui(color)
        if args.cli and not args.orden:
            menu()
            return 0
        if not args.orden:
            return _inicio(color)
        if args.orden == "comprobar":
            codigo = args.resto[0] if args.resto else None
            return orden_comprobar(codigo)
        if args.orden == "examen":
            sortear(args.semilla)
            return 0
        if args.orden == "corregir":
            ruta = Path(args.resto[0]) if args.resto else None
            return corregir(ruta)
        if args.orden == "test":
            unidad = args.resto[0] if args.resto else None
            return orden_test(unidad)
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
