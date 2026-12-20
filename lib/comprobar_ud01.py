"""Autochecks de UD01 XML."""

from __future__ import annotations

import re
from pathlib import Path

from lib.resultado import Resultado
from lib.rutas import EJERCICIOS
from lib.texto import es_relleno, lleno, sin_comentarios_xml
from lib.xmlutil import amp_suelto, leer_xml, local, ns, primera_linea_util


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
    if lleno(ident):
        r.ok("el atributo id va con valor")
    else:
        r.fallo("falta el atributo id entre comillas en persona")
    for hijo in hijos:
        if local(hijo.tag) in {"nombre", "edad"} and not lleno(hijo.text):
            r.fallo(f"el elemento {local(hijo.tag)} no puede quedar vacío ni con ___")
    if "___" not in sin_comentarios_xml(texto):
        r.ok("no queda ningún hueco ___")
    return r


def a2() -> Resultado:
    r, ruta = _base("ud01-a2", "ud01/a2.xml")
    raiz, texto, errs = leer_xml(ruta)
    cuerpo = sin_comentarios_xml(texto)
    for e in errs:
        r.fallo(e)
    if raiz is None:
        return r
    r.ok("el documento corregido parsea")
    if re.search(r'encoding\s*=\s*"utf-8"', cuerpo) or re.search(r"encoding\s*=\s*'utf-8'", cuerpo):
        r.ok("encoding lleva comillas")
    else:
        r.fallo("encoding debe ir entre comillas")
    ids = re.findall(r'\bid\s*=\s*"[^"]*"', cuerpo)
    if len(ids) == 1:
        r.ok("hay un solo atributo id")
    else:
        r.fallo("el atributo id no puede repetirse en el mismo elemento")
    if "</titulo>" in cuerpo or "</TITULO>" in cuerpo:
        r.ok("el cierre de titulo lleva barra")
    else:
        r.fallo("el cierre de titulo debe ser </titulo>")
    if re.search(r"<titulo>", cuerpo, re.I) and not re.search(r"<1", cuerpo):
        r.ok("ningún nombre de elemento empieza por dígito")
    else:
        r.fallo("un nombre de elemento no puede empezar por dígito")
    suelto = False
    if raiz.text and raiz.text.strip() and raiz.text.strip() not in {""}:
        if raiz.text.strip():
            suelto = True
    if any((h.text or "").strip() for h in raiz):
        if not (raiz.text or "").strip():
            suelto = False
    if suelto:
        r.fallo("hay texto suelto fuera de un elemento hijo")
    else:
        r.ok("el texto va dentro de un elemento")
    if local(raiz.tag) != "ficha":
        r.fallo("el documento sigue siendo la ficha del ejercicio")
    textos = " ".join((e.text or "") for e in raiz.iter())
    if "Taller de marcas" not in textos or "Aula" not in textos:
        r.fallo("conserva el texto de la ficha: título y autor")
    if not any(local(e.tag) == "autor" for e in raiz.iter()):
        r.fallo("el autor debe quedar en un elemento autor, no en uno que empiece por dígito")
    return r


def a3() -> Resultado:
    r, ruta = _base("ud01-a3", "ud01/a3.xml")
    raiz, texto, errs = leer_xml(ruta)
    cuerpo = sin_comentarios_xml(texto)
    for e in errs:
        r.fallo(e)
    if amp_suelto(texto):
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
        if f'xmlns:p="{uri}"' in cuerpo:
            r.ok("xmlns:p declara la URI dada")
        else:
            r.fallo(f'debe declararse xmlns:p="{uri}"')
    if "{http://aula.local/persona}nombre" in {h.tag for h in raiz.iter()} or "<p:nombre" in cuerpo:
        r.ok("el nombre que choca lleva prefijo p")
    else:
        r.fallo("el elemento nombre que choca debe ir como p:nombre")
    if "<p:apellidos" in cuerpo or any(local(h.tag) == "apellidos" and ns(h.tag) for h in raiz.iter()):
        r.ok("apellidos lleva prefijo")
    else:
        r.fallo("el elemento apellidos que choca debe ir prefijado")
    if re.search(r"<nombre>", cuerpo) and not re.search(r"<p:nombre>[\s\S]*<nombre>", cuerpo):
        r.ok("el nombre que no choca sigue sin prefijo")
    elif "<nombre>" in cuerpo:
        r.ok("el nombre que no choca sigue sin prefijo")
    else:
        r.fallo("el <nombre> del hotel no debe llevar prefijo")
    if "<dni>" in cuerpo and "<p:dni>" not in cuerpo:
        r.ok("dni sigue sin prefijo")
    else:
        r.fallo("dni no choca: déjalo sin prefijo")
    empresa = next((e for e in raiz.iter() if local(e.tag) == "empresa"), None)
    if empresa is None or "Sala" not in ((empresa.text or "") + "".join(empresa.itertext())):
        r.fallo("el texto de la empresa debe seguir en el elemento empresa, con el & escapado")
    return r


def b1() -> Resultado:
    r, ruta = _base("ud01-b1", "ud01/b1.xml")
    raiz, texto, errs = leer_xml(ruta)
    cuerpo = sin_comentarios_xml(texto)
    for e in errs:
        r.fallo(e)
    if raiz is None:
        return r
    r.ok("el XML parsea")
    if "<!--" in texto and "-->" in texto:
        r.ok("hay un comentario XML")
    else:
        r.fallo("el enunciado pide un comentario <!-- ... -->")
    nombres = [local(e.tag) for e in raiz.iter()]
    if any((not n.isascii()) or "ñ" in n.lower() or n.lower() == "año" for n in nombres):
        r.fallo("no uses eñe ni acentos en nombres de elemento; escribe anyo")
    else:
        r.ok("no hay nombre de elemento con eñe")
    registros = [e for e in raiz.iter() if lleno(e.get("id"))]
    if len(registros) >= 2:
        r.ok("hay al menos dos registros con id")
    else:
        r.fallo("cada ficha debe llevar id en atributo; hacen falta al menos dos")
    plataformas = [e for e in raiz.iter() if local(e.tag) == "plataforma"]
    if len(plataformas) >= 2 and all(lleno(p.text) and not es_relleno(p.text) for p in plataformas):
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
    vacio_disp = any(
        local(e.tag) == "disponible" and e.get("disponible") == "" or (
            local(e.tag) == "disponible" and (e.text or "") == "" and "disponible" in e.attrib
        )
        for e in raiz.iter()
    )
    if 'disponible=""' in cuerpo or "<etiquetas/>" in cuerpo or "<etiquetas></etiquetas>" in cuerpo or vacio_disp:
        r.ok("el opcional ausente aparece vacío")
    else:
        r.fallo('el campo opcional ausente va como disponible="" o la lista vacía como <etiquetas/>')
    anyos = [e for e in raiz.iter() if local(e.tag) == "anyo"]
    if anyos and all(lleno(a.text) for a in anyos):
        r.ok("el año se llama anyo")
    else:
        r.fallo("el año va en el elemento anyo")
    titulos = [(e.text or "").strip() for e in raiz.iter() if local(e.tag) in {"titulo", "title"}]
    if "Isla Norte" in titulos and "Patio" in titulos:
        r.ok("están las dos fichas de la tabla")
    else:
        r.fallo("pasa las dos fichas de la tabla: Isla Norte y Patio")
    return r


CHECKS = {
    "ud01-a1": a1,
    "ud01-a2": a2,
    "ud01-a3": a3,
    "ud01-b1": b1,
}
