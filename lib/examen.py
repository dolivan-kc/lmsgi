"""Sorteo de un examen de práctica y corrección de la parte objetiva."""

from __future__ import annotations

import json
import random
from datetime import datetime
from pathlib import Path

from lib.huellas import coincide, letras_marcadas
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


def ultimo_intento() -> Path | None:
    if not INTENTOS.is_dir():
        return None
    carpetas = sorted(
        [p for p in INTENTOS.iterdir() if p.is_dir() and (p / "intento.json").is_file()],
        key=lambda p: p.name,
    )
    return carpetas[-1] if carpetas else None


def listar_intentos() -> list[Path]:
    if not INTENTOS.is_dir():
        return []
    return sorted(
        [p for p in INTENTOS.iterdir() if p.is_dir() and (p / "intento.json").is_file()],
        key=lambda p: p.name,
    )


def preguntas_publicas(carpeta: Path) -> tuple[list[dict] | None, str | None]:
    """Preguntas del intento, sin la respuesta correcta."""
    ruta = Path(carpeta) / "preguntas.json"
    if ruta.is_file():
        datos, err = _leer_json_lista(ruta, "preguntas.json")
        if err:
            return None, err
        return datos, None
    intento, err = _leer_json(Path(carpeta) / "intento.json", "intento.json")
    if err or intento is None:
        return None, err or "No se puede leer el intento."
    publicas = []
    for preg in intento.get("preguntas", []):
        publicas.append(
            {
                "n": preg["n"],
                "tipo": preg["tipo"],
                "unidad": preg.get("unidad", ""),
                "enunciado": "",
                "opciones": preg.get("opciones"),
            }
        )
    return publicas, None


def _leer_json_lista(ruta: Path, nombre: str) -> tuple[list | None, str | None]:
    if not ruta.is_file():
        return None, f"No encuentro {nombre} en esa carpeta."
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return None, f"{nombre} no es JSON válido (línea {exc.lineno})."
    except OSError:
        return None, f"No se puede leer {nombre}."
    if not isinstance(datos, list):
        return None, f"{nombre} tiene que ser una lista."
    return datos, None


def leer_respuestas(carpeta: Path) -> tuple[dict | None, str | None]:
    return _leer_json(Path(carpeta) / "respuestas.json", "respuestas.json")


def guardar_respuestas(carpeta: Path, hoja: dict) -> None:
    limpia = {str(k): "" if v is None else str(v) for k, v in hoja.items()}
    (Path(carpeta) / "respuestas.json").write_text(
        json.dumps(limpia, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def sortear(semilla: int | None = None, avisar: bool = True) -> Path:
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

    objetivos = [p for p in planos if p["tipo"] != "corta"]
    cortas = [str(p["n"]) for p in planos if p["tipo"] == "corta"]
    maximo = len(objetivos) * 0.5

    marca = datetime.now().strftime("%Y%m%d-%H%M%S")
    carpeta = INTENTOS / f"intento-{marca}-s{semilla}"
    carpeta.mkdir(parents=True, exist_ok=True)

    lineas = [
        "# Examen de práctica LMSGI",
        "",
        f"Semilla: {semilla}",
        f"Esta práctica tiene 20 ítems. El programa puntúa {len(objetivos)} tests o cálculos.",
        f"Cada uno vale 0,5. Máximo ahora: {maximo:.1f}.",
        f"Las cortas ({', '.join(cortas)}) no entran en esta nota: las revisa el profesor.",
        "En el examen de clase las cortas sí suman, y el total puede llegar a 10.",
        "Test: acierto +0,5, fallo −0,125, blanco 0. La nota del test puede quedar negativa.",
        "Pesos del sorteo: UD02 14 ítems, UD01 4, UD03 2. Esos pesos no cambian.",
        "",
        "Escribe las respuestas solo en respuestas.json.",
        "En un test, pon solo la letra: a, b, c o d, entre comillas. Sin paréntesis.",
        "Si marcas dos letras, cuenta como fallo.",
        "En el cálculo de caja, pon solo el número. Lo escrito en este enunciado no se corrige.",
        "No edites intento.json.",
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
            lineas.append("Respuesta de una línea: solo el número.")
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
    publicas = []
    for p in planos:
        publicas.append(
            {
                "n": p["n"],
                "tipo": p["tipo"],
                "unidad": p["unidad"],
                "enunciado": p["enunciado"],
                "opciones": p.get("opciones"),
                "caso": p.get("caso", ""),
                "codigo": p.get("codigo", ""),
            }
        )
    (carpeta / "preguntas.json").write_text(
        json.dumps(publicas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    if avisar:
        print(f"Intento creado en {carpeta}")
        print("Lee enunciado.md. Rellena solo respuestas.json. No toques intento.json.")
        print("Cuando acabes, ejecuta esta orden (copia la ruta tal cual):")
        print(f"  python3 repaso.py corregir {carpeta}")
    return carpeta


def _texto_marcado(preg: dict, bruto: str) -> str:
    bruto = (bruto or "").strip()
    opciones = preg.get("opciones") or {}
    letras = letras_marcadas(bruto)
    if preg["tipo"] == "test":
        if len(letras) == 1 and letras[0] in opciones:
            return opciones[letras[0]]
        if bruto.lower() in opciones:
            return opciones[bruto.lower()]
    return bruto


def _leer_json(ruta: Path, nombre: str) -> tuple[dict | None, str | None]:
    if not ruta.is_file():
        return None, f"No encuentro {nombre} en esa carpeta."
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return None, (
            f"{nombre} no es JSON válido (línea {exc.lineno}). "
            'Revisa comas y comillas. Ejemplo: "1": "b". '
            "No dejes una coma detrás del último dato."
        )
    except OSError:
        return None, f"No se puede leer {nombre}."
    if not isinstance(datos, dict):
        return None, f"{nombre} tiene que ser un objeto JSON con las respuestas."
    return datos, None


def corregir_detalle(carpeta: Path | None) -> tuple[dict | None, str | None]:
    """Corrige la parte objetiva. No incluye la opción correcta."""
    aviso_ultimo = False
    if carpeta is None or str(carpeta).strip() in {"", "."}:
        ultimo = ultimo_intento()
        if ultimo is None:
            return None, "No hay ningún intento. Primero crea un examen de práctica."
        carpeta = ultimo
        aviso_ultimo = True
    carpeta = Path(carpeta)
    if not carpeta.is_dir():
        candidato = INTENTOS / str(carpeta)
        if candidato.is_dir():
            carpeta = candidato
        else:
            return None, (
                "No encuentro esa carpeta. Mira intentos/ y copia el nombre que imprimió el examen. "
                "Ejemplo: intentos/intento-AAAAMMDD-HHMMSS-sN"
            )
    intento, err = _leer_json(carpeta / "intento.json", "intento.json")
    if err:
        return None, err + " No edites intento.json. Si se rompió, crea otro examen."
    hoja, err = _leer_json(carpeta / "respuestas.json", "respuestas.json")
    if err:
        return None, err
    aciertos = fallos = blancos = 0
    cortas = []
    objetivos = 0
    lineas = []
    for preg in intento["preguntas"]:
        n = str(preg["n"])
        bruto = str(hoja.get(n, "")).strip()
        if preg["tipo"] == "corta":
            estado = "corta_blanco" if not bruto else "corta_entregada"
            lineas.append({"n": n, "estado": estado})
            cortas.append(n)
            continue
        objetivos += 1
        if not bruto:
            lineas.append({"n": n, "estado": "blanco"})
            blancos += 1
            continue
        if preg["tipo"] == "test" and len(letras_marcadas(bruto)) > 1:
            lineas.append({"n": n, "estado": "doble"})
            fallos += 1
            continue
        texto = _texto_marcado(preg, bruto)
        if coincide(preg["id"], texto):
            lineas.append({"n": n, "estado": "acierto"})
            aciertos += 1
        else:
            lineas.append({"n": n, "estado": "fallo"})
            fallos += 1
    nota_test = aciertos * 0.5 - fallos * 0.125
    maximo = objetivos * 0.5
    informe = {
        "carpeta": str(carpeta),
        "ultimo": aviso_ultimo,
        "aciertos": aciertos,
        "fallos": fallos,
        "blancos": blancos,
        "objetivos": objetivos,
        "maximo_test": maximo,
        "nota_test": nota_test,
        "cortas_pendientes": cortas,
        "lineas": lineas,
    }
    (carpeta / "correccion.json").write_text(
        json.dumps(
            {
                "aciertos": aciertos,
                "fallos": fallos,
                "blancos": blancos,
                "objetivos": objetivos,
                "maximo_test": maximo,
                "nota_test": nota_test,
                "cortas_pendientes": cortas,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return informe, None


def corregir(carpeta: Path | None) -> int:
    if carpeta is None or str(carpeta).strip() in {"", "."}:
        ultimo = ultimo_intento()
        if ultimo is None:
            print("No hay ningún intento. Primero ejecuta: python3 repaso.py examen")
            return 1
        print(f"Corrijo el último intento: {ultimo}")
        carpeta = ultimo
    else:
        carpeta = Path(carpeta)
        if not carpeta.is_dir():
            candidato = INTENTOS / str(carpeta)
            if candidato.is_dir():
                carpeta = candidato
    informe, err = corregir_detalle(carpeta)
    if err or informe is None:
        # Mensajes de la consola sencilla, iguales que antes cuando se puede.
        if carpeta is not None and not Path(carpeta).is_dir() and not (INTENTOS / str(carpeta)).is_dir():
            print("No encuentro esa carpeta. Mira intentos/ y copia el nombre que imprimió examen.")
            print("Ejemplo: python3 repaso.py corregir intentos/intento-AAAAMMDD-HHMMSS-sN")
            return 1
        if err and "intento.json" in err:
            print(err.split(" No edites")[0])
            print("No edites intento.json. Si se rompió, sortea otro examen.")
            return 1
        print(err or "No se ha podido corregir.")
        return 1
    carpeta = Path(informe["carpeta"])
    print(f"Corrección objetiva de {carpeta}")
    print("No se muestra la opción correcta ni la justificación.")
    print("Solo se lee respuestas.json. Lo escrito en enunciado.md no cuenta.")
    for linea in informe["lineas"]:
        n = linea["n"]
        estado = linea["estado"]
        if estado == "corta_blanco":
            print(f"  {n}: corta en blanco — pendiente de revisión")
        elif estado == "corta_entregada":
            print(f"  {n}: corta entregada — pendiente de revisión")
        elif estado == "blanco":
            print(f"  {n}: blanco")
        elif estado == "doble":
            print(f"  {n}: fallo (había dos marcas; escribe solo una letra)")
        elif estado == "acierto":
            print(f"  {n}: acierto")
        else:
            print(f"  {n}: fallo")
    print()
    print(
        f"Test objetivo: {informe['aciertos']} aciertos, {informe['fallos']} fallos, "
        f"{informe['blancos']} en blanco."
    )
    print(
        f"Ítems que puntúa ahora el programa: {informe['objetivos']}. "
        f"Máximo de esta nota: {informe['maximo_test']:.1f}."
    )
    print(
        f"Nota del test (sin las cortas): {informe['nota_test']:.3f} sobre {informe['maximo_test']:.1f}."
    )
    print("Esta cifra no es la nota sobre 10 del examen de clase.")
    if informe["nota_test"] < 0:
        print("La nota es negativa porque cada fallo resta 0,125.")
    cortas = informe["cortas_pendientes"]
    print(f"Cortas para el profesor: {', '.join(cortas) if cortas else 'ninguna'}")
    return 0
