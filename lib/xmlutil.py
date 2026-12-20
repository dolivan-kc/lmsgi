"""Parseo XML y utilidades de bien formado."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

from lib.texto import hay_hueco, sin_comentarios_xml


def leer_xml(ruta: Path) -> tuple[ET.Element | None, str, list[str]]:
    if not ruta.is_file():
        return None, "", [f"no existe el fichero {ruta}"]
    texto = ruta.read_text(encoding="utf-8")
    errores: list[str] = []
    if hay_hueco(sin_comentarios_xml(texto)):
        errores.append("queda algún hueco ___")
    try:
        raiz = ET.fromstring(texto.encode("utf-8"))
    except ET.ParseError as exc:
        return None, texto, errores + [f"el XML no está bien formado: {exc}"]
    return raiz, texto, errores


def local(tag: str) -> str:
    if tag.startswith("{"):
        return tag.split("}", 1)[1]
    return tag


def ns(tag: str) -> str:
    if tag.startswith("{"):
        return tag[1:].split("}", 1)[0]
    return ""


def primera_linea_util(texto: str) -> str:
    dentro_comentario = False
    for linea in texto.splitlines():
        s = linea.strip()
        if not s:
            continue
        if dentro_comentario:
            if "-->" in s:
                dentro_comentario = False
            continue
        if s.startswith("<!--"):
            if "-->" not in s:
                dentro_comentario = True
            continue
        return s
    return ""


AMP_SUELTO = re.compile(r"&(?!(?:lt|gt|amp|quot|apos|#\d+|#x[0-9A-Fa-f]+);)")


def amp_suelto(texto: str) -> bool:
    return bool(AMP_SUELTO.search(sin_comentarios_xml(texto)))
