"""Textos cortos, iguales en la terminal con color y en la ventana."""

from __future__ import annotations

import re

from lib.avance import UNIDADES, resumen, siguiente_paso
from lib.resultado import Resultado

APP = "Repaso LMSGI"
LEMA = "Un paso cada vez."
BIENVENIDA = "XML, HTML y CSS, y sindicación. Empieza por lo siguiente. No hace falta hacerlo todo hoy."
BOTON_TERMINAL = "Usar la terminal"
BOTON_INTERFAZ = "Abrir la interfaz"
AYUDA_TERMINAL = "La misma práctica, con colores y menús cortos."
AYUDA_INTERFAZ = "Una ventana tranquila, con el siguiente paso a la vista."

XML_TECNICO = re.compile(r"^el XML no está bien formado:\s*(.*)$", re.I)


def tarea_visible(tarea: str) -> str:
    texto = " ".join((tarea or "").split())
    texto = re.sub(r"\s*Cuando acabes:.*$", "", texto, flags=re.I)
    return texto.strip()


def suavizar_fallo(texto: str) -> tuple[str, str]:
    """Devuelve (frase clara, detalle técnico o vacío)."""
    m = XML_TECNICO.match(texto or "")
    if m:
        return (
            "El XML no se puede leer. Revisa etiquetas, comillas y cierres.",
            m.group(1).strip(),
        )
    return texto, ""


def frase_siguiente(paso: dict | None = None) -> str:
    paso = paso or siguiente_paso()
    if paso["tipo"] == "ejercicio":
        return f"Siguiente: {paso['titulo']}"
    if paso["tipo"] == "test":
        if paso.get("reintento"):
            return f"Siguiente: repetir el {paso['titulo']}"
        return f"Siguiente: {paso['titulo']}"
    if paso["tipo"] == "examen":
        return "Siguiente: un examen de práctica, cuando quieras cerrar el repaso."
    return "Has visto el recorrido. Puedes repetir lo que quieras."


def linea_avance() -> str:
    r = resumen()
    return (
        f"{r['ejercicios_listos']} de {r['ejercicios_total']} ejercicios listos"
        f"   ·   tests {r['tests_ok']} de {r['tests_total']}"
    )


def bloques_resultado(resultado: Resultado) -> list[tuple[str, str]]:
    """Pares (tono, texto). Tonos: titulo, hecho, espera, suave, cierre."""
    lineas: list[tuple[str, str]] = []
    if resultado.aprobado:
        if resultado.pendientes:
            lineas.append(("cierre", "La parte automática está lista. El profesor revisa lo marcado."))
        else:
            lineas.append(("cierre", "Listo. Puedes pasar al siguiente paso."))
    else:
        lineas.append(("cierre", "Aún no está listo. Corrige lo marcado y vuelve a comprobar."))
    if resultado.fallos:
        lineas.append(("titulo", "Mira esto"))
        for texto, fichero in resultado.fallos:
            claro, detalle = suavizar_fallo(texto)
            lineas.append(("espera", claro))
            if detalle:
                lineas.append(("suave", detalle))
            if fichero:
                lineas.append(("suave", f"Abre {fichero}"))
    if resultado.pendientes:
        lineas.append(("titulo", "Lo revisa el profesor"))
        for texto, fichero in resultado.pendientes:
            lineas.append(("suave", texto))
            if fichero:
                lineas.append(("suave", f"Abre {fichero}"))
    if resultado.pasados:
        lineas.append(("titulo", "Esto ya está bien"))
        for texto in resultado.pasados:
            lineas.append(("hecho", texto))
    return lineas


def nombre_unidad(unidad: str) -> str:
    info = UNIDADES.get(unidad)
    if not info:
        return unidad
    return f"{info['nombre']}  {info['titulo']}"


AYUDA = [
    "1. Pulsa Continuar. Te lleva al siguiente paso.",
    "2. Abre el fichero que se indica. Complétalo y guárdalo.",
    "3. Vuelve aquí y pulsa Comprobar.",
    "4. Si algo no está listo, el programa dice qué mirar. No da la solución.",
    "Al terminar una unidad, haz su test. El examen de práctica va al final.",
]
