"""Sorteo de un examen de práctica y corrección de la parte objetiva."""

from __future__ import annotations

import json
import random
from datetime import datetime
from pathlib import Path

from lib.huellas import coincide
from lib.rutas import BANCO, INTENTOS


def _banco() -> dict:
    return json.loads((BANCO / "examen.json").read_text(encoding="utf-8"))


def _barajar_opciones(item: dict, rng: random.Random) -> dict:
    copia = json.loads(json.dumps(item))
    if "opciones" in copia:
        pares = list(copia["opciones"].items())
        rng.shuffle(pares)
        letras = "abcd"
        copia["opciones"] = {letras[i]: texto for i, (_, texto) in enumerate(pares)}
    if "preguntas" in copia:
        copia["preguntas"] = [_barajar_opciones(p, rng) for p in copia["preguntas"]]
    return copia


def _elegir(rng: random.Random) -> list[dict]:
    b = _banco()
    ud2_teo = [x for x in b["ud02_teoria"] if x["tipo"] == "test"]
    ud2_casos = [x for x in b["ud02_teoria"] if x["tipo"] == "caso"]
    ud2_cortas = [x for x in b["ud02_teoria"] if x["tipo"] == "corta"]
    ud1_teo = [x for x in b["ud01_teoria"] if x["tipo"] == "test"]
    ud1_cortas = [x for x in b["ud01_teoria"] if x["tipo"] == "corta"]
    ud3_teo = [x for x in b["ud03_teoria"] if x["tipo"] == "test"]
    ud3_cortas = [x for x in b["ud03_teoria"] if x["tipo"] == "corta"]

    items: list[dict] = []
    items.extend(rng.sample(ud2_teo, 8))
    items.append(rng.choice(ud2_casos))
    items.extend(rng.sample(ud2_cortas, 2))
    items.extend(rng.sample(ud1_teo, 3))
    items.append(ud1_cortas[0])
    if rng.random() < 0.5:
        items.extend(rng.sample(ud3_teo, 2))
    else:
        items.append(rng.choice(ud3_teo))
        items.append(ud3_cortas[0])
    return items


def _aplanar(items: list[dict]) -> list[dict]:
    planos: list[dict] = []
    n = 1
    for item in items:
        if item["tipo"] == "caso":
            for p in item["preguntas"]:
                planos.append(
                    {
                        "n": n,
                        "id": p["id"],
                        "unidad": item["unidad"],
                        "tipo": "linea" if p.get("linea") else "test",
                        "enunciado": p["enunciado"],
                        "opciones": p.get("opciones"),
                        "caso": item["enunciado"],
                        "codigo": item.get("codigo", ""),
                    }
                )
                n += 1
        elif item["tipo"] == "corta":
            planos.append(
                {
                    "n": n,
                    "id": item["id"],
                    "unidad": item["unidad"],
                    "tipo": "corta",
                    "enunciado": item["enunciado"],
                }
            )
            n += 1
        else:
            planos.append(
                {
                    "n": n,
                    "id": item["id"],
                    "unidad": item["unidad"],
                    "tipo": "linea" if item.get("linea") else "test",
                    "enunciado": item["enunciado"],
                    "opciones": item.get("opciones"),
                }
            )
            n += 1
    return planos


def sortear(semilla: int | None = None) -> Path:
    if semilla is None:
        semilla = random.SystemRandom().randint(1, 10_000_000)
    rng = random.Random(semilla)
    items = [_barajar_opciones(x, rng) for x in _elegir(rng)]
    planos = _aplanar(items)
    recuento = {"ud01": 0, "ud02": 0, "ud03": 0}
    for p in planos:
        recuento[p["unidad"]] += 1
    if recuento != {"ud01": 4, "ud02": 14, "ud03": 2} or len(planos) != 20:
        raise RuntimeError(f"el sorteo no respeta 14/4/2: {recuento} total {len(planos)}")

    marca = datetime.now().strftime("%Y%m%d-%H%M%S")
    carpeta = INTENTOS / f"intento-{marca}-s{semilla}"
    carpeta.mkdir(parents=True, exist_ok=True)

    lineas = [
        "# Examen de práctica LMSGI",
        "",
        f"Semilla: {semilla}",
        "20 ítems a 0,5. Test: acierto +0,5, fallo −0,125, blanco 0.",
        "Las respuestas cortas las revisa el profesor.",
        "Pesos del sorteo: UD02 14 ítems, UD01 4, UD03 2.",
        "",
    ]
    hoja = {}
    caso_visto = None
    for p in planos:
        if p.get("caso") and p["caso"] != caso_visto:
            caso_visto = p["caso"]
            lineas.append(f"## {p['caso']}")
            lineas.append("")
            lineas.append("```")
            lineas.append(p.get("codigo", ""))
            lineas.append("```")
            lineas.append("")
        lineas.append(f"### {p['n']}. ({p['unidad']}) {p['enunciado']}")
        if p.get("opciones"):
            for letra, texto in p["opciones"].items():
                lineas.append(f"- {letra}) {texto}")
        elif p["tipo"] == "corta":
            lineas.append("Respuesta corta. Escríbela en respuestas.json.")
        else:
            lineas.append("Respuesta de una línea.")
        lineas.append("")
        hoja[str(p["n"])] = ""

    (carpeta / "enunciado.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    (carpeta / "respuestas.json").write_text(
        json.dumps(hoja, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    interno = {
        "semilla": semilla,
        "preguntas": [
            {
                "n": p["n"],
                "id": p["id"],
                "tipo": p["tipo"],
                "unidad": p["unidad"],
                "opciones": p.get("opciones"),
            }
            for p in planos
        ],
    }
    (carpeta / "intento.json").write_text(
        json.dumps(interno, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Intento creado en {carpeta}")
    print("Lee enunciado.md, rellena respuestas.json y ejecuta:")
    print(f"  python3 repaso.py corregir {carpeta}")
    return carpeta


def _texto_marcado(preg: dict, bruto: str) -> str:
    bruto = (bruto or "").strip()
    opciones = preg.get("opciones") or {}
    if preg["tipo"] == "test" and bruto.lower() in opciones:
        return opciones[bruto.lower()]
    return bruto


def corregir(carpeta: Path) -> None:
    carpeta = Path(carpeta)
    intento = json.loads((carpeta / "intento.json").read_text(encoding="utf-8"))
    hoja = json.loads((carpeta / "respuestas.json").read_text(encoding="utf-8"))
    aciertos = fallos = blancos = 0
    cortas = []
    print(f"Corrección objetiva de {carpeta}")
    print("No se muestra la opción correcta ni la justificación.")
    for preg in intento["preguntas"]:
        n = str(preg["n"])
        bruto = str(hoja.get(n, "")).strip()
        if preg["tipo"] == "corta":
            if not bruto:
                print(f"  {n}: corta en blanco — pendiente de revisión")
            else:
                print(f"  {n}: corta entregada — pendiente de revisión")
            cortas.append(n)
            continue
        if not bruto:
            print(f"  {n}: blanco")
            blancos += 1
            continue
        texto = _texto_marcado(preg, bruto)
        if coincide(preg["id"], texto):
            print(f"  {n}: acierto")
            aciertos += 1
        else:
            print(f"  {n}: fallo")
            fallos += 1
    nota_test = aciertos * 0.5 - fallos * 0.125
    print()
    print(f"Test objetivo: {aciertos} aciertos, {fallos} fallos, {blancos} en blanco.")
    print(f"Nota del test (sin las cortas): {nota_test:.3f}")
    print(f"Cortas para el profesor: {', '.join(cortas) if cortas else 'ninguna'}")
    informe = {
        "aciertos": aciertos,
        "fallos": fallos,
        "blancos": blancos,
        "nota_test": nota_test,
        "cortas_pendientes": cortas,
    }
    (carpeta / "correccion.json").write_text(
        json.dumps(informe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
