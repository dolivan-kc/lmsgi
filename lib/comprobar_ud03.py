"""Autochecks de UD03 sindicación."""

from __future__ import annotations

import re
from pathlib import Path

from lib.htmltree import dentro_de, leer_html
from lib.resultado import Resultado
from lib.rutas import EJERCICIOS
from lib.texto import es_relleno, lleno, sin_comentarios_html
from lib.xmlutil import amp_suelto, leer_xml, local, ns

RFC3339 = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:Z|[+-]\d{2}:\d{2})$")
ATOM_NS = "http://www.w3.org/2005/Atom"


def _hijos(elem, nombre: str):
    return [h for h in list(elem) if local(h.tag) == nombre]


def _texto(elem) -> str:
    if elem is None:
        return ""
    return "".join(elem.itertext()).strip()


def _lleno_util(elem) -> bool:
    t = _texto(elem)
    return lleno(t) and not es_relleno(t)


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
        if hs and _lleno_util(hs[0]):
            r.ok(f"channel tiene {tag}")
        else:
            r.fallo(f"channel necesita {tag} no vacío")
    items = _hijos(ch, "item")
    if items and (
        (_hijos(items[0], "title") and _lleno_util(_hijos(items[0], "title")[0]))
        or (_hijos(items[0], "description") and _lleno_util(_hijos(items[0], "description")[0]))
    ):
        r.ok("hay un item con title o description")
    else:
        r.fallo("hace falta un item con title o description")
    if items:
        for tag in ("title", "link", "description", "guid"):
            hs = _hijos(items[0], tag)
            if not hs or not lleno(_texto(hs[0])):
                r.fallo(f"el item de este ejercicio debe incluir {tag}")
    titulos = " ".join(_texto(h) for h in raiz.iter() if local(h.tag) == "title")
    if "LMSGI" not in titulos and "Qué es el RSS" not in titulos and "Que es el RSS" not in titulos:
        r.fallo("el comentario pide el blog LMSGI y el artículo «Qué es el RSS»")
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
        if hs and lleno(_texto(hs[0])) and not es_relleno(_texto(hs[0])):
            r.ok(f"feed tiene {tag}")
        else:
            r.fallo(f"feed necesita {tag}")
    updated = _hijos(raiz, "updated")
    if updated and RFC3339.match(_texto(updated[0])):
        r.ok("updated del feed está en RFC 3339")
    else:
        r.fallo("updated debe ser AAAA-MM-DDTHH:MM:SSZ o con desfase ±HH:MM")
    authors = _hijos(raiz, "author")
    if authors and _hijos(authors[0], "name") and _lleno_util(_hijos(authors[0], "name")[0]):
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
            hs = _hijos(ent, tag)
            if not hs or not lleno(_texto(hs[0])):
                r.fallo(f"la entry {i} necesita {tag}")
        eid = _hijos(ent, "id")
        if eid:
            ids.append(_texto(eid[0]))
        sums = _hijos(ent, "summary")
        if not sums or not lleno(_texto(sums[0])):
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
    if "___" in sin_comentarios_html(texto):
        r.fallo("queda algún hueco ___")
    if raiz is None:
        return r
    links = [ln for ln in raiz.buscar("link") if ln.get("rel") == "alternate" and dentro_de(ln, "head")]
    rss = [ln for ln in links if ln.get("type") == "application/rss+xml" and ln.get("href").endswith(".rss")]
    atom = [ln for ln in links if ln.get("type") == "application/atom+xml" and ln.get("href").endswith(".atom")]
    base = ruta.parent
    if rss:
        dest = (base / rss[0].get("href")).resolve()
        if dest.is_file():
            r.ok("head anuncia el canal RSS")
        else:
            r.fallo(f"el href RSS apunta a un fichero que no existe: {rss[0].get('href')}")
    else:
        r.fallo("falta link rel=alternate type=application/rss+xml con href .rss dentro de head")
    if atom:
        dest = (base / atom[0].get("href")).resolve()
        if dest.is_file():
            r.ok("head anuncia el canal Atom")
        else:
            r.fallo(f"el href Atom apunta a un fichero que no existe: {atom[0].get('href')}")
    else:
        r.fallo("falta link rel=alternate type=application/atom+xml con href .atom dentro de head")
    return r


def b1() -> Resultado:
    rss_rel = "ejercicios/ud03/b01/ciclo.rss"
    atom_rel = "ejercicios/ud03/b01/ciclo.atom"
    html_rel = "ejercicios/ud03/b01/index.html"
    r = Resultado("ud03-b1", rss_rel)
    rss_p = EJERCICIOS / "ud03/b01/ciclo.rss"
    atom_p = EJERCICIOS / "ud03/b01/ciclo.atom"
    html_p = EJERCICIOS / "ud03/b01/index.html"
    raiz, texto, errs = leer_xml(rss_p)
    for e in errs:
        r.fallo("ciclo.rss: " + e, rss_rel)
    if amp_suelto(texto or ""):
        r.fallo("ciclo.rss: queda un & sin escapar", rss_rel)
    if raiz is not None:
        if local(raiz.tag) == "rss" and raiz.get("version") == "2.0":
            r.ok("ciclo.rss tiene raíz rss 2.0")
        else:
            r.fallo("ciclo.rss debe ser rss version 2.0", rss_rel)
        canales = _hijos(raiz, "channel")
        items = _hijos(canales[0], "item") if canales else []
        if len(items) >= 2:
            r.ok("ciclo.rss tiene dos item")
        else:
            r.fallo("ciclo.rss necesita dos item", rss_rel)
        guids = []
        titulos = []
        for it in items:
            g = _hijos(it, "guid")
            if g:
                guids.append(_texto(g[0]))
            t = _hijos(it, "title")
            if t:
                titulos.append(_texto(t[0]))
        if guids and len(guids) == len(set(guids)) == len(items) and all(lleno(g) for g in guids):
            r.ok("cada guid de RSS es distinto")
        else:
            r.fallo("cada item necesita un guid distinto", rss_rel)
        if canales:
            for tag in ("title", "link", "description"):
                hs = _hijos(canales[0], tag)
                if not hs or not _lleno_util(hs[0]):
                    r.fallo(f"ciclo.rss: channel sin {tag}", rss_rel)
        if items and not any("&" in t or "&amp;" in t for t in titulos):
            # el parser ya convierte &amp; en &
            if not any("&" in t for t in titulos):
                r.fallo("el comentario pide un título con & escapado", rss_rel)
        if items and any(es_relleno(t) or not lleno(t) for t in titulos):
            r.fallo("los títulos de los item no pueden ser un relleno", rss_rel)
    raiz_a, texto_a, errs_a = leer_xml(atom_p)
    for e in errs_a:
        r.fallo("ciclo.atom: " + e, atom_rel)
    if amp_suelto(texto_a or ""):
        r.fallo("ciclo.atom: queda un & sin escapar", atom_rel)
    if raiz_a is not None:
        if local(raiz_a.tag) == "feed" and ns(raiz_a.tag) == ATOM_NS:
            r.ok("ciclo.atom es un feed Atom")
        else:
            r.fallo(f'ciclo.atom debe empezar por feed xmlns="{ATOM_NS}"', atom_rel)
        entries = _hijos(raiz_a, "entry")
        if len(entries) >= 2:
            r.ok("ciclo.atom tiene dos entry")
        else:
            r.fallo("ciclo.atom necesita dos entry", atom_rel)
        ids = []
        for ent in entries:
            eid = _hijos(ent, "id")
            if eid:
                ids.append(_texto(eid[0]))
            upd = _hijos(ent, "updated")
            if not upd or not RFC3339.match(_texto(upd[0])):
                r.fallo("cada entry necesita updated con T y Z o desfase", atom_rel)
            if not _hijos(ent, "summary") or not lleno(_texto(_hijos(ent, "summary")[0])):
                r.fallo("cada entry necesita summary", atom_rel)
        if ids and len(ids) == len(set(ids)) and all(lleno(i) for i in ids):
            r.ok("cada id de Atom es distinto")
        else:
            r.fallo("los id de las entry deben ser distintos", atom_rel)
        upd_f = _hijos(raiz_a, "updated")
        if not upd_f or not RFC3339.match(_texto(upd_f[0])):
            r.fallo("el feed necesita updated en RFC 3339", atom_rel)
    raiz_h, texto_h, errs_h = leer_html(html_p)
    for e in errs_h:
        r.fallo("index.html: " + e, html_rel)
    if raiz_h is not None:
        links = [ln for ln in raiz_h.buscar("link") if ln.get("rel") == "alternate"]
        tipos = {ln.get("type") for ln in links}
        hrefs = {ln.get("href") for ln in links}
        if "application/rss+xml" in tipos and "application/atom+xml" in tipos:
            r.ok("index.html anuncia los dos canales")
        else:
            r.fallo("index.html necesita los dos link rel=alternate", html_rel)
        if "ciclo.rss" in hrefs and "ciclo.atom" in hrefs:
            r.ok("los alternate apuntan a ciclo.rss y ciclo.atom")
        else:
            r.fallo("los link alternate deben apuntar a ciclo.rss y ciclo.atom", html_rel)
        if any(a.get("href") == "ciclo.rss" for a in raiz_h.buscar("a")):
            r.ok("hay un enlace visible a ciclo.rss")
        else:
            r.fallo('añade un <a href="ciclo.rss"> (icono o texto)', html_rel)
    r.pendiente(
        "si pegas el feed en validator.w3.org/feed, el mensaje debe ser de feed válido; una recomendación de atom:link rel=self no es un fallo",
        rss_rel,
    )
    return r


CHECKS = {
    "ud03-a1": a1,
    "ud03-a2": a2,
    "ud03-a3": a3,
    "ud03-b1": b1,
}
