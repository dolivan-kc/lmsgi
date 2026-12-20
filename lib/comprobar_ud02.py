"""Autochecks de UD02 HTML y CSS."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from urllib.parse import unquote, urlparse

from lib.cssutil import errores_css, leer_css, px, reglas, tiene_propiedad
from lib.htmltree import Nodo, dentro_de, ids_de, leer_html
from lib.resultado import Resultado
from lib.rutas import EJERCICIOS
from lib.tabla import celdas_de, expandir, filas_de


def _rel(p: Path) -> str:
    try:
        return str(p.relative_to(EJERCICIOS.parent))
    except ValueError:
        return str(p)


def _html(codigo: str, rel: str) -> tuple[Resultado, Path, Nodo | None, str]:
    ruta = EJERCICIOS / rel
    r = Resultado(codigo, _rel(ruta))
    raiz, texto, errs = leer_html(ruta)
    for e in errs:
        r.fallo(e)
    if "___" in texto:
        r.fallo("queda algún hueco ___")
    elif texto:
        r.ok("no queda ningún hueco ___")
    return r, ruta, raiz, texto


def _esqueleto_basico(r: Resultado, raiz: Nodo, texto: str) -> None:
    htmls = raiz.buscar("html")
    if htmls and htmls[0].get("lang") == "es":
        r.ok('html tiene lang="es"')
    else:
        r.fallo('falta <html lang="es">')
    metas = [m for m in raiz.buscar("meta") if m.get("charset").lower() == "utf-8"]
    if metas:
        r.ok("hay meta charset utf-8")
    else:
        r.fallo('falta <meta charset="utf-8">')
    heads = raiz.buscar("head")
    titles = raiz.buscar("title")
    if titles and heads and dentro_de(titles[0], "head") and not dentro_de(titles[0], "body"):
        r.ok("title está en head")
    else:
        r.fallo("title debe estar dentro de head, no en body")


def a01() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-a01", "ud02/a01.html")
    if raiz is None:
        return r
    if not r.fallos or all("parse" not in f and "cerrar" not in f for f in r.fallos):
        r.ok("el HTML se lee")
    _esqueleto_basico(r, raiz, texto)
    links = raiz.buscar("link")
    hrefs = [l.get("href") for l in links if l.get("rel") == "stylesheet"]
    if hrefs == ["css/estilos.css"] or "css/estilos.css" in hrefs:
        if any(h == "css/estilos.css" for h in hrefs):
            r.ok("la hoja se enlaza como css/estilos.css")
        else:
            r.fallo('el href de la hoja debe ser exactamente css/estilos.css')
    else:
        r.fallo('falta <link rel="stylesheet" href="css/estilos.css">')
    return r


def _resolver(base: Path, ref: str) -> Path | None:
    if not ref or ref.startswith("#") or ref.startswith("mailto:"):
        return None
    parsed = urlparse(ref)
    if parsed.scheme in {"http", "https"}:
        return None
    limpio = unquote(parsed.path)
    return (base / limpio).resolve()


def a02() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-a02", "ud02/a02/index.html")
    if raiz is None:
        return r
    base = ruta.parent
    refs = []
    for n in raiz.buscar():
        for attr in ("src", "href"):
            if n.get(attr):
                refs.append(n.get(attr))
    malas = []
    for ref in refs:
        bajo = ref.lower()
        if "web.archive.org" in bajo or "/web/" in bajo:
            malas.append(ref)
        if " " in ref or ref.endswith(".JPG") or ref.startswith("CSS/") or "Estilos.css" in ref:
            malas.append(ref)
        dest = _resolver(base, ref)
        if dest is not None and not dest.exists():
            malas.append(ref)
    if malas:
        r.fallo("hay rutas rotas, con mayúsculas, espacios o de archivo web: " + ", ".join(sorted(set(malas))))
    else:
        r.ok("las rutas locales coinciden con ficheros del ejercicio")
    srcs = [i.get("src") for i in raiz.buscar("img")]
    if "img/logo.gif" in srcs and "img/portada.jpg" in srcs:
        r.ok("logo y portada apuntan a img/")
    else:
        r.fallo("las imágenes deben ser img/logo.gif e img/portada.jpg")
    hrefs = [l.get("href") for l in raiz.buscar("link")]
    if "css/estilos.css" in hrefs:
        r.ok("la hoja es css/estilos.css")
    else:
        r.fallo("el link de CSS debe ser css/estilos.css")
    return r


def a03() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-a03", "ud02/a03.html")
    if raiz is None:
        return r
    if raiz.buscar("strong") and raiz.buscar("em"):
        r.ok("hay strong y em")
    else:
        r.fallo("faltan strong y/o em")
    # orden de cierre: no strong dentro de em cruzado — el parser ya avisa
    imgs = raiz.buscar("img")
    contenido = [i for i in imgs if i.get("alt") not in {"", None} or True]
    ok_contenido = False
    ok_deco = False
    for img in imgs:
        if "alt" not in img.attrs:
            r.fallo("una imagen no tiene alt")
            continue
        alt = img.get("alt")
        if alt == "":
            ok_deco = True
        elif alt.lower() not in {"imagen", "foto", "img"} and len(alt) >= 4:
            ok_contenido = True
        else:
            r.fallo("el alt de contenido no puede ser vacío ni «imagen» o «foto»")
    if ok_contenido:
        r.ok("la imagen de contenido tiene alt descriptivo")
    else:
        r.fallo("falta una imagen de contenido con alt descriptivo")
    if ok_deco:
        r.ok('el separador decorativo tiene alt=""')
    else:
        r.fallo('el separador decorativo debe llevar alt=""')
    return r


def a04() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-a04", "ud02/a04.html")
    if raiz is None:
        return r
    for lista in raiz.buscar("ul") + raiz.buscar("ol"):
        hijos = [h.tag for h in lista.hijos if h.tag not in {"#text"}]
        # html parser may keep whitespace as text on parent
        tags = [h.tag for h in lista.hijos]
        if any(t != "li" for t in tags):
            r.fallo(f"un {lista.tag} tiene un hijo que no es li")
            break
    else:
        r.ok("ul y ol solo tienen li como hijos elemento")
    if raiz.buscar(id="pasos") or any(n.get("id") == "pasos" for n in raiz.buscar()):
        r.ok("existe id=pasos")
    else:
        r.fallo('la lista de pasos debe llevar id="pasos"')
    if any(a.get("href") == "#pasos" for a in raiz.buscar("a")):
        r.ok("hay un enlace a #pasos")
    else:
        r.fallo('falta un enlace href="#pasos"')
    dts = raiz.buscar("dt")
    dds = raiz.buscar("dd")
    if len(dts) >= 3 and len(dds) >= 3:
        r.ok("hay al menos tres pares dt/dd")
    else:
        r.fallo("la lista de definiciones necesita al menos tres dt y tres dd")
    return r


def a05() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-a05", "ud02/a05.html")
    if raiz is None:
        return r
    sueltos = [tr for tr in raiz.buscar("tr") if not dentro_de(tr, "table")]
    if sueltos:
        r.fallo("hay un tr fuera de table")
    else:
        r.ok("todo tr está dentro de table")
    tablas = raiz.buscar("table")
    if not tablas:
        r.fallo("falta la tabla")
        return r
    t = tablas[0]
    if t.buscar("caption") and t.buscar("thead") and t.buscar("tbody"):
        r.ok("hay caption, thead y tbody")
    else:
        r.fallo("la tabla necesita caption, thead y tbody")
    if any("bienvenid" in (p.texto_junto() + p.texto).lower() for p in raiz.buscar("p")):
        r.ok("el texto de bienvenida está en un p")
    else:
        r.fallo("el texto de bienvenida debe ir en un p")
    return r


def a06() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-a06", "ud02/a06.html")
    if raiz is None:
        return r
    tablas = raiz.buscar("table")
    if not tablas:
        r.fallo("falta la tabla")
        return r
    anchos, errs = expandir(tablas[0])
    for e in errs:
        r.fallo(e)
    if anchos and len(set(anchos)) == 1:
        r.ok(f"la rejilla es rectangular ({anchos[0]} columnas)")
    filas = filas_de(tablas[0])
    if any(c.get("rowspan") == "2" for c in tablas[0].buscar("td") + tablas[0].buscar("th")):
        r.ok("hay una celda con rowspan")
    else:
        r.fallo("falta la celda con rowspan")
    if any(c.get("colspan") for c in tablas[0].buscar("td") + tablas[0].buscar("th")):
        r.ok("hay una celda con colspan")
    else:
        r.fallo("falta la celda con colspan")
    if len(filas) >= 3:
        propias = [len(celdas_de(tr)) for tr in filas]
        # la fila posterior al rowspan debe tener una celda menos que la del rowspan
        if any(propias[i] < propias[i - 1] for i in range(1, len(propias))):
            r.ok("la fila posterior al rowspan tiene menos celdas propias")
        else:
            r.fallo("tras un rowspan, la fila siguiente lleva una celda menos")
    return r


def _controles(raiz: Nodo) -> list[Nodo]:
    tags = []
    for t in ("input", "select", "textarea"):
        tags.extend(raiz.buscar(t))
    return [c for c in tags if c.get("type") not in {"submit", "reset", "button", "hidden"}]


def a07() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-a07", "ud02/a07.html")
    if raiz is None:
        return r
    forms = raiz.buscar("form")
    if forms and forms[0].get("method").lower() == "post":
        r.ok('el formulario usa method="post"')
    else:
        r.fallo('el form debe tener method="post"')
    if forms and forms[0].get("action"):
        r.ok("el form tiene action")
    else:
        r.fallo("el form necesita action")
    ids = set(ids_de(raiz))
    for lab in raiz.buscar("label"):
        dest = lab.get("for")
        if dest and dest not in ids:
            r.fallo(f'label for="{dest}" no apunta a ningún id')
        # for no debe coincidir solo con name si el id es otro
        for c in _controles(raiz):
            if dest and dest == c.get("name") and dest != c.get("id"):
                r.fallo("label for coincide con el name, no con el id")
    controles = _controles(raiz)
    if controles and all(c.get("id") and c.get("name") for c in controles):
        r.ok("cada control tiene id y name")
    else:
        r.fallo("cada campo necesita id y name")
    if raiz.buscar("textarea"):
        r.ok("hay textarea para el mensaje")
    else:
        r.fallo("el mensaje va en textarea")
    labels_for = {l.get("for") for l in raiz.buscar("label") if l.get("for")}
    if controles and all(c.get("id") in labels_for for c in controles):
        r.ok("cada control tiene un label enlazado por id")
    else:
        r.fallo("cada campo necesita un label cuyo for sea el id")
    return r


def a08() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-a08", "ud02/a08.html")
    if raiz is None:
        return r
    radios = [i for i in raiz.buscar("input") if i.get("type") == "radio"]
    if len(radios) >= 2:
        names = {i.get("name") for i in radios}
        ids = [i.get("id") for i in radios]
        if len(names) == 1 and "" not in names and len(ids) == len(set(ids)) and all(ids):
            r.ok("los radios comparten name y no comparten id")
        else:
            r.fallo("los radios excluyentes llevan el mismo name y distinto id")
    else:
        r.fallo("hacen falta dos radios")
    selected = [o for o in raiz.buscar("option") if "selected" in o.attrs]
    if selected:
        r.ok("hay una option selected")
    else:
        r.fallo("el select debe tener una option selected")
    meters = raiz.buscar("meter")
    if meters:
        m = meters[0]
        try:
            val, mn, mx = float(m.get("value")), float(m.get("min") or "0"), float(m.get("max"))
            if mn <= val <= mx and mx == 64 and val == 48:
                r.ok("meter tiene value 48, min y max 64")
            else:
                r.fallo("meter debe representar 48 de 64 (value, min, max coherentes)")
        except ValueError:
            r.fallo("meter necesita value, min y max numéricos")
    else:
        r.fallo("falta meter para 48 de 64")
    return r


def a09() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-a09", "ud02/a09.html")
    if raiz is None:
        return r
    for tag in ("header", "nav", "main", "article", "aside", "footer"):
        if raiz.buscar(tag):
            r.ok(f"hay {tag}")
        else:
            r.fallo(f"falta {tag}")
    navs = raiz.buscar("nav")
    if navs and navs[0].buscar("ul") and navs[0].buscar("li") and navs[0].buscar("a"):
        r.ok("el menú está en lista dentro de nav")
    else:
        r.fallo("el menú de nav debe ser ul > li > a")
    asides = raiz.buscar("aside")
    mains = raiz.buscar("main")
    if asides and mains and not dentro_de(asides[0], "main"):
        r.ok("aside está fuera de main")
    else:
        r.fallo("aside no debe ir dentro de main")
    viejos = {"cabecera", "menu", "contenido", "lateral", "pie"}
    if any(n.tag == "div" and n.get("id") in viejos for n in raiz.buscar("div")):
        r.fallo("aún queda algún div con los ids antiguos")
    else:
        r.ok("no quedan los div de maquetación con esos ids")
    if any(n.tag == "div" and "post" in (n.get("class") or "").split() for n in raiz.buscar("div")):
        r.fallo("el bloque post debe pasar a article")
    return r


def a10() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-a10", "ud02/a10.html")
    if raiz is None:
        return r
    times = raiz.buscar("time")
    iso = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    if times and all(iso.match(t.get("datetime") or "") for t in times):
        r.ok("cada time tiene datetime ISO AAAA-MM-DD")
    else:
        r.fallo('cada fecha visible necesita <time datetime="AAAA-MM-DD">')
    h1 = raiz.buscar("h1")
    if len(h1) == 1:
        r.ok("hay exactamente un h1")
    else:
        r.fallo("debe haber exactamente un h1")
    if raiz.buscar("aside"):
        hs = [h.tag for h in raiz.buscar("aside")[0].buscar() if h.tag in {"h1", "h2", "h3", "h4"}]
        if "h3" in hs and "h2" not in hs:
            r.fallo("el encabezado del lateral debe bajar a h2")
        else:
            r.ok("el lateral no deja un h3 huérfano")
    return r


def a11() -> Resultado:
    r = Resultado("ud02-a11", "ejercicios/ud02/a11/estilos.css")
    html_r, ruta, raiz, texto = _html("ud02-a11-html", "ud02/a11/index.html")
    css_ruta = EJERCICIOS / "ud02/a11/estilos.css"
    css, cerrs = leer_css(css_ruta)
    for e in cerrs:
        r.fallo(e)
    if not cerrs:
        r.ok("el CSS se lee y las llaves cuadran")
    caja = None
    for sel, bloque in reglas(css):
        if ".caja" in sel:
            caja = bloque
    if not caja:
        r.fallo("falta la regla .caja")
        return r
    from lib.cssutil import declaraciones

    d = declaraciones(caja)
    try:
        w = px(d.get("width", ""))
        pad = px(d.get("padding", "").split()[0] if d.get("padding") else "")
        brd = None
        if "border" in d:
            brd = px(d["border"])
        elif "border-width" in d:
            brd = px(d["border-width"])
        if w and pad is not None and brd is not None:
            total = w + 2 * pad + 2 * brd
            r.ok(f"la caja declara width, padding y border (borde a borde {int(total)} px con content-box)")
        else:
            r.fallo("completa width, padding y border en .caja, en px")
    except Exception:
        r.fallo("no se pueden leer las medidas de .caja")
    if "margin" in d and "auto" in d.get("margin", ""):
        r.ok("margin auto centra la caja")
    else:
        r.fallo(".caja necesita margin con auto")
    if tiene_propiedad(css, ".boton", "display", "block") and tiene_propiedad(css, ".boton", "text-decoration", "none"):
        r.ok(".boton es bloque y sin subrayado")
    else:
        r.fallo(".boton necesita display:block y text-decoration:none")
    resp = EJERCICIOS / "ud02/a11/ancho.txt"
    if resp.is_file() and re.search(r"\d+", resp.read_text(encoding="utf-8")):
        cifra = int(re.search(r"\d+", resp.read_text(encoding="utf-8")).group())
        # enunciado: width 200, padding 10, border 5 → 230
        if cifra == 230:
            r.ok("el ancho de borde a borde es el pedido")
        else:
            r.fallo("revisa el cálculo: con content-box el ancho total suma width + 2*padding + 2*border")
    else:
        r.fallo("escribe en ancho.txt el ancho total en px")
    return r


def a12() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-a12", "ud02/a12/index.html")
    css_ruta = EJERCICIOS / "ud02/a12/css/estilos.css"
    css, cerrs = leer_css(css_ruta)
    for e in cerrs:
        r.fallo(e)
    if raiz is None:
        return r
    if 'style="' in texto.lower() and "color" in texto.lower():
        r.fallo("no dejes el color en un atributo style; pásalo a una clase")
    else:
        r.ok("no queda style de color en el HTML")
    if tiene_propiedad(css, ".tarjeta", "position", "relative"):
        r.ok(".tarjeta tiene position relative")
    else:
        r.fallo(".tarjeta necesita position: relative")
    if tiene_propiedad(css, ".sello", "position", "absolute"):
        r.ok(".sello tiene position absolute")
    else:
        r.fallo(".sello necesita position: absolute")
    if tiene_propiedad(css, ".aviso", "color"):
        r.ok("la clase .aviso define el color en la hoja")
    else:
        r.fallo("crea la clase .aviso en el CSS")
    if raiz and any("aviso" in (n.get("class") or "").split() for n in raiz.buscar()):
        r.ok("el HTML usa la clase aviso")
    else:
        r.fallo("el párrafo debe usar class=\"aviso\"")
    return r


def _nu_basico(r: Resultado, raiz: Nodo, texto: str) -> None:
    _esqueleto_basico(r, raiz, texto)
    ids = ids_de(raiz)
    if len(ids) != len(set(ids)):
        r.fallo("hay un id repetido")
    else:
        r.ok("los id son únicos")
    for img in raiz.buscar("img"):
        if "alt" not in img.attrs:
            r.fallo("una img no tiene alt")
    for lista in raiz.buscar("ul") + raiz.buscar("ol"):
        if any(h.tag != "li" for h in lista.hijos):
            r.fallo(f"{lista.tag} solo admite li")
    if raiz.buscar("title") and dentro_de(raiz.buscar("title")[0], "body"):
        r.fallo("title no puede estar en body")


def b01() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-b01", "ud02/b01.html")
    if raiz is None:
        return r
    _nu_basico(r, raiz, texto)
    expl = EJERCICIOS / "ud02/b01-explicaciones.txt"
    if expl.is_file() and len(expl.read_text(encoding="utf-8").strip()) > 40:
        r.pendiente("las explicaciones de cada error las revisa el profesor")
    else:
        r.fallo("escribe en b01-explicaciones.txt cada error, no solo el número de línea")
    if not any("title" in f for f in r.fallos) and raiz.buscar("title"):
        r.ok("hay un title")
    return r


def b02() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-b02", "ud02/b02.html")
    if raiz is None:
        return r
    _nu_basico(r, raiz, texto)
    if len(raiz.buscar("h1")) == 1:
        r.ok("hay un h1")
    else:
        r.fallo("hace falta un h1")
    if raiz.buscar("h2"):
        r.ok("hay h2")
    else:
        r.fallo("hace falta algún h2")
    if raiz.buscar("ul") or raiz.buscar("ol"):
        r.ok("hay una lista")
    else:
        r.fallo("el texto pide al menos una lista")
    ids = set(ids_de(raiz))
    internos = [a.get("href")[1:] for a in raiz.buscar("a") if a.get("href").startswith("#")]
    if internos and all(i in ids for i in internos):
        r.ok("el enlace interno apunta a un id existente")
    else:
        r.fallo("hace falta un enlace interno a un id de la misma página")
    if raiz.buscar("img") and all("alt" in i.attrs for i in raiz.buscar("img")):
        r.ok("las imágenes tienen alt")
    else:
        r.fallo("incluye una imagen con alt")
    if raiz.buscar("hr"):
        r.ok("hay hr")
    else:
        r.fallo("el enunciado pide un hr")
    if "<!--" in texto:
        r.ok("hay un comentario")
    else:
        r.fallo("incluye un comentario HTML")
    return r


def b03() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-b03", "ud02/b03.html")
    if raiz is None:
        return r
    _esqueleto_basico(r, raiz, texto)
    tablas = raiz.buscar("table")
    if not tablas:
        r.fallo("falta table")
        return r
    t = tablas[0]
    if t.get("border") or t.get("align") or any(c.get("align") for c in t.buscar("td") + t.buscar("th")):
        r.fallo("no uses atributos de presentación border ni align")
    else:
        r.ok("no hay border ni align en el HTML")
    if t.buscar("caption") and t.buscar("thead") and t.buscar("tbody") and t.buscar("tfoot"):
        r.ok("están caption y las tres zonas")
    else:
        r.fallo("la tabla necesita caption, thead, tbody y tfoot")
    anchos, errs = expandir(t)
    for e in errs:
        r.fallo(e)
    if anchos and len(set(anchos)) == 1:
        r.ok("la rejilla queda rectangular")
    if not t.buscar("th"):
        r.fallo("días y horas deben ser th")
    else:
        r.ok("hay celdas th")
    if not any(c.get("colspan") for c in t.buscar("td") + t.buscar("th")):
        r.fallo("falta un colspan")
    if not any(c.get("rowspan") for c in t.buscar("td") + t.buscar("th")):
        r.fallo("falta un rowspan")
    if "border-collapse" in texto:
        r.ok("el CSS interno usa border-collapse")
    else:
        r.fallo("los bordes van con CSS, con border-collapse")
    return r


def b04() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-b04", "ud02/b04.html")
    if raiz is None:
        return r
    forms = raiz.buscar("form")
    if forms and forms[0].get("method").lower() == "post":
        r.ok("method post")
    else:
        r.fallo("hay contraseña: method debe ser post")
    ids = set(ids_de(raiz))
    labels_for = {l.get("for") for l in raiz.buscar("label")}
    controles = _controles(raiz)
    if controles and all(c.get("name") and c.get("id") and c.get("id") in labels_for for c in controles):
        r.ok("cada control tiene label, id y name")
    else:
        r.fallo("cada campo necesita label enlazado, id y name")
    radios = [i for i in raiz.buscar("input") if i.get("type") == "radio"]
    if len(radios) >= 2 and len({i.get("name") for i in radios}) == 1:
        r.ok("los radios del grupo comparten name")
    else:
        r.fallo("los radios excluyentes deben compartir name")
    if any("required" in c.attrs for c in raiz.buscar("input") + raiz.buscar("textarea") + raiz.buscar("select")):
        r.ok("hay al menos un required")
    else:
        r.fallo("marca al menos un campo required")
    if raiz.buscar("meter") or raiz.buscar("progress"):
        r.ok("hay meter o progress")
    else:
        r.fallo("incluye meter o progress justificado")
    resp = EJERCICIOS / "ud02/b04-respuesta.txt"
    if resp.is_file() and resp.read_text(encoding="utf-8").strip():
        txt = resp.read_text(encoding="utf-8").lower()
        if "bloque" in txt or "no env" in txt or "impide" in txt or "required" in txt:
            r.ok("la respuesta menciona que el navegador no envía el formulario vacío")
        else:
            r.fallo("explica qué hace el navegador si se envía vacío con required")
    else:
        r.fallo("escribe en b04-respuesta.txt qué pasa al enviar el formulario vacío")
    return r


def b05() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-b05", "ud02/b05.html")
    if raiz is None:
        return r
    if len(raiz.buscar("main")) == 1 and len(raiz.buscar("h1")) == 1:
        r.ok("hay un main y un h1")
    else:
        r.fallo("debe quedar exactamente un main y un h1")
    asides = raiz.buscar("aside")
    if asides and not dentro_de(asides[0], "main"):
        r.ok("aside fuera de main")
    else:
        r.fallo("el lateral va en aside, fuera de main")
    navs = raiz.buscar("nav")
    if navs and navs[0].buscar("a") and navs[0].buscar("li"):
        r.ok("nav con lista de enlaces")
    else:
        r.fallo("el menú va en nav ul li a")
    iso = re.compile(r"^\d{4}-\d{2}-\d{2}")
    times = raiz.buscar("time")
    if times and all(iso.match(t.get("datetime") or "") for t in times):
        r.ok("time con datetime ISO")
    else:
        r.fallo("las fechas visibles van en time datetime ISO")
    resp = EJERCICIOS / "ud02/b05-respuestas.txt"
    if resp.is_file() and len(resp.read_text(encoding="utf-8").strip()) > 20:
        r.pendiente("las tres preguntas de b05 las revisa el profesor")
    else:
        r.fallo("responde las tres preguntas en b05-respuestas.txt")
    return r


def _sha(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def b06() -> Resultado:
    r = Resultado("ud02-b06", "ejercicios/ud02/b06/estilos.css")
    html = EJERCICIOS / "ud02/b06/tarjeta.html"
    origen = EJERCICIOS / "ud02/b06/tarjeta.origen.html"
    if not html.is_file() or not origen.is_file():
        r.fallo("faltan tarjeta.html o la copia de origen")
        return r
    if _sha(html) == _sha(origen):
        r.ok("tarjeta.html no se ha modificado")
    else:
        r.fallo("no toques tarjeta.html; el trabajo va en estilos.css")
    raiz, texto, errs = leer_html(html)
    if 'rel="stylesheet"' in texto and "estilos.css" in texto:
        r.ok("la tarjeta enlaza estilos.css")
    else:
        r.fallo("tarjeta.html debe enlazar estilos.css")
    css, cerrs = leer_css(EJERCICIOS / "ud02/b06/estilos.css")
    for e in cerrs:
        r.fallo(e)
    if not cerrs:
        r.ok("el CSS parsea")
    pedidos = [
        (".tarjeta", "position", "relative"),
        (".sello", "position", "absolute"),
        (".tarjeta img", "width", "100%"),
        ("h1", "text-transform", "uppercase"),
        (".precio", "text-decoration", "line-through"),
        (".boton", "display", None),
    ]
    # img width 100%
    if tiene_propiedad(css, "img", "width", "100"):
        r.ok("la imagen va al 100 %")
    else:
        r.fallo("la imagen de la tarjeta debe ir al 100 % de ancho")
    if tiene_propiedad(css, ".tarjeta", "position", "relative") and tiene_propiedad(css, ".sello", "position", "absolute"):
        r.ok("sello absoluto sobre tarjeta relative")
    else:
        r.fallo("la tarjeta relative y el sello absolute")
    if tiene_propiedad(css, "h1", "text-transform", "uppercase") or tiene_propiedad(css, ".titulo", "text-transform", "uppercase"):
        r.ok("el título va en mayúsculas")
    else:
        r.fallo("el título debe ir en mayúsculas con CSS")
    if tiene_propiedad(css, ".precio", "text-decoration", "line-through"):
        r.ok("el precio va tachado")
    else:
        r.fallo("el precio antiguo va tachado")
    if tiene_propiedad(css, ".boton", "display") or tiene_propiedad(css, "a.boton", "display"):
        r.ok("el enlace se presenta como botón")
    else:
        r.fallo("el enlace .boton necesita reglas de caja")
    ancho = EJERCICIOS / "ud02/b06/ancho.txt"
    # caja 300 + padding 16*2 + border 2*2 = 336
    if ancho.is_file() and "336" in ancho.read_text(encoding="utf-8"):
        r.ok("el ancho total calculado coincide con la caja del enunciado")
    else:
        r.fallo("escribe en ancho.txt el ancho de borde a borde con content-box")
    return r


def b07() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-b07", "ud02/b07/index.html")
    if raiz is None:
        return r
    _nu_basico(r, raiz, texto)
    base = ruta.parent
    rotas = []
    for n in raiz.buscar():
        for attr in ("src", "href"):
            ref = n.get(attr)
            if not ref:
                continue
            bajo = ref.lower()
            if "web.archive.org" in bajo or "pagina_files" in bajo or ref.startswith("http"):
                rotas.append(ref)
            dest = _resolver(base, ref)
            if dest is not None and not dest.exists() and not ref.startswith("#"):
                rotas.append(ref)
    if rotas:
        r.fallo("quedan rutas rotas o ajenas: " + ", ".join(sorted(set(rotas))))
    else:
        r.ok("ninguna ruta local da 404 y no hay archive ni pagina_files")
    if all("alt" in i.attrs for i in raiz.buscar("img")):
        r.ok("cada img tiene alt")
    controles = _controles(raiz)
    labels_for = {l.get("for") for l in raiz.buscar("label")}
    if controles and all(c.get("name") and c.get("id") in labels_for for c in controles):
        r.ok("cada campo tiene label y name")
    else:
        r.fallo("cada campo del formulario necesita label y name")
    css = EJERCICIOS / "ud02/b07/css/estilos.css"
    links = [l.get("href") for l in raiz.buscar("link")]
    if "css/estilos.css" in links and css.is_file():
        r.ok("la hoja enlazada existe con esas minúsculas")
    else:
        r.fallo("el link debe ser css/estilos.css y el fichero tiene que existir")
    return r


def b08() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-b08", "ud02/b08/index.html")
    if raiz is None:
        return r
    _nu_basico(r, raiz, texto)
    if len(raiz.buscar("main")) == 1:
        r.ok("hay un main")
    else:
        r.fallo("hace falta un solo main")
    links = [l.get("href") for l in raiz.buscar("link") if l.get("rel") == "stylesheet"]
    css_ruta = EJERCICIOS / "ud02/b08/css/estilos.css"
    if links and css_ruta.is_file():
        r.ok("hay hoja externa")
    else:
        r.fallo("enlaza css/estilos.css")
    css, cerrs = leer_css(css_ruta)
    for e in cerrs:
        r.fallo(e)
    if "display: flex" in css.replace(" ", "") or "display:flex" in css.replace(" ", "") or "display: grid" in css or "display:grid" in css.replace(" ", ""):
        r.ok("las columnas usan flex o grid")
    else:
        r.fallo("el contenedor de columnas debe usar display flex o grid")
    if "float:" in css or "position: absolute" in css or "position:absolute" in css.replace(" ", ""):
        r.fallo("no uses float ni absolute para las columnas")
    views = [m for m in raiz.buscar("meta") if m.get("name") == "viewport"]
    if views:
        r.ok("hay meta viewport")
    else:
        r.fallo('falta <meta name="viewport" content="width=device-width, initial-scale=1">')
    if "@media" in css and "600px" in css:
        r.ok("hay una regla @media")
    else:
        r.fallo("añade @media (max-width: 600px) para apilar")
    if raiz.buscar("table") and raiz.buscar("nav"):
        # table for layout of menu+content
        if any(dentro_de(nav, "table") for nav in raiz.buscar("nav")):
            r.fallo("no uses table para el menú y el contenido")
    return r


CHECKS = {
    "ud02-a01": a01,
    "ud02-a02": a02,
    "ud02-a03": a03,
    "ud02-a04": a04,
    "ud02-a05": a05,
    "ud02-a06": a06,
    "ud02-a07": a07,
    "ud02-a08": a08,
    "ud02-a09": a09,
    "ud02-a10": a10,
    "ud02-a11": a11,
    "ud02-a12": a12,
    "ud02-b01": b01,
    "ud02-b02": b02,
    "ud02-b03": b03,
    "ud02-b04": b04,
    "ud02-b05": b05,
    "ud02-b06": b06,
    "ud02-b07": b07,
    "ud02-b08": b08,
}
