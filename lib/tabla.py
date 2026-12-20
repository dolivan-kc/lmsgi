"""Expande colspan/rowspan para comprobar que la rejilla es rectangular."""

from __future__ import annotations

from lib.htmltree import Nodo


def filas_de(tabla: Nodo) -> list[Nodo]:
    filas: list[Nodo] = []
    for zona in ("thead", "tbody", "tfoot"):
        for z in tabla.hijos_tag(zona):
            filas.extend(z.hijos_tag("tr"))
    filas.extend(tabla.hijos_tag("tr"))
    return filas


def celdas_de(tr: Nodo) -> list[Nodo]:
    return [h for h in tr.hijos if h.tag in {"td", "th"}]


def expandir(tabla: Nodo) -> tuple[list[int], list[str]]:
    ocupado: dict[tuple[int, int], bool] = {}
    anchos: list[int] = []
    errores: list[str] = []
    filas = filas_de(tabla)
    for r, tr in enumerate(filas):
        c = 0
        propias = 0
        for celda in celdas_de(tr):
            while ocupado.get((r, c)):
                c += 1
            try:
                cs = int(celda.get("colspan") or "1")
                rs = int(celda.get("rowspan") or "1")
            except ValueError:
                errores.append("colspan o rowspan no es un número")
                cs, rs = 1, 1
            if cs < 1 or rs < 1:
                errores.append("colspan o rowspan menor que 1")
                cs, rs = max(cs, 1), max(rs, 1)
            for dr in range(rs):
                for dc in range(cs):
                    ocupado[(r + dr, c + dc)] = True
            c += cs
            propias += 1
        while ocupado.get((r, c)):
            c += 1
        anchos.append(c)
        tr.attrs["_celdas_propias"] = str(propias)
    if anchos and len(set(anchos)) != 1:
        errores.append(f"la rejilla no es rectangular: anchos {anchos}")
    return anchos, errores
