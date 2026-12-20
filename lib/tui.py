"""Terminal con color: menús cortos, un paso visible, tono calmado."""

from __future__ import annotations

import os
import shutil
import sys
import textwrap

from lib.abrir import abrir_ruta
from lib.avance import (
    UNIDADES,
    barra,
    ejercicios_de,
    estado_unidad,
    etiqueta_estado,
    resumen,
    siguiente_paso,
)
from lib.catalogo import FICHEROS, TITULOS, normalizar_codigo
from lib.colores import Tinta, soporta_color
from lib.correr import comprobar, encargo
from lib.examen import (
    corregir_detalle,
    guardar_respuestas,
    leer_respuestas,
    listar_intentos,
    preguntas_publicas,
    sortear,
)
from lib.mensajes import (
    APP,
    AYUDA,
    AYUDA_INTERFAZ,
    AYUDA_TERMINAL,
    BIENVENIDA,
    BOTON_INTERFAZ,
    BOTON_TERMINAL,
    LEMA,
    bloques_resultado,
    frase_siguiente,
    linea_avance,
    nombre_unidad,
    tarea_visible,
)
from lib.rutas import RAIZ
from lib.tests import evaluar, preguntas_de


class Terminal:
    def __init__(self, color: bool | None = None) -> None:
        self.tinta = Tinta(soporta_color(color))
        self.ancho = max(52, min(72, shutil.get_terminal_size((68, 24)).columns))

    def limpiar(self) -> None:
        if not sys.stdout.isatty():
            print()
            return
        term = (os.environ.get("TERM") or "").lower()
        puede_limpiar = self.tinta.activo or (
            sys.platform == "win32" and sys.stdout.isatty()
        ) or term not in {"", "dumb"}
        if puede_limpiar:
            if sys.platform == "win32":
                from lib.colores import _windows_vt

                _windows_vt()
            print("\033[2J\033[H", end="")
        else:
            print("\n" * 2)

    def preguntar(self, mensaje: str) -> str:
        try:
            return input(mensaje).strip()
        except EOFError:
            print()
            print(self.tinta.suave("Hasta luego."))
            raise
        except KeyboardInterrupt:
            print()
            print(self.tinta.suave("Hasta luego."))
            raise

    def envolver(self, texto: str, sangria: str = "") -> str:
        cuerpo = textwrap.fill(
            texto,
            width=self.ancho,
            initial_indent=sangria,
            subsequent_indent=sangria,
        )
        return cuerpo

    def cabecera(self, titulo: str, frase: str = "") -> None:
        print()
        print(self.tinta.titulo(APP))
        print(self.tinta.suave(LEMA))
        print()
        print(self.tinta.fuerte(titulo))
        if frase:
            print(self.envolver(frase))
        print()
        print(self.tinta.suave(linea_avance()))
        r = resumen()
        print(self.tinta.acento(barra(r["ejercicios_listos"], r["ejercicios_total"])))
        print()

    def opcion(self, clave: str, texto: str, principal: bool = False) -> None:
        marca = self.tinta.acento(f"  {clave}")
        cuerpo = self.tinta.fuerte(texto) if principal else texto
        print(f"{marca}   {cuerpo}")

    def pausa(self, mensaje: str = "Intro para seguir. ") -> None:
        self.preguntar(self.tinta.suave(mensaje))


def portada(color: bool | None = None) -> str | None:
    """Primera pantalla si no hay ventana. Solo terminal o interfaz."""
    ui = Terminal(color)
    ui.limpiar()
    print()
    print(ui.tinta.titulo(APP))
    print(ui.tinta.suave(LEMA))
    print()
    print(ui.envolver(BIENVENIDA))
    print()
    print(ui.tinta.suave("Elige cómo quieres practicar."))
    print()
    ui.opcion("1", BOTON_TERMINAL, principal=True)
    print(ui.tinta.suave(f"      {AYUDA_TERMINAL}"))
    print()
    ui.opcion("2", BOTON_INTERFAZ)
    print(ui.tinta.suave(f"      {AYUDA_INTERFAZ}"))
    print()
    ui.opcion("0", "Salir")
    print()
    while True:
        try:
            op = ui.preguntar("  ")
        except (EOFError, KeyboardInterrupt):
            return None
        if op == "1":
            return "tui"
        if op == "2":
            return "gui"
        if op in {"0", "q", "salir"}:
            return None
        print(ui.tinta.suave("  Escribe 1 para la terminal, o 2 para la interfaz."))


def arrancar(color: bool | None = None) -> None:
    ui = Terminal(color)
    try:
        _inicio(ui)
    except (EOFError, KeyboardInterrupt):
        return


def _inicio(ui: Terminal) -> None:
    while True:
        paso = siguiente_paso()
        ui.limpiar()
        ui.cabecera("Por dónde seguir", BIENVENIDA)
        print(ui.tinta.acento(frase_siguiente(paso)))
        if paso["tipo"] == "ejercicio":
            datos = encargo(paso["codigo"])
            if datos["ficheros"]:
                print(ui.tinta.suave(f"Abre {datos['ficheros'][0]}"))
        print()
        ui.opcion("1", "Continuar", principal=True)
        ui.opcion("2", "Elegir una unidad")
        ui.opcion("3", "Ver el mapa")
        ui.opcion("4", "Examen de práctica")
        ui.opcion("5", "Cómo se usa")
        ui.opcion("0", "Salir")
        print()
        op = ui.preguntar("  ")
        if op in {"", "1"}:
            _seguir_paso(ui, paso)
        elif op == "2":
            _elegir_unidad(ui)
        elif op == "3":
            _mapa(ui)
        elif op == "4":
            _examen(ui)
        elif op == "5":
            _ayuda(ui)
        elif op in {"0", "q", "salir"}:
            print()
            print(ui.tinta.suave("Hasta luego. Lo hecho se queda guardado."))
            return
        else:
            codigo = normalizar_codigo(op)
            if codigo in TITULOS:
                _ejercicio(ui, codigo)
            else:
                print(ui.tinta.suave("  Escribe el número de la lista."))
                ui.pausa()


def _seguir_paso(ui: Terminal, paso: dict) -> None:
    if paso["tipo"] == "ejercicio":
        _ejercicio(ui, paso["codigo"])
    elif paso["tipo"] == "test":
        _test(ui, paso["unidad"])
    elif paso["tipo"] == "examen":
        _examen(ui)
    else:
        ui.limpiar()
        ui.cabecera("Recorrido visto", "Puedes repetir un ejercicio, un test o un examen.")
        ui.pausa()


def _elegir_unidad(ui: Terminal) -> None:
    while True:
        ui.limpiar()
        ui.cabecera("Unidades", "Elige una. Dentro verás el orden de esa unidad.")
        for i, unidad in enumerate(("ud01", "ud02", "ud03"), 1):
            info = UNIDADES[unidad]
            est = estado_unidad(unidad)
            ui.opcion(
                str(i),
                f"{info['nombre']}  {info['titulo']}   {est['listos']}/{est['total']}   {info['peso']}",
            )
            print(ui.tinta.suave(f"      {info['frase']}"))
        ui.opcion("0", "Volver")
        print()
        op = ui.preguntar("  ")
        if op in {"0", ""}:
            return
        mapa = {"1": "ud01", "2": "ud02", "3": "ud03"}
        if op in mapa:
            _unidad(ui, mapa[op])
        else:
            print(ui.tinta.suave("  Elige 1, 2, 3 o 0."))
            ui.pausa()


def _unidad(ui: Terminal, unidad: str) -> None:
    while True:
        info = UNIDADES[unidad]
        est = estado_unidad(unidad)
        ui.limpiar()
        ui.cabecera(
            nombre_unidad(unidad),
            f"{info['frase']}  Peso {info['peso']}.",
        )
        print(
            ui.tinta.suave(
                f"Guiados {est['guiados_ok']}/{est['guiados_total']} (mínimo {est['guiados_min']})"
                f"   ·   Prácticas {est['practicas_ok']}/{est['practicas_total']} (mínimo {est['practicas_min']})"
            )
        )
        print()
        pasos = ejercicios_de(unidad)
        for i, codigo in enumerate(pasos, 1):
            marca = etiqueta_estado(codigo)
            titulo = TITULOS[codigo]
            if marca == "hecho":
                print(f"  {ui.tinta.hecho('·')}  {i:2}  {ui.tinta.suave(titulo)}")
            else:
                print(f"  {ui.tinta.espera('·')}  {i:2}  {titulo}")
        test_marca = etiqueta_estado(f"test-{unidad}")
        n_test = len(pasos) + 1
        texto_test = f"Test de {info['nombre']}"
        if test_marca == "hecho":
            print(f"  {ui.tinta.hecho('·')}  {n_test:2}  {ui.tinta.suave(texto_test)}")
        else:
            print(f"  {ui.tinta.espera('·')}  {n_test:2}  {texto_test}")
        print()
        ui.opcion("0", "Volver")
        print()
        print(ui.tinta.suave("Escribe el número del ejercicio, o el del test."))
        op = ui.preguntar("  ")
        if op in {"0", ""}:
            return
        if op.isdigit() and 1 <= int(op) <= len(pasos):
            _ejercicio(ui, pasos[int(op) - 1])
        elif op.isdigit() and int(op) == n_test:
            _test(ui, unidad)
        else:
            codigo = normalizar_codigo(op)
            if codigo in pasos:
                _ejercicio(ui, codigo)
            else:
                print(ui.tinta.suave("  No reconozco ese paso."))
                ui.pausa()


def _mapa(ui: Terminal) -> None:
    ui.limpiar()
    ui.cabecera("Mapa del recorrido", "Este es el orden de estudio.")
    n = 1
    for unidad in ("ud01", "ud02", "ud03"):
        print(ui.tinta.fuerte(nombre_unidad(unidad)))
        for codigo in ejercicios_de(unidad):
            marca = "hecho" if etiqueta_estado(codigo) == "hecho" else "pendiente"
            tono = ui.tinta.hecho if marca == "hecho" else ui.tinta.suave
            print(tono(f"  {n:2}. {TITULOS[codigo]}"))
            n += 1
        marca = etiqueta_estado(f"test-{unidad}")
        tono = ui.tinta.hecho if marca == "hecho" else ui.tinta.suave
        print(tono(f"  {n:2}. Test de {UNIDADES[unidad]['nombre']}"))
        n += 1
        print()
    print(ui.tinta.suave(f"  {n:2}. Examen de práctica"))
    print()
    ui.pausa("Intro para volver. ")


def _ayuda(ui: Terminal) -> None:
    ui.limpiar()
    ui.cabecera("Cómo se usa", "Tres gestos. El resto lo indica la pantalla.")
    for linea in AYUDA:
        print(ui.envolver(linea))
        print()
    ui.pausa("Intro para volver. ")


def _ejercicio(ui: Terminal, codigo: str) -> None:
    datos = encargo(codigo)
    while True:
        ui.limpiar()
        ui.cabecera(datos["titulo"], "Abre el fichero, complétalo y vuelve a comprobar.")
        print(ui.tinta.suave(datos["codigo"]))
        print()
        print(ui.tinta.fuerte("Abre y edita"))
        for rel in datos["ficheros"]:
            print(f"  {rel}")
        tarea = tarea_visible(datos["tarea"])
        if tarea:
            print()
            print(ui.tinta.fuerte("Qué se pide"))
            print(ui.envolver(tarea, "  "))
        if len(datos["ficheros"]) > 1:
            print()
            print(ui.envolver("Si hay más de un fichero, completa todos los que pide el comentario."))
        print()
        ui.opcion("1", "Ya lo he guardado. Comprobar", principal=True)
        ui.opcion("2", "Intentar abrir el primer fichero")
        ui.opcion("0", "Volver")
        print()
        op = ui.preguntar("  ")
        if op in {"0", "q"}:
            return
        if op == "2":
            if datos["ficheros"]:
                err = abrir_ruta(RAIZ / datos["ficheros"][0])
                if err:
                    print(ui.tinta.espera(err))
                    ui.pausa()
            continue
        if op in {"", "1"}:
            resultado = comprobar(codigo, mostrar=False, silencio=True)
            _resultado(ui, resultado)
            return
        print(ui.tinta.suave("  Escribe 1, 2 o 0."))
        ui.pausa()


def _resultado(ui: Terminal, resultado) -> None:
    ui.limpiar()
    ui.cabecera(TITULOS.get(resultado.codigo, resultado.codigo), "")
    for tono, texto in bloques_resultado(resultado):
        if tono == "cierre":
            print(ui.tinta.fuerte(texto))
            print()
        elif tono == "titulo":
            print(ui.tinta.acento(texto))
        elif tono == "hecho":
            print(ui.tinta.hecho(f"  {texto}"))
        elif tono == "espera":
            print(ui.tinta.espera(f"  {texto}"))
        else:
            print(ui.tinta.suave(f"    {texto}"))
    print()
    print(ui.tinta.acento(frase_siguiente()))
    print()
    ui.opcion("1", "Seguir con lo siguiente", principal=True)
    ui.opcion("2", "Volver a este ejercicio")
    ui.opcion("0", "Inicio")
    print()
    op = ui.preguntar("  ")
    if op == "2":
        _ejercicio(ui, resultado.codigo)
    elif op in {"", "1"}:
        _seguir_paso(ui, siguiente_paso())


def _test(ui: Terminal, unidad: str) -> None:
    preguntas = preguntas_de(unidad)
    if not preguntas:
        ui.limpiar()
        ui.cabecera("Test", "No hay test para esa unidad.")
        ui.pausa()
        return
    ui.limpiar()
    info = UNIDADES[unidad]
    ui.cabecera(
        f"Test de {info['nombre']}",
        "Una pregunta cada vez. No se muestra la respuesta correcta. 0 sale sin guardar.",
    )
    ui.pausa("Intro para empezar. ")
    hoja: dict[str, str] = {}
    total = len(preguntas)
    for i, item in enumerate(preguntas, 1):
        ui.limpiar()
        ui.cabecera(f"Pregunta {i} de {total}", item["enunciado"])
        if item.get("linea"):
            print(ui.tinta.suave("Escribe la respuesta. 0 sale."))
            bruto = ui.preguntar("  ")
            if bruto in {"0", "q", "salir"}:
                print(ui.tinta.suave("Sales del test. Este intento no cuenta."))
                ui.pausa()
                return
            hoja[item["id"]] = bruto
            continue
        for letra, texto in item["opciones"].items():
            ui.opcion(letra, texto)
        print()
        print(ui.tinta.suave("Escribe la letra, no el número. 0 sale."))
        while True:
            bruto = ui.preguntar("  ").lower()
            if bruto in {"0", "q", "salir"}:
                print(ui.tinta.suave("Sales del test. Este intento no cuenta."))
                ui.pausa()
                return
            if bruto in {"1", "2", "3", "4"}:
                print(ui.tinta.espera("  Escribe a, b, c o d."))
                continue
            hoja[item["id"]] = bruto
            break
    informe = evaluar(unidad, hoja, guardar_nota=True)
    assert informe is not None
    ui.limpiar()
    ui.cabecera(f"Resultado del test de {info['nombre']}", "No se muestra la opción correcta.")
    print(ui.tinta.fuerte(f"{informe['aciertos']} de {informe['total']}"))
    print(ui.tinta.suave(f"Mínimo de este bloque: {informe['minimo']} de {informe['maximo']}."))
    print()
    if informe["alcanzado"]:
        print(ui.tinta.hecho("Has llegado al mínimo. Puedes seguir."))
    else:
        print(ui.tinta.espera("Aún no llegas al mínimo. Puedes repetir el test cuando quieras."))
    print()
    for fila in informe["detalle"]:
        if fila["estado"] == "acierto":
            print(ui.tinta.hecho(f"  {fila['id']}  bien"))
        elif fila["estado"] == "blanco":
            print(ui.tinta.suave(f"  {fila['id']}  en blanco"))
        else:
            print(ui.tinta.espera(f"  {fila['id']}  revisar"))
    print()
    print(ui.tinta.acento(frase_siguiente()))
    print()
    ui.pausa("Intro para volver al inicio. ")


def _examen(ui: Terminal) -> None:
    while True:
        ui.limpiar()
        ui.cabecera(
            "Examen de práctica",
            "Va al final. El programa puntúa solo tests y el cálculo. Las cortas las mira el profesor.",
        )
        ui.opcion("1", "Crear un examen", principal=True)
        ui.opcion("2", "Responder el último")
        ui.opcion("3", "Ver el resultado")
        ui.opcion("0", "Volver")
        print()
        op = ui.preguntar("  ")
        if op in {"0", ""}:
            return
        if op == "1":
            carpeta = sortear(None, avisar=False)
            ui.limpiar()
            ui.cabecera("Examen creado", "Puedes responder aquí o en respuestas.json.")
            print(ui.tinta.suave(str(carpeta.name)))
            print()
            ui.opcion("1", "Responder ahora", principal=True)
            ui.opcion("0", "Más tarde")
            print()
            if ui.preguntar("  ") in {"", "1"}:
                _responder_examen(ui, carpeta)
        elif op == "2":
            intentos = listar_intentos()
            if not intentos:
                print(ui.tinta.espera("Todavía no hay examen. Crea uno primero."))
                ui.pausa()
                continue
            _responder_examen(ui, intentos[-1])
        elif op == "3":
            _corregir_examen(ui)
        else:
            print(ui.tinta.suave("  Escribe 1, 2, 3 o 0."))
            ui.pausa()


def _responder_examen(ui: Terminal, carpeta) -> None:
    preguntas, err = preguntas_publicas(carpeta)
    if err or not preguntas:
        ui.limpiar()
        ui.cabecera("Examen", err or "No se pueden leer las preguntas.")
        ui.pausa()
        return
    hoja, err_hoja = leer_respuestas(carpeta)
    if err_hoja or hoja is None:
        hoja = {str(p["n"]): "" for p in preguntas}
    total = len(preguntas)
    i = 0
    caso_visto = ""
    while 0 <= i < total:
        preg = preguntas[i]
        ui.limpiar()
        ui.cabecera(f"Pregunta {preg['n']} de {total}", "")
        caso = preg.get("caso") or ""
        if caso and caso != caso_visto:
            print(ui.envolver(caso))
            if preg.get("codigo"):
                print()
                print(ui.tinta.suave(preg["codigo"]))
            print()
            caso_visto = caso
        print(ui.envolver(preg.get("enunciado") or "Lee el enunciado de esta pregunta."))
        print()
        actual = str(hoja.get(str(preg["n"]), "") or "")
        if actual:
            print(ui.tinta.suave(f"Ahora tienes: {actual}"))
            print()
        if preg.get("tipo") == "corta":
            print(ui.tinta.suave("Respuesta corta. El profesor la revisa. Intro deja lo que hay."))
            bruto = ui.preguntar("  ")
            if bruto:
                hoja[str(preg["n"])] = bruto
        elif preg.get("opciones"):
            for letra, texto in preg["opciones"].items():
                ui.opcion(letra, texto)
            print()
            print(ui.tinta.suave("Letra a, b, c o d. Intro deja lo que hay. s salta. 0 guarda y sale."))
            bruto = ui.preguntar("  ").lower()
            if bruto in {"0", "q"}:
                break
            if bruto == "s":
                i += 1
                continue
            if bruto in {"1", "2", "3", "4"}:
                print(ui.tinta.espera("  Escribe la letra, no el número."))
                ui.pausa()
                continue
            if bruto:
                hoja[str(preg["n"])] = bruto
        else:
            print(ui.tinta.suave("Solo el número. Intro deja lo que hay."))
            bruto = ui.preguntar("  ")
            if bruto:
                hoja[str(preg["n"])] = bruto
        i += 1
    guardar_respuestas(carpeta, hoja)
    ui.limpiar()
    ui.cabecera("Respuestas guardadas", "Cuando quieras, mira el resultado. No se muestra la opción correcta.")
    ui.opcion("1", "Ver el resultado", principal=True)
    ui.opcion("0", "Más tarde")
    print()
    if ui.preguntar("  ") in {"", "1"}:
        _corregir_examen(ui, carpeta)


def _corregir_examen(ui: Terminal, carpeta=None) -> None:
    informe, err = corregir_detalle(carpeta)
    ui.limpiar()
    if err or informe is None:
        ui.cabecera("Resultado", err or "No se ha podido corregir.")
        ui.pausa()
        return
    ui.cabecera("Resultado del examen", "Solo la parte objetiva. Las cortas quedan para el profesor.")
    print(
        ui.tinta.fuerte(
            f"{informe['nota_test']:.3f} sobre {informe['maximo_test']:.1f}"
        )
    )
    print()
    print(
        ui.envolver(
            f"{informe['aciertos']} bien, {informe['fallos']} a revisar, {informe['blancos']} en blanco."
        )
    )
    print(ui.envolver("Esta cifra no es la nota sobre 10 del examen de clase."))
    if informe["nota_test"] < 0:
        print(ui.envolver("La nota es negativa porque cada fallo resta 0,125."))
    cortas = informe["cortas_pendientes"]
    print(ui.tinta.suave(f"Cortas para el profesor: {', '.join(cortas) if cortas else 'ninguna'}"))
    print()
    for linea in informe["lineas"]:
        estado = linea["estado"]
        n = linea["n"]
        if estado == "acierto":
            print(ui.tinta.hecho(f"  {n}  bien"))
        elif estado == "blanco":
            print(ui.tinta.suave(f"  {n}  en blanco"))
        elif estado.startswith("corta"):
            print(ui.tinta.suave(f"  {n}  corta, la mira el profesor"))
        elif estado == "doble":
            print(ui.tinta.espera(f"  {n}  había dos marcas"))
        else:
            print(ui.tinta.espera(f"  {n}  revisar"))
    print()
    ui.pausa("Intro para volver. ")
