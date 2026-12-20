"""Autochecks de UD02 HTML y CSS."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from urllib.parse import unquote, urlparse

from lib.cssutil import declaraciones, errores_css, leer_css, px, reglas, tiene_propiedad
from lib.htmltree import Nodo, dentro_de, ids_de, leer_html
from lib.resultado import Resultado
from lib.rutas import EJERCICIOS
from lib.tabla import celdas_de, expandir, filas_de
from lib.texto import cifra_unica, es_relleno, lleno, sin_comentarios_css, sin_comentarios_html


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
    if "___" in sin_comentarios_html(texto):
        r.fallo("queda algún hueco ___")
    elif texto:
        r.ok("no queda ningún hueco ___")
    return r, ruta, raiz, texto


def _textos_fallo(r: Resultado) -> list[str]:
    return [t for t, _ in r.fallos]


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
    if not titles:
        r.fallo("falta title")
    elif heads and dentro_de(titles[0], "head") and not dentro_de(titles[0], "body"):
        if lleno(titles[0].texto_junto() or titles[0].texto):
            r.ok("title está en head")
        else:
            r.fallo("title no puede quedar vacío")
    else:
        r.fallo("title debe estar dentro de head, no en body")


def a01() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-a01", "ud02/a01.html")
    if raiz is None:
        return r
    textos = _textos_fallo(r)
    if not any("parse" in t or "cerrar" in t or "abiertos" in t or "sin cerrar" in t for t in textos):
        r.ok("el HTML se lee")
    _esqueleto_basico(r, raiz, texto)
    links = raiz.buscar("link")
    hrefs = [ln.get("href") for ln in links if ln.get("rel") == "stylesheet"]
    if any(h == "css/estilos.css" for h in hrefs):
        r.ok("la hoja se enlaza como css/estilos.css")
        destino = (ruta.parent / "css/estilos.css").resolve()
        if destino.is_file():
            r.ok("el fichero css/estilos.css existe")
        else:
            r.fallo("css/estilos.css tiene que existir junto a a01.html")
    elif hrefs:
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
        if not lleno(ref):
            malas.append(ref or "(vacío)")
            continue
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
    hrefs = [ln.get("href") for ln in raiz.buscar("link")]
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
    imgs = raiz.buscar("img")
    if len(imgs) < 2:
        r.fallo("hacen falta las dos imágenes del enunciado")
        return r
    cartel, separador = imgs[0], imgs[1]
    if "alt" not in cartel.attrs:
        r.fallo("la imagen del cartel no tiene alt")
    else:
        alt = cartel.get("alt")
        if not lleno(alt) or es_relleno(alt) or alt.lower() in {"imagen", "foto", "img"} or len(alt) < 4:
            r.fallo("el alt del cartel debe describir la imagen, no un relleno")
        else:
            r.ok("la imagen de contenido tiene alt descriptivo")
    if "alt" not in separador.attrs:
        r.fallo("el separador no tiene alt")
    elif separador.get("alt") == "":
        r.ok('el separador decorativo tiene alt=""')
    else:
        r.fallo('el separador decorativo debe llevar alt=""')
    return r


def a04() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-a04", "ud02/a04.html")
    if raiz is None:
        return r
    for lista in raiz.buscar("ul") + raiz.buscar("ol"):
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
    items = [(li.texto_junto() or li.texto).strip() for li in raiz.buscar("li")]
    if items and any(es_relleno(t) or not lleno(t) for t in items):
        r.fallo("los ítems de las listas no pueden quedar vacíos ni con relleno")
    defs = [(n.texto_junto() or n.texto).strip() for n in dts + dds]
    if defs and any(es_relleno(t) or not lleno(t) for t in defs):
        r.fallo("dt y dd necesitan el texto de la ficha, no un relleno")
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
    if t.buscar("th"):
        r.ok("hay celdas th de días y horas")
    else:
        r.fallo("días y horas deben ser th")
    if any("bienvenid" in (p.texto_junto() + p.texto).lower() for p in raiz.buscar("p")):
        r.ok("el texto de bienvenida está en un p")
    else:
        r.fallo("el texto de bienvenida debe ir en un p")
    return r


def _span(celda: Nodo, nombre: str) -> int | None:
    bruto = celda.get(nombre)
    if not bruto:
        return 1
    if not lleno(bruto):
        return None
    try:
        return int(bruto)
    except ValueError:
        return None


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
    celdas = tablas[0].buscar("td") + tablas[0].buscar("th")
    if any(_span(c, "rowspan") == 2 for c in celdas):
        r.ok("hay una celda con rowspan")
    else:
        r.fallo("falta la celda con rowspan=\"2\"")
    if any((_span(c, "colspan") or 0) > 1 for c in celdas):
        r.ok("hay una celda con colspan")
    else:
        r.fallo("el recreo necesita un colspan mayor que 1")
    if len(filas) >= 3:
        propias = [len(celdas_de(tr)) for tr in filas]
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
    if forms and lleno(forms[0].get("action")):
        r.ok("el form tiene action")
    else:
        r.fallo("el form necesita action")
    ids = set(ids_de(raiz))
    for lab in raiz.buscar("label"):
        dest = lab.get("for")
        if dest and dest not in ids:
            r.fallo(f'label for="{dest}" no apunta a ningún id')
        for c in _controles(raiz):
            if dest and dest == c.get("name") and dest != c.get("id"):
                r.fallo("label for coincide con el name, no con el id")
    controles = _controles(raiz)
    if controles and all(lleno(c.get("id")) and lleno(c.get("name")) for c in controles):
        r.ok("cada control tiene id y name")
    else:
        r.fallo("cada campo necesita id y name")
    if raiz.buscar("textarea"):
        r.ok("hay textarea para el mensaje")
    else:
        r.fallo("el mensaje va en textarea")
    labels_for = {lab.get("for") for lab in raiz.buscar("label") if lab.get("for")}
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
        if len(names) == 1 and "" not in names and all(lleno(n) for n in names) and len(ids) == len(set(ids)) and all(lleno(i) for i in ids):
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
    cuerpo = " ".join((n.texto_junto() + n.texto) for n in raiz.buscar("article") + raiz.buscar("h1") + raiz.buscar("h2"))
    if "Blog del aula" not in (raiz.buscar("h1")[0].texto_junto() if raiz.buscar("h1") else "") and "Blog del aula" not in texto:
        r.fallo("conserva el contenido del blog; no lo sustituyas por un relleno")
    elif "Primera entrada" not in texto or "Hoy montamos el blog" not in texto:
        r.fallo("conserva el contenido del blog; no lo sustituyas por un relleno")
    else:
        r.ok("se conserva el texto del blog")
    _ = cuerpo
    return r


def a10() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-a10", "ud02/a10.html")
    if raiz is None:
        return r
    times = raiz.buscar("time")
    iso = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    if len(times) >= 2 and all(iso.match(t.get("datetime") or "") for t in times):
        r.ok("cada time tiene datetime ISO AAAA-MM-DD")
    else:
        r.fallo('cada fecha visible necesita <time datetime="AAAA-MM-DD">')
    h1 = raiz.buscar("h1")
    if len(h1) == 1:
        r.ok("hay exactamente un h1")
    else:
        r.fallo("debe haber exactamente un h1")
    asides = raiz.buscar("aside")
    if not asides:
        r.fallo("el lateral debe seguir en aside")
    else:
        hs = [h.tag for h in asides[0].buscar() if h.tag in {"h1", "h2", "h3", "h4"}]
        if "h3" in hs:
            r.fallo("el encabezado del lateral debe bajar a h2")
        elif "h2" in hs:
            r.ok("el lateral no deja un h3 huérfano")
        else:
            r.fallo("el lateral necesita su encabezado")
    return r


def a11() -> Resultado:
    css_rel = "ejercicios/ud02/a11/estilos.css"
    html_rel = "ejercicios/ud02/a11/index.html"
    txt_rel = "ejercicios/ud02/a11/ancho.txt"
    r = Resultado("ud02-a11", css_rel)
    html_r, ruta, raiz, texto = _html("ud02-a11-html", "ud02/a11/index.html")
    for t, _ in html_r.fallos:
        r.fallo(t, html_rel)
    if raiz is None:
        return r
    if not raiz.buscar("div") and "caja" not in texto:
        r.fallo("el HTML de la caja tiene que seguir en index.html", html_rel)
    css_ruta = EJERCICIOS / "ud02/a11/estilos.css"
    css, cerrs = leer_css(css_ruta)
    for e in cerrs:
        r.fallo(e, css_rel)
    if not cerrs:
        r.ok("el CSS se lee y las llaves cuadran")
    caja = None
    for sel, bloque in reglas(css):
        if ".caja" in sel:
            caja = bloque
    if not caja:
        r.fallo("falta la regla .caja", css_rel)
        return r
    d = declaraciones(caja)
    try:
        w = px(d.get("width", ""))
        pad = px(d.get("padding", "").split()[0] if d.get("padding") else "")
        brd = None
        if "border" in d:
            brd = px(d["border"])
        elif "border-width" in d:
            brd = px(d["border-width"])
        if w == 200 and pad == 10 and brd == 5:
            r.ok("la caja declara width 200, padding 10 y border 5")
        elif w and pad is not None and brd is not None:
            r.fallo("usa las medidas del comentario: width 200px, padding 10px, border 5px", css_rel)
        else:
            r.fallo("completa width, padding y border en .caja, en px", css_rel)
    except Exception:
        r.fallo("no se pueden leer las medidas de .caja", css_rel)
    if "margin" in d and "auto" in d.get("margin", ""):
        r.ok("margin auto centra la caja")
    else:
        r.fallo(".caja necesita margin con auto", css_rel)
    if tiene_propiedad(css, ".boton", "display", "block") and tiene_propiedad(css, ".boton", "text-decoration", "none"):
        r.ok(".boton es bloque y sin subrayado")
    else:
        r.fallo(".boton necesita display:block y text-decoration:none", css_rel)
    resp = EJERCICIOS / "ud02/a11/ancho.txt"
    if resp.is_file():
        cifra = cifra_unica(resp.read_text(encoding="utf-8"))
        if cifra == 230:
            r.ok("el ancho de borde a borde es el pedido")
        elif cifra is None:
            r.fallo("escribe en ancho.txt el ancho total en px", txt_rel)
        else:
            r.fallo("revisa el cálculo: con content-box el ancho total suma width + 2*padding + 2*border", txt_rel)
    else:
        r.fallo("escribe en ancho.txt el ancho total en px", txt_rel)
    return r


def a12() -> Resultado:
    html_rel = "ejercicios/ud02/a12/index.html"
    css_rel = "ejercicios/ud02/a12/css/estilos.css"
    r, ruta, raiz, texto = _html("ud02-a12", "ud02/a12/index.html")
    css_ruta = EJERCICIOS / "ud02/a12/css/estilos.css"
    css, cerrs = leer_css(css_ruta)
    for e in cerrs:
        r.fallo(e, css_rel)
    if raiz is None:
        return r
    if re.search(r"""style\s*=\s*['"][^'"]*color""", texto, re.I):
        r.fallo("no dejes el color en un atributo style; pásalo a una clase", html_rel)
    else:
        r.ok("no queda style de color en el HTML")
    if tiene_propiedad(css, ".tarjeta", "position", "relative"):
        r.ok(".tarjeta tiene position relative")
    else:
        r.fallo(".tarjeta necesita position: relative", css_rel)
    if tiene_propiedad(css, ".sello", "position", "absolute"):
        r.ok(".sello tiene position absolute")
    else:
        r.fallo(".sello necesita position: absolute", css_rel)
    if tiene_propiedad(css, ".aviso", "color"):
        r.ok("la clase .aviso define el color en la hoja")
    else:
        r.fallo("crea la clase .aviso en el CSS", css_rel)
    if raiz and any("aviso" in (n.get("class") or "").split() for n in raiz.buscar()):
        r.ok("el HTML usa la clase aviso")
    else:
        r.fallo('el párrafo debe usar class="aviso"', html_rel)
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
    txt_rel = "ejercicios/ud02/b01-explicaciones.txt"
    if raiz is None:
        return r
    _nu_basico(r, raiz, texto)
    expl = EJERCICIOS / "ud02/b01-explicaciones.txt"
    if expl.is_file():
        bruto = expl.read_text(encoding="utf-8").strip()
        if len(bruto) > 40 and not es_relleno(bruto) and len(set(bruto.lower()) - {" ", "\n", "x"}) > 5:
            r.pendiente("las explicaciones de cada error las revisa el profesor", txt_rel)
        else:
            r.fallo("escribe en b01-explicaciones.txt cada error, no un relleno", txt_rel)
    else:
        r.fallo("escribe en b01-explicaciones.txt cada error, no solo el número de línea", txt_rel)
    if not any("title" in t for t, _ in r.fallos) and raiz.buscar("title"):
        r.ok("hay un title")
    return r


def b02() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-b02", "ud02/b02.html")
    md_rel = "ejercicios/ud02/b02.md"
    if raiz is None:
        return r
    if not raiz.buscar("html") or not raiz.buscar("body"):
        r.fallo("escribe la página en b02.html; el texto de partida está en b02.md", md_rel)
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
    comentarios = re.findall(r"<!--(.*?)-->", texto, re.S)
    propios = [c for c in comentarios if "UD02 B02" not in c and c.strip()]
    if propios:
        r.ok("hay un comentario")
    else:
        r.fallo("incluye un comentario HTML distinto del de partida")
    visible = (raiz.texto_junto() + texto).lower()
    if "brújula" in visible or "brujula" in visible:
        r.ok("la página habla del club del texto")
    else:
        r.fallo("convierte el texto de b02.md: tiene que aparecer el club", md_rel)
    if "16" not in visible and "marzo" not in visible:
        r.fallo("incluye datos del texto: la fecha o las plazas", md_rel)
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
    celdas = t.buscar("td") + t.buscar("th")
    if not any((_span(c, "colspan") or 0) > 1 for c in celdas):
        r.fallo("falta un colspan")
    if not any((_span(c, "rowspan") or 0) > 1 for c in celdas):
        r.fallo("falta un rowspan")
    estilos = " ".join((s.texto_junto() + s.texto) for s in raiz.buscar("style"))
    estilos = sin_comentarios_css(estilos)
    if "border-collapse" in estilos:
        r.ok("el CSS interno usa border-collapse")
    else:
        r.fallo("los bordes van con CSS, con border-collapse")
    return r


def b04() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-b04", "ud02/b04.html")
    txt_rel = "ejercicios/ud02/b04-respuesta.txt"
    if raiz is None:
        return r
    forms = raiz.buscar("form")
    if forms and forms[0].get("method").lower() == "post":
        r.ok("method post")
    else:
        r.fallo("hay contraseña: method debe ser post")
    ids = set(ids_de(raiz))
    labels_for = {lab.get("for") for lab in raiz.buscar("label")}
    controles = _controles(raiz)
    if controles and all(lleno(c.get("name")) and lleno(c.get("id")) and c.get("id") in labels_for for c in controles):
        r.ok("cada control tiene label, id y name")
    else:
        r.fallo("cada campo necesita label enlazado, id y name")
    radios = [i for i in raiz.buscar("input") if i.get("type") == "radio"]
    if len(radios) >= 2 and len({i.get("name") for i in radios}) == 1:
        r.ok("los radios del grupo comparten name")
    else:
        r.fallo("los radios excluyentes deben compartir name")
    casillas = [i for i in raiz.buscar("input") if i.get("type") == "checkbox"]
    if casillas and any("required" in c.attrs for c in casillas):
        r.ok("hay un checkbox obligatorio")
    else:
        r.fallo("el comentario pide un checkbox obligatorio")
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
        txt = resp.read_text(encoding="utf-8").strip()
        bajo = txt.lower()
        if es_relleno(txt) or len(txt) < 25 or bajo in {"required"}:
            r.fallo("explica con una frase qué hace el navegador si se envía vacío", txt_rel)
        elif "bloque" in bajo or "no env" in bajo or "impide" in bajo or "no deja" in bajo:
            r.ok("la respuesta menciona que el navegador no envía el formulario vacío")
        else:
            r.fallo("explica qué hace el navegador si se envía vacío con required", txt_rel)
    else:
        r.fallo("escribe en b04-respuesta.txt qué pasa al enviar el formulario vacío", txt_rel)
    return r


def b05() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-b05", "ud02/b05.html")
    txt_rel = "ejercicios/ud02/b05-respuestas.txt"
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
    if resp.is_file():
        bruto = resp.read_text(encoding="utf-8").strip()
        if len(bruto) > 40 and not es_relleno(bruto):
            r.pendiente("las tres preguntas de b05 las revisa el profesor", txt_rel)
        else:
            r.fallo("responde las tres preguntas en b05-respuestas.txt, sin relleno", txt_rel)
    else:
        r.fallo("responde las tres preguntas en b05-respuestas.txt", txt_rel)
    return r


def _sha(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def b06() -> Resultado:
    css_rel = "ejercicios/ud02/b06/estilos.css"
    html_rel = "ejercicios/ud02/b06/tarjeta.html"
    txt_rel = "ejercicios/ud02/b06/ancho.txt"
    r = Resultado("ud02-b06", css_rel)
    html = EJERCICIOS / "ud02/b06/tarjeta.html"
    origen = EJERCICIOS / "ud02/b06/tarjeta.origen.html"
    if not html.is_file() or not origen.is_file():
        r.fallo("faltan tarjeta.html o la copia de origen", html_rel)
        return r
    if _sha(html) == _sha(origen):
        r.ok("tarjeta.html no se ha modificado")
    else:
        r.fallo("no toques tarjeta.html; el trabajo va en estilos.css", html_rel)
    raiz, texto, errs = leer_html(html)
    if 'rel="stylesheet"' in texto and "estilos.css" in texto:
        r.ok("la tarjeta enlaza estilos.css")
    else:
        r.fallo("tarjeta.html debe enlazar estilos.css", html_rel)
    css, cerrs = leer_css(EJERCICIOS / "ud02/b06/estilos.css")
    for e in cerrs:
        r.fallo(e, css_rel)
    if not cerrs:
        r.ok("el CSS parsea")
    if tiene_propiedad(css, "img", "width", "100%"):
        r.ok("la imagen va al 100 %")
    else:
        r.fallo("la imagen de la tarjeta debe ir al 100 % de ancho", css_rel)
    if tiene_propiedad(css, ".tarjeta", "position", "relative") and tiene_propiedad(css, ".sello", "position", "absolute"):
        r.ok("sello absoluto sobre tarjeta relative")
    else:
        r.fallo("la tarjeta relative y el sello absolute", css_rel)
    if tiene_propiedad(css, "h1", "text-transform", "uppercase") or tiene_propiedad(css, ".titulo", "text-transform", "uppercase"):
        r.ok("el título va en mayúsculas")
    else:
        r.fallo("el título debe ir en mayúsculas con CSS", css_rel)
    if tiene_propiedad(css, ".precio", "text-decoration", "line-through"):
        r.ok("el precio va tachado")
    else:
        r.fallo("el precio antiguo va tachado", css_rel)
    boton_display = tiene_propiedad(css, ".boton", "display", "block") or tiene_propiedad(
        css, ".boton", "display", "inline-block"
    ) or tiene_propiedad(css, "a.boton", "display", "block") or tiene_propiedad(css, "a.boton", "display", "inline-block")
    boton_caja = (
        tiene_propiedad(css, ".boton", "padding")
        or tiene_propiedad(css, ".boton", "background")
        or tiene_propiedad(css, ".boton", "border")
        or tiene_propiedad(css, "a.boton", "padding")
    )
    if boton_display and boton_caja:
        r.ok("el enlace se presenta como botón")
    else:
        r.fallo("el enlace .boton necesita display de caja y padding, fondo o borde", css_rel)
    ancho = EJERCICIOS / "ud02/b06/ancho.txt"
    if ancho.is_file():
        cifra = cifra_unica(ancho.read_text(encoding="utf-8"))
        if cifra == 336:
            r.ok("el ancho total calculado coincide con la caja del enunciado")
        else:
            r.fallo("escribe en ancho.txt el ancho de borde a borde con content-box", txt_rel)
    else:
        r.fallo("escribe en ancho.txt el ancho de borde a borde con content-box", txt_rel)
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
    labels_for = {lab.get("for") for lab in raiz.buscar("label")}
    if controles and all(lleno(c.get("name")) and c.get("id") in labels_for for c in controles):
        r.ok("cada campo tiene label y name")
    else:
        r.fallo("cada campo del formulario necesita label y name")
    css = EJERCICIOS / "ud02/b07/css/estilos.css"
    links = [ln.get("href") for ln in raiz.buscar("link")]
    if "css/estilos.css" in links and css.is_file():
        r.ok("la hoja enlazada existe con esas minúsculas")
    else:
        r.fallo("el link debe ser css/estilos.css y el fichero tiene que existir")
    return r


def b08() -> Resultado:
    r, ruta, raiz, texto = _html("ud02-b08", "ud02/b08/index.html")
    css_rel = "ejercicios/ud02/b08/css/estilos.css"
    if raiz is None:
        return r
    _nu_basico(r, raiz, texto)
    if len(raiz.buscar("main")) == 1:
        r.ok("hay un main")
    else:
        r.fallo("hace falta un solo main")
    links = [ln.get("href") for ln in raiz.buscar("link") if ln.get("rel") == "stylesheet"]
    css_ruta = EJERCICIOS / "ud02/b08/css/estilos.css"
    if "css/estilos.css" in links and css_ruta.is_file():
        r.ok("hay hoja externa")
    else:
        r.fallo("enlaza css/estilos.css")
    css, cerrs = leer_css(css_ruta)
    css_limpio = sin_comentarios_css(css)
    for e in cerrs:
        r.fallo(e, css_rel)
    compacto = css_limpio.replace(" ", "")
    if "display:flex" in compacto or "display:grid" in compacto:
        r.ok("las columnas usan flex o grid")
    else:
        r.fallo("el contenedor de columnas debe usar display flex o grid", css_rel)
    if "float:" in css_limpio or "position:absolute" in compacto:
        r.fallo("no uses float ni absolute para las columnas", css_rel)
    views = [m for m in raiz.buscar("meta") if m.get("name") == "viewport"]
    if views:
        r.ok("hay meta viewport")
    else:
        r.fallo('falta <meta name="viewport" content="width=device-width, initial-scale=1">')
    if "@media" in css_limpio and "600px" in css_limpio:
        r.ok("hay una regla @media")
    else:
        r.fallo("añade @media (max-width: 600px) para apilar", css_rel)
    if raiz.buscar("table") and raiz.buscar("nav"):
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
