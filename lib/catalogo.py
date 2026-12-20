"""Índice de ejercicios y mínimos de cada bloque."""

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
