"""Índice de ejercicios y mínimos de cada bloque."""

from __future__ import annotations

import re

GUIADOS = [
    ("ud01-a1", "UD01 A1  Documento XML mínimo"),
    ("ud01-a2", "UD01 A2  Cinco fallos de bien formado"),
    ("ud01-a3", "UD01 A3  Entidades y espacio de nombres"),
    ("ud02-a01", "UD02 A01 Esqueleto HTML"),
    ("ud02-a02", "UD02 A02 Rutas de un zip"),
    ("ud02-a03", "UD02 A03 Texto e imagen"),
    ("ud02-a04", "UD02 A04 Listas"),
    ("ud02-a05", "UD02 A05 Tabla sencilla"),
    ("ud02-a06", "UD02 A06 colspan y rowspan"),
    ("ud02-a07", "UD02 A07 Formulario y anclas"),
    ("ud02-a08", "UD02 A08 Radio, select y meter"),
    ("ud02-a09", "UD02 A09 Semántica"),
    ("ud02-a10", "UD02 A10 Fechas y encabezados"),
    ("ud02-a11", "UD02 A11 Caja y enlace"),
    ("ud02-a12", "UD02 A12 Sello y hoja"),
    ("ud03-a1", "UD03 A1  Esqueleto RSS 2.0"),
    ("ud03-a2", "UD03 A2  Esqueleto Atom 1.0"),
    ("ud03-a3", "UD03 A3  Anunciar el canal"),
]

PRACTICAS = [
    ("ud01-b1", "UD01 B1  Tabla a XML"),
    ("ud02-b01", "UD02 B01 Seis errores de validación"),
    ("ud02-b02", "UD02 B02 Página desde texto plano"),
    ("ud02-b03", "UD02 B03 Horario con celdas unidas"),
    ("ud02-b04", "UD02 B04 Formulario de inscripción"),
    ("ud02-b05", "UD02 B05 De div a semántica"),
    ("ud02-b06", "UD02 B06 Tarjeta solo con CSS"),
    ("ud02-b07", "UD02 B07 Entrega rota"),
    ("ud02-b08", "UD02 B08 Mini sitio HTML y CSS"),
    ("ud03-b1", "UD03 B1  Canal del ciclo"),
]

FICHEROS = {
    "ud01-a1": ["ejercicios/ud01/a1.xml"],
    "ud01-a2": ["ejercicios/ud01/a2.xml"],
    "ud01-a3": ["ejercicios/ud01/a3.xml"],
    "ud01-b1": ["ejercicios/ud01/b1.xml"],
    "ud02-a01": ["ejercicios/ud02/a01.html"],
    "ud02-a02": ["ejercicios/ud02/a02/index.html"],
    "ud02-a03": ["ejercicios/ud02/a03.html"],
    "ud02-a04": ["ejercicios/ud02/a04.html"],
    "ud02-a05": ["ejercicios/ud02/a05.html"],
    "ud02-a06": ["ejercicios/ud02/a06.html"],
    "ud02-a07": ["ejercicios/ud02/a07.html"],
    "ud02-a08": ["ejercicios/ud02/a08.html"],
    "ud02-a09": ["ejercicios/ud02/a09.html"],
    "ud02-a10": ["ejercicios/ud02/a10.html"],
    "ud02-a11": [
        "ejercicios/ud02/a11/estilos.css",
        "ejercicios/ud02/a11/ancho.txt",
        "ejercicios/ud02/a11/index.html",
    ],
    "ud02-a12": ["ejercicios/ud02/a12/index.html", "ejercicios/ud02/a12/css/estilos.css"],
    "ud02-b01": ["ejercicios/ud02/b01.html", "ejercicios/ud02/b01-explicaciones.txt"],
    "ud02-b02": ["ejercicios/ud02/b02.html", "ejercicios/ud02/b02.md"],
    "ud02-b03": ["ejercicios/ud02/b03.html"],
    "ud02-b04": ["ejercicios/ud02/b04.html", "ejercicios/ud02/b04-respuesta.txt"],
    "ud02-b05": ["ejercicios/ud02/b05.html", "ejercicios/ud02/b05-respuestas.txt"],
    "ud02-b06": ["ejercicios/ud02/b06/estilos.css", "ejercicios/ud02/b06/ancho.txt"],
    "ud02-b07": ["ejercicios/ud02/b07/index.html"],
    "ud02-b08": ["ejercicios/ud02/b08/index.html", "ejercicios/ud02/b08/css/estilos.css"],
    "ud03-a1": ["ejercicios/ud03/a1.rss"],
    "ud03-a2": ["ejercicios/ud03/a2.atom"],
    "ud03-a3": ["ejercicios/ud03/a3.html"],
    "ud03-b1": [
        "ejercicios/ud03/b01/ciclo.rss",
        "ejercicios/ud03/b01/ciclo.atom",
        "ejercicios/ud03/b01/index.html",
    ],
}

MINIMOS = {
    "ud01-a": (3, 3),
    "ud01-b": (1, 1),
    "ud01-c": (5, 6),
    "ud02-a": (10, 12),
    "ud02-b": (6, 8),
    "ud02-c": (12, 16),
    "ud03-a": (3, 3),
    "ud03-b": (1, 1),
    "ud03-c": (4, 5),
}

ORDEN = (
    [c for c, _ in GUIADOS if c.startswith("ud01")]
    + [c for c, _ in PRACTICAS if c.startswith("ud01")]
    + ["test-ud01"]
    + [c for c, _ in GUIADOS if c.startswith("ud02")]
    + [c for c, _ in PRACTICAS if c.startswith("ud02")]
    + ["test-ud02"]
    + [c for c, _ in GUIADOS if c.startswith("ud03")]
    + [c for c, _ in PRACTICAS if c.startswith("ud03")]
    + ["test-ud03"]
    + ["examen"]
)

TODOS_CODIGOS = [c for c, _ in GUIADOS + PRACTICAS]
TITULOS = dict(GUIADOS + PRACTICAS)


def normalizar_codigo(bruto: str) -> str:
    s = (bruto or "").strip().lower().replace("_", "-").replace(" ", "")
    m = re.fullmatch(r"(ud0[13])-([abc])0*(\d+)", s)
    if m:
        return f"{m.group(1)}-{m.group(2)}{int(m.group(3))}"
    m = re.fullmatch(r"(ud02)-([abc])(\d+)", s)
    if m:
        letra, num = m.group(2), int(m.group(3))
        if letra == "c":
            return f"ud02-c{num:02d}"
        return f"ud02-{letra}{num:02d}"
    return s


def siguiente_de(codigo: str) -> str | None:
    secuencia = (
        [c for c, _ in GUIADOS]
        + [c for c, _ in PRACTICAS]
    )
    if codigo not in secuencia:
        return None
    i = secuencia.index(codigo)
    if i + 1 < len(secuencia):
        return secuencia[i + 1]
    return None
