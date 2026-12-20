"""Autochecks de UD01 XML."""

from __future__ import annotations

import re
from pathlib import Path

from lib.resultado import Resultado
from lib.rutas import EJERCICIOS
from lib.xmlutil import AMP_SUELTO, leer_xml, local, ns, primera_linea_util


def _base(codigo: str, rel: str) -> tuple[Resultado, Path]:
    ruta = EJERCICIOS / rel
    return Resultado(codigo, str(ruta.relative_to(EJERCICIOS.parent))), ruta


def a1() -> Resultado:
    r, ruta = _base("ud01-a1", "ud01/a1.xml")
    raiz, texto, errs = leer_xml(ruta)
    for e in errs:
        r.fallo(e)
    if raiz is None:
        return r
    r.ok("el XML parsea")
    primera = primera_linea_util(texto)
    if primera == '<?xml version="1.0" encoding="utf-8"?>':
        r.ok("la primera línea es la declaración pedida")
    else:
        r.fallo("la primera línea debe ser exactamente <?xml version=\"1.0\" encoding=\"utf-8\"?>")
    if local(raiz.tag) == "persona":
        r.ok("el elemento raíz es persona")
    else:
        r.fallo("el elemento raíz debe ser persona")
    hijos = list(raiz)
    nombres = [local(h.tag) for h in hijos]
    if "nombre" in nombres and "edad" in nombres:
        r.ok("están los hijos nombre y edad")
    else:
        r.fallo("faltan los elementos nombre y/o edad")
    ident = raiz.get("id", "")
    if ident and ident != "___":
        r.ok("el atributo id va con valor")
    else:
        r.fallo("falta el atributo id entre comillas en persona")
    if "___" not in texto:
        r.ok("no queda ningún hueco ___")
    return r


def a2() -> Resultado:
    r, ruta = _base("ud01-a2", "ud01/a2.xml")
    raiz, texto, errs = leer_xml(ruta)
    for e in errs:
        r.fallo(e)
    if raiz is None:
        return r
    r.ok("el documento corregido parsea")
    if re.search(r'encoding\s*=\s*"utf-8"', texto) or re.search(r"encoding\s*=\s*'utf-8'", texto):
        r.ok("encoding lleva comillas")
    else:
        r.fallo("encoding debe ir entre comillas")
    ids = re.findall(r'\bid\s*=\s*"[^"]*"', texto)
    if len(ids) == 1:
        r.ok("hay un solo atributo id")
    else:
        r.fallo("el atributo id no puede repetirse en el mismo elemento")
    if "</titulo>" in texto or "</TITULO>" in texto:
        r.ok("el cierre de titulo lleva barra")
    else:
        r.fallo("el cierre de titulo debe ser </titulo>")
    if re.search(r"<titulo>", texto, re.I) and not re.search(r"<1", texto):
        r.ok("ningún nombre de elemento empieza por dígito")
    else:
        r.fallo("un nombre de elemento no puede empezar por dígito")
    suelto = False
    if raiz.text and raiz.text.strip() and raiz.text.strip() not in {""}:
        # texto suelto directo en la raíz
        if raiz.text.strip():
            suelto = True
    # aceptamos texto dentro de hijos
    if any((h.text or "").strip() for h in raiz):
        if not (raiz.text or "").strip():
            suelto = False
    if suelto:
        r.fallo("hay texto suelto fuera de un elemento hijo")
    else:
        r.ok("el texto va dentro de un elemento")
    return r


def a3() -> Resultado:
    r, ruta = _base("ud01-a3", "ud01/a3.xml")
    raiz, texto, errs = leer_xml(ruta)
    for e in errs:
        r.fallo(e)
    if AMP_SUELTO.search(texto):
        r.fallo("queda algún & suelto; en XML se escribe &amp;")
    else:
        r.ok("no queda ningún & suelto")
    if raiz is None:
        return r
    r.ok("el XML parsea")
    uri = "http://aula.local/persona"
    if raiz.get("xmlns:p") == uri or any(
        (k == "xmlns:p" and v == uri) for k, v in raiz.attrib.items()
    ):
        r.ok("xmlns:p declara la URI dada")
    else:
        # ElementTree a veces no expone xmlns en attrib igual
        if f'xmlns:p="{uri}"' in texto:
            r.ok("xmlns:p declara la URI dada")
        else:
            r.fallo(f'debe declararse xmlns:p="{uri}"')
    if "{http://aula.local/persona}nombre" in {h.tag for h in raiz.iter()} or "<p:nombre" in texto:
        r.ok("el nombre que choca lleva prefijo p")
    else:
        r.fallo("el elemento nombre que choca debe ir como p:nombre")
    if "<p:apellidos" in texto or any(local(h.tag) == "apellidos" and ns(h.tag) for h in raiz.iter()):
        r.ok("apellidos lleva prefijo")
    else:
        r.fallo("el elemento apellidos que choca debe ir prefijado")
    if re.search(r"<nombre>", texto) and not re.search(r"<p:nombre>[\s\S]*<nombre>", texto):
        # hotel name without prefix should remain
        r.ok("el nombre que no choca sigue sin prefijo")
    elif "<nombre>" in texto:
        r.ok("el nombre que no choca sigue sin prefijo")
    else:
        r.fallo("el <nombre> del hotel no debe llevar prefijo")
    if "<dni>" in texto and "<p:dni>" not in texto:
        r.ok("dni sigue sin prefijo")
    else:
        r.fallo("dni no choca: déjalo sin prefijo")
    return r


def b1() -> Resultado:
    r, ruta = _base("ud01-b1", "ud01/b1.xml")
    raiz, texto, errs = leer_xml(ruta)
    for e in errs:
        r.fallo(e)
    if raiz is None:
        return r
    r.ok("el XML parsea")
    if "<!--" in texto and "-->" in texto:
        r.ok("hay un comentario XML")
    else:
        r.fallo("el enunciado pide un comentario <!-- ... -->")
    if "año" in texto or "<año" in texto:
        r.fallo("no uses eñe ni acentos en nombres de elemento; escribe anyo")
    else:
        r.ok("no hay nombre de elemento con eñe")
    registros = [e for e in raiz.iter() if e.get("id")]
    if len(registros) >= 2:
        r.ok("hay al menos dos registros con id")
    else:
        r.fallo("cada ficha debe llevar id en atributo; hacen falta al menos dos")
    plataformas = [e for e in raiz.iter() if local(e.tag) == "plataforma"]
    if len(plataformas) >= 2:
        r.ok("la lista de plataformas usa elementos repetidos")
    else:
        r.fallo("cada valor de la lista va en su propio elemento plataforma")
    precios = [e for e in raiz.iter() if local(e.tag) == "precio"]
    if precios and all("€" not in ((p.text or "") + "".join(p.itertext())) for p in precios):
        if all(p.get("moneda") == "EUR" for p in precios):
            r.ok("el precio lleva moneda EUR y no el símbolo en el texto")
        else:
            r.fallo('el precio debe llevar moneda="EUR"')
    else:
        r.fallo("hace falta un elemento precio sin el símbolo € dentro")
    if 'disponible=""' in texto or "<etiquetas/>" in texto or "<etiquetas></etiquetas>" in texto:
        r.ok("el opcional ausente aparece vacío")
    else:
        r.fallo('el campo opcional ausente va como disponible="" o la lista vacía como <etiquetas/>')
    if "<anyo>" in texto or any(local(e.tag) == "anyo" for e in raiz.iter()):
        r.ok("el año se llama anyo")
    else:
        r.fallo("el año va en el elemento anyo")
    return r


CHECKS = {
    "ud01-a1": a1,
    "ud01-a2": a2,
    "ud01-a3": a3,
    "ud01-b1": b1,
}
