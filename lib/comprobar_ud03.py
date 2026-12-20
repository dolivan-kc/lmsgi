"""Autochecks de UD03 sindicación."""

from __future__ import annotations

import re
from pathlib import Path

from lib.htmltree import dentro_de, leer_html
from lib.resultado import Resultado
from lib.rutas import EJERCICIOS
from lib.xmlutil import AMP_SUELTO, leer_xml, local, ns

RFC3339 = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:Z|[+-]\d{2}:\d{2})$")
ATOM_NS = "http://www.w3.org/2005/Atom"


def _hijos(elem, nombre: str):
    return [h for h in list(elem) if local(h.tag) == nombre]


def a1() -> Resultado:
    ruta = EJERCICIOS / "ud03/a1.rss"
    r = Resultado("ud03-a1", "ejercicios/ud03/a1.rss")
    raiz, texto, errs = leer_xml(ruta)
    for e in errs:
        r.fallo(e)
    if raiz is None:
        return r
    r.ok("el XML está bien formado")
    if local(raiz.tag) == "rss" and raiz.get("version") == "2.0":
        r.ok('la raíz es rss version="2.0"')
    else:
        r.fallo('la raíz debe ser <rss version="2.0">')
    canales = _hijos(raiz, "channel")
    if not canales:
        r.fallo("falta channel")
        return r
    ch = canales[0]
    for tag in ("title", "link", "description"):
        hs = _hijos(ch, tag)
        if hs and (hs[0].text or "").strip():
            r.ok(f"channel tiene {tag}")
        else:
            r.fallo(f"channel necesita {tag} no vacío")
    items = _hijos(ch, "item")
    if items and (_hijos(items[0], "title") or _hijos(items[0], "description")):
        r.ok("hay un item con title o description")
    else:
        r.fallo("hace falta un item con title o description")
    if items:
        for tag in ("title", "link", "description", "guid"):
            if not _hijos(items[0], tag):
                r.fallo(f"el item de este ejercicio debe incluir {tag}")
    return r


def a2() -> Resultado:
    ruta = EJERCICIOS / "ud03/a2.atom"
    r = Resultado("ud03-a2", "ejercicios/ud03/a2.atom")
    raiz, texto, errs = leer_xml(ruta)
    for e in errs:
        r.fallo(e)
    if raiz is None:
        return r
    r.ok("el XML está bien formado")
    if local(raiz.tag) == "feed" and ns(raiz.tag) == ATOM_NS:
        r.ok("la raíz es feed con el xmlns de Atom")
    else:
        r.fallo(f'la raíz debe ser <feed xmlns="{ATOM_NS}">')
    for tag in ("id", "title", "updated"):
        hs = _hijos(raiz, tag)
        if hs and (hs[0].text or "").strip():
            r.ok(f"feed tiene {tag}")
        else:
            r.fallo(f"feed necesita {tag}")
    updated = _hijos(raiz, "updated")
    if updated and RFC3339.match((updated[0].text or "").strip()):
        r.ok("updated del feed está en RFC 3339")
    else:
        r.fallo("updated debe ser AAAA-MM-DDTHH:MM:SSZ o con desfase ±HH:MM")
    if _hijos(raiz, "author"):
        r.ok("hay author en el feed")
    else:
        r.fallo("este ejercicio pide author/name en el feed")
    entries = _hijos(raiz, "entry")
    if not entries:
        r.fallo("falta una entry")
        return r
    ids = []
    for i, ent in enumerate(entries, 1):
        for tag in ("id", "title", "updated"):
            if not _hijos(ent, tag):
                r.fallo(f"la entry {i} necesita {tag}")
        eid = _hijos(ent, "id")
        if eid:
            ids.append((eid[0].text or "").strip())
        if not _hijos(ent, "summary"):
            r.fallo("la entry de este ejercicio pide summary")
    if ids and len(ids) == len(set(ids)):
        r.ok("el id de la entry no se repite")
    return r


def a3() -> Resultado:
    ruta = EJERCICIOS / "ud03/a3.html"
    r = Resultado("ud03-a3", "ejercicios/ud03/a3.html")
    raiz, texto, errs = leer_html(ruta)
    for e in errs:
        r.fallo(e)
    if "___" in texto:
        r.fallo("queda algún hueco ___")
    if raiz is None:
        return r
    links = [l for l in raiz.buscar("link") if l.get("rel") == "alternate" and dentro_de(l, "head")]
    rss = [l for l in links if l.get("type") == "application/rss+xml" and l.get("href").endswith(".rss")]
    atom = [l for l in links if l.get("type") == "application/atom+xml" and l.get("href").endswith(".atom")]
    if rss:
        r.ok("head anuncia el canal RSS")
    else:
        r.fallo('falta link rel=alternate type=application/rss+xml con href .rss dentro de head')
    if atom:
        r.ok("head anuncia el canal Atom")
    else:
        r.fallo('falta link rel=alternate type=application/atom+xml con href .atom dentro de head')
    return r


def b1() -> Resultado:
    r = Resultado("ud03-b1", "ejercicios/ud03/b01/")
    rss_p = EJERCICIOS / "ud03/b01/ciclo.rss"
    atom_p = EJERCICIOS / "ud03/b01/ciclo.atom"
    html_p = EJERCICIOS / "ud03/b01/index.html"
    raiz, texto, errs = leer_xml(rss_p)
    for e in errs:
        r.fallo("ciclo.rss: " + e)
    if AMP_SUELTO.search(texto or ""):
        r.fallo("ciclo.rss: queda un & sin escapar")
    if raiz is not None:
        if local(raiz.tag) == "rss" and raiz.get("version") == "2.0":
            r.ok("ciclo.rss tiene raíz rss 2.0")
        else:
            r.fallo("ciclo.rss debe ser rss version 2.0")
        canales = _hijos(raiz, "channel")
        items = _hijos(canales[0], "item") if canales else []
        if len(items) >= 2:
            r.ok("ciclo.rss tiene dos item")
        else:
            r.fallo("ciclo.rss necesita dos item")
        guids = []
        for it in items:
            g = _hijos(it, "guid")
            if g:
                guids.append((g[0].text or "").strip())
        if guids and len(guids) == len(set(guids)) == len(items):
            r.ok("cada guid de RSS es distinto")
        else:
            r.fallo("cada item necesita un guid distinto")
        if canales:
            for tag in ("title", "link", "description"):
                if not _hijos(canales[0], tag):
                    r.fallo(f"ciclo.rss: channel sin {tag}")
    raiz_a, texto_a, errs_a = leer_xml(atom_p)
    for e in errs_a:
        r.fallo("ciclo.atom: " + e)
    if AMP_SUELTO.search(texto_a or ""):
        r.fallo("ciclo.atom: queda un & sin escapar")
    if raiz_a is not None:
        if local(raiz_a.tag) == "feed" and ns(raiz_a.tag) == ATOM_NS:
            r.ok("ciclo.atom es un feed Atom")
        else:
            r.fallo(f'ciclo.atom debe empezar por feed xmlns="{ATOM_NS}"')
        entries = _hijos(raiz_a, "entry")
        if len(entries) >= 2:
            r.ok("ciclo.atom tiene dos entry")
        else:
            r.fallo("ciclo.atom necesita dos entry")
        ids = []
        for ent in entries:
            eid = _hijos(ent, "id")
            if eid:
                ids.append((eid[0].text or "").strip())
            upd = _hijos(ent, "updated")
            if not upd or not RFC3339.match((upd[0].text or "").strip()):
                r.fallo("cada entry necesita updated con T y Z o desfase")
        if ids and len(ids) == len(set(ids)):
            r.ok("cada id de Atom es distinto")
        else:
            r.fallo("los id de las entry deben ser distintos")
        upd_f = _hijos(raiz_a, "updated")
        if not upd_f or not RFC3339.match((upd_f[0].text or "").strip()):
            r.fallo("el feed necesita updated en RFC 3339")
    raiz_h, texto_h, errs_h = leer_html(html_p)
    for e in errs_h:
        r.fallo("index.html: " + e)
    if raiz_h is not None:
        links = [l for l in raiz_h.buscar("link") if l.get("rel") == "alternate"]
        tipos = {l.get("type") for l in links}
        if "application/rss+xml" in tipos and "application/atom+xml" in tipos:
            r.ok("index.html anuncia los dos canales")
        else:
            r.fallo("index.html necesita los dos link rel=alternate")
        if any(a.get("href") == "ciclo.rss" for a in raiz_h.buscar("a")):
            r.ok("hay un enlace visible a ciclo.rss")
        else:
            r.fallo('añade un <a href="ciclo.rss"> (icono o texto)')
    r.pendiente("si pegas el feed en validator.w3.org/feed, el mensaje debe ser de feed válido; una recomendación de atom:link rel=self no es un fallo")
    return r


CHECKS = {
    "ud03-a1": a1,
    "ud03-a2": a2,
    "ud03-a3": a3,
    "ud03-b1": b1,
}
