"""Árbol HTML mínimo con la biblioteca estándar."""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path


VACIAS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


class Nodo:
    def __init__(self, tag: str, attrs: dict[str, str] | None = None, padre: Nodo | None = None):
        self.tag = tag
        self.attrs = attrs or {}
        self.padre = padre
        self.hijos: list[Nodo] = []
        self.texto = ""

    def get(self, nombre: str, defecto: str = "") -> str:
        return self.attrs.get(nombre, defecto)

    def texto_junto(self) -> str:
        partes = [self.texto]
        for h in self.hijos:
            partes.append(h.texto_junto())
            if h.padre is self:
                partes.append(h.texto)
        return "".join(partes)

    def buscar(self, tag: str | None = None, **attrs: str) -> list[Nodo]:
        hallados: list[Nodo] = []
        if tag is None or self.tag == tag:
            if all(self.attrs.get(k) == v for k, v in attrs.items()):
                if self.tag != "#documento":
                    hallados.append(self)
        for h in self.hijos:
            hallados.extend(h.buscar(tag, **attrs))
        return hallados

    def hijos_tag(self, tag: str) -> list[Nodo]:
        return [h for h in self.hijos if h.tag == tag]


class _Parser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.raiz = Nodo("#documento")
        self.pila = [self.raiz]
        self.errores: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        d = {k: (v if v is not None else "") for k, v in attrs}
        nodo = Nodo(tag, d, self.pila[-1])
        self.pila[-1].hijos.append(nodo)
        if tag not in VACIAS:
            self.pila.append(nodo)

    def handle_endtag(self, tag: str) -> None:
        if tag in VACIAS:
            return
        for i in range(len(self.pila) - 1, 0, -1):
            if self.pila[i].tag == tag:
                if i != len(self.pila) - 1:
                    abiertos = ", ".join(n.tag for n in self.pila[i + 1 :])
                    self.errores.append(f"cierre </{tag}> con elementos aún abiertos: {abiertos}")
                self.pila = self.pila[:i]
                return
        self.errores.append(f"cierre </{tag}> sin apertura")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        d = {k: (v if v is not None else "") for k, v in attrs}
        nodo = Nodo(tag, d, self.pila[-1])
        self.pila[-1].hijos.append(nodo)

    def handle_data(self, data: str) -> None:
        self.pila[-1].texto += data

    def close(self) -> None:
        super().close()
        if len(self.pila) > 1:
            abiertos = ", ".join(n.tag for n in self.pila[1:])
            self.errores.append(f"quedan elementos sin cerrar: {abiertos}")


def parsear_html(texto: str) -> tuple[Nodo, list[str]]:
    p = _Parser()
    try:
        p.feed(texto)
        p.close()
    except Exception as exc:  # pragma: no cover
        return p.raiz, [f"el HTML no se puede leer: {exc}"]
    return p.raiz, p.errores


def leer_html(ruta: Path) -> tuple[Nodo | None, str, list[str]]:
    if not ruta.is_file():
        return None, "", [f"no existe el fichero {ruta}"]
    texto = ruta.read_text(encoding="utf-8")
    raiz, errores = parsear_html(texto)
    return raiz, texto, errores


def ids_de(raiz: Nodo) -> list[str]:
    return [n.get("id") for n in raiz.buscar() if n.get("id")]


def dentro_de(nodo: Nodo, tag: str) -> bool:
    actual = nodo.padre
    while actual is not None:
        if actual.tag == tag:
            return True
        actual = actual.padre
    return False
