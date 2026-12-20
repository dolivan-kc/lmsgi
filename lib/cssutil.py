"""Comprobaciones sencillas de una hoja CSS."""

from __future__ import annotations

import re
from pathlib import Path


def leer_css(ruta: Path) -> tuple[str, list[str]]:
    if not ruta.is_file():
        return "", [f"no existe el fichero {ruta}"]
    texto = ruta.read_text(encoding="utf-8")
    return texto, errores_css(texto)


def errores_css(texto: str) -> list[str]:
    limpio = re.sub(r"/\*.*?\*/", "", texto, flags=re.S)
    errores: list[str] = []
    if limpio.count("{") != limpio.count("}"):
        errores.append("las llaves { } no están equilibradas")
    if "___" in limpio:
        errores.append("queda algún hueco ___")
    return errores


def reglas(texto: str) -> list[tuple[str, str]]:
    limpio = re.sub(r"/\*.*?\*/", "", texto, flags=re.S)
    halladas: list[tuple[str, str]] = []
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", limpio):
        halladas.append((m.group(1).strip(), m.group(2).strip()))
    return halladas


def declaraciones(bloque: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for parte in bloque.split(";"):
        if ":" not in parte:
            continue
        k, v = parte.split(":", 1)
        out[k.strip().lower()] = v.strip().lower()
    return out


def tiene_propiedad(texto: str, selector_parte: str, prop: str, valor_parte: str | None = None) -> bool:
    sel_busca = selector_parte.lower()
    prop = prop.lower()
    for sel, bloque in reglas(texto):
        if sel_busca not in sel.lower():
            continue
        decls = declaraciones(bloque)
        if prop not in decls:
            continue
        if valor_parte is None:
            return True
        buscado = valor_parte.lower()
        valor = decls[prop]
        if buscado.endswith("%") or buscado.endswith("px"):
            if buscado.replace(" ", "") in valor.replace(" ", ""):
                return True
        elif buscado == valor or re.search(rf"(^|[^0-9a-z-]){re.escape(buscado)}([^0-9a-z-]|$)", valor):
            return True
    return False


def px(valor: str) -> float | None:
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*px", valor)
    if m:
        return float(m.group(1))
    m = re.search(r"^(-?\d+(?:\.\d+)?)$", valor.strip())
    if m:
        return float(m.group(1))
    return None
