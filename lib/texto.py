"""Texto de ejercicios: comentarios, huecos y respuestas de relleno."""

from __future__ import annotations

import re

COMENTARIO_XML = re.compile(r"<!--.*?-->", re.S)
COMENTARIO_CSS = re.compile(r"/\*.*?\*/", re.S)
HUECO = "___"


def sin_comentarios_xml(texto: str) -> str:
    return COMENTARIO_XML.sub("", texto or "")


def sin_comentarios_html(texto: str) -> str:
    return COMENTARIO_XML.sub("", texto or "")


def sin_comentarios_css(texto: str) -> str:
    return COMENTARIO_CSS.sub("", texto or "")


def comentarios_xml(texto: str) -> list[str]:
    return [m.group(0) for m in COMENTARIO_XML.finditer(texto or "")]


def hay_hueco(texto: str) -> bool:
    return HUECO in (texto or "")


def lleno(valor: str | None) -> bool:
    s = (valor or "").strip()
    if not s or HUECO in s:
        return False
    return True


def es_relleno(valor: str | None) -> bool:
    """True si el alumno dejó vacío, un hueco o un texto de mentira."""
    s = (valor or "").strip()
    if not lleno(s):
        return True
    bajo = s.lower()
    if bajo in {
        "x",
        "xx",
        "xxx",
        "xxxx",
        "todo",
        "texto",
        "aqui",
        "aquí",
        "pendiente",
        "respuesta",
        "no se",
        "no sé",
        "nose",
        "n/a",
        "na",
        "asdf",
        "qwerty",
        "patata",
        ".",
        "..",
        "...",
        "-",
        "?",
    }:
        return True
    if re.fullmatch(r"[_\W]+", s):
        return True
    if re.fullmatch(r"(.)\1{2,}", s):
        return True
    if re.fullmatch(r"x+", bajo):
        return True
    return False


def cifra_unica(texto: str) -> int | None:
    """Un número de respuesta. Rechaza negaciones. Si hay cálculo, usa el último."""
    bruto = (texto or "").strip()
    if not lleno(bruto) or es_relleno(bruto):
        return None
    bajo = bruto.lower()
    if re.search(r"\b(no|nunca|incorrecto|falso|mal)\b", bajo):
        return None
    nums = re.findall(r"-?\d+", bruto)
    if not nums:
        return None
    return int(nums[-1])


def primera_tarea(texto: str) -> str:
    for comentario in comentarios_xml(texto):
        cuerpo = comentario[4:-3].strip()
        if cuerpo:
            return " ".join(cuerpo.split())
    m = COMENTARIO_CSS.search(texto or "")
    if m:
        return " ".join(m.group(0)[2:-2].split())
    for linea in (texto or "").splitlines():
        s = linea.strip()
        if s:
            return s
    return ""
