"""Ventana de práctica. Tkinter de la biblioteca estándar, sin paquetes extra."""

from __future__ import annotations

import tkinter as tk
from tkinter import font as tkfont

from lib.abrir import abrir_ruta
from lib.avance import (
    UNIDADES,
    ejercicios_de,
    estado_unidad,
    etiqueta_estado,
    resumen,
    siguiente_paso,
)
from lib.catalogo import TITULOS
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

# Paleta corta y cálida. Nada de gris de formulario.
PAPEL = "#f3efe6"
HOJA = "#fbf8f2"
TINTA = "#2c3338"
SUAVE = "#6f6a62"
LINEA = "#e4ddd0"
ACENTO = "#3d6b66"
ACENTO_SUAVE = "#e5efed"
HECHO = "#3f6b4e"
ESPERA = "#8a6a32"
BLANCO = "#fbf8f2"


def _familia() -> str:
    disponibles = set(tkfont.families())
    for nombre in (
        "Segoe UI",
        "Helvetica Neue",
        "Avenir Next",
        "Nunito Sans",
        "DejaVu Sans",
        "Noto Sans",
        "Liberation Sans",
        "Arial",
    ):
        if nombre in disponibles:
            return nombre
    return "TkDefaultFont"


class Tipografia:
    def __init__(self, raiz: tk.Misc) -> None:
        familia = _familia()
        self.marca = tkfont.Font(raiz, family=familia, size=22, weight="bold")
        self.titulo = tkfont.Font(raiz, family=familia, size=18, weight="bold")
        self.cuerpo = tkfont.Font(raiz, family=familia, size=12)
        self.suave = tkfont.Font(raiz, family=familia, size=11)
        self.boton = tkfont.Font(raiz, family=familia, size=12, weight="bold")
        self.pequena = tkfont.Font(raiz, family=familia, size=10)


def ventana_disponible() -> bool:
    try:
        prueba = tk.Tk()
        prueba.withdraw()
        prueba.destroy()
        return True
    except tk.TclError:
        return False


def elegir_inicio() -> str | None:
    """Primera pantalla: dos botones. Devuelve tui, gui o None."""
    raiz = tk.Tk()
    raiz.title(APP)
    raiz.configure(bg=PAPEL)
    raiz.minsize(640, 460)
    raiz.geometry("720x520")
    tipo = Tipografia(raiz)
    eleccion: dict[str, str | None] = {"modo": None}

    marco = tk.Frame(raiz, bg=PAPEL)
    marco.pack(fill="both", expand=True, padx=56, pady=48)

    tk.Label(marco, text=APP, bg=PAPEL, fg=ACENTO, font=tipo.marca, anchor="w").pack(fill="x")
    tk.Label(marco, text=LEMA, bg=PAPEL, fg=SUAVE, font=tipo.suave, anchor="w").pack(fill="x", pady=(4, 18))
    tk.Label(
        marco,
        text=BIENVENIDA,
        bg=PAPEL,
        fg=TINTA,
        font=tipo.cuerpo,
        wraplength=560,
        justify="left",
        anchor="w",
    ).pack(fill="x", pady=(0, 28))

    def elegir(modo: str) -> None:
        eleccion["modo"] = modo
        raiz.destroy()

    def boton(texto: str, ayuda: str, modo: str, principal: bool) -> None:
        caja = tk.Frame(marco, bg=PAPEL)
        caja.pack(fill="x", pady=(0, 14))
        fondo = ACENTO if principal else HOJA
        letra = BLANCO if principal else TINTA
        b = tk.Button(
            caja,
            text=texto,
            command=lambda: elegir(modo),
            bg=fondo,
            fg=letra,
            activebackground=fondo,
            activeforeground=letra,
            font=tipo.boton,
            relief="flat",
            bd=0,
            padx=22,
            pady=14,
            cursor="hand2",
            anchor="w",
        )
        b.pack(fill="x")
        tk.Label(caja, text=ayuda, bg=PAPEL, fg=SUAVE, font=tipo.suave, anchor="w").pack(
            fill="x", pady=(6, 0)
        )

    boton(BOTON_TERMINAL, AYUDA_TERMINAL, "tui", True)
    boton(BOTON_INTERFAZ, AYUDA_INTERFAZ, "gui", False)

    tk.Label(
        marco,
        text="Puedes cambiar de modo cerrando y volviendo a abrir.",
        bg=PAPEL,
        fg=SUAVE,
        font=tipo.pequena,
        anchor="w",
    ).pack(fill="x", pady=(18, 0))

    raiz.protocol("WM_DELETE_WINDOW", raiz.destroy)
    raiz.mainloop()
    return eleccion["modo"]


class Aplicacion:
    def __init__(self) -> None:
        self.raiz = tk.Tk()
        self.raiz.title(APP)
        self.raiz.configure(bg=PAPEL)
        self.raiz.minsize(860, 600)
        self.raiz.geometry("980x680")
        self.tipo = Tipografia(self.raiz)
        self.unidad_vista = "ud01"
        self._armar()
        self.mostrar_inicio()

    def _armar(self) -> None:
        self.cabecera = tk.Frame(self.raiz, bg=PAPEL)
        self.cabecera.pack(fill="x", padx=28, pady=(22, 8))
        izquierda = tk.Frame(self.cabecera, bg=PAPEL)
        izquierda.pack(side="left", fill="x", expand=True)
        tk.Label(izquierda, text=APP, bg=PAPEL, fg=ACENTO, font=self.tipo.marca, anchor="w").pack(fill="x")
        self.avance_txt = tk.Label(izquierda, text="", bg=PAPEL, fg=SUAVE, font=self.tipo.suave, anchor="w")
        self.avance_txt.pack(fill="x", pady=(2, 0))

        self.cuerpo = tk.Frame(self.raiz, bg=PAPEL)
        self.cuerpo.pack(fill="both", expand=True, padx=28, pady=(8, 24))

        self.nav = tk.Frame(self.cuerpo, bg=PAPEL, width=188)
        self.nav.pack(side="left", fill="y", padx=(0, 18))
        self.nav.pack_propagate(False)
        self.hoja = tk.Frame(self.cuerpo, bg=HOJA, highlightbackground=LINEA, highlightthickness=1)
        self.hoja.pack(side="left", fill="both", expand=True)

        self._nav_boton("Inicio", self.mostrar_inicio)
        self._nav_boton("UD01  XML", lambda: self.mostrar_unidad("ud01"))
        self._nav_boton("UD02  HTML y CSS", lambda: self.mostrar_unidad("ud02"))
        self._nav_boton("UD03  Sindicación", lambda: self.mostrar_unidad("ud03"))
        self._nav_boton("Examen", self.mostrar_examen)
        self._nav_boton("Cómo se usa", self.mostrar_ayuda)

    def _nav_boton(self, texto: str, comando) -> None:
        b = tk.Button(
            self.nav,
            text=texto,
            command=comando,
            bg=PAPEL,
            fg=TINTA,
            activebackground=ACENTO_SUAVE,
            activeforeground=TINTA,
            font=self.tipo.suave,
            relief="flat",
            bd=0,
            anchor="w",
            padx=10,
            pady=8,
            cursor="hand2",
        )
        b.pack(fill="x", pady=2)

    def _limpiar_hoja(self) -> tk.Frame:
        for hijo in self.hoja.winfo_children():
            hijo.destroy()
        r = resumen()
        self.avance_txt.configure(text=linea_avance())
        interior = tk.Frame(self.hoja, bg=HOJA)
        interior.pack(fill="both", expand=True, padx=32, pady=28)
        self._barra(interior, r["ejercicios_listos"], r["ejercicios_total"])
        return interior

    def _barra(self, padre: tk.Frame, hechos: int, total: int) -> None:
        lienzo = tk.Canvas(padre, height=8, bg=HOJA, highlightthickness=0, bd=0)
        lienzo.pack(fill="x", pady=(0, 18))

        def pintar(_evento=None) -> None:
            lienzo.delete("all")
            ancho = max(lienzo.winfo_width(), 40)
            lienzo.create_rectangle(0, 1, ancho, 7, fill=LINEA, outline="")
            if total:
                lleno = int(ancho * hechos / total)
                if lleno:
                    lienzo.create_rectangle(0, 1, lleno, 7, fill=ACENTO, outline="")

        lienzo.bind("<Configure>", pintar)

    def _titulo(self, padre: tk.Frame, texto: str) -> None:
        tk.Label(padre, text=texto, bg=HOJA, fg=TINTA, font=self.tipo.titulo, anchor="w").pack(fill="x")

    def _frase(self, padre: tk.Frame, texto: str, pady: tuple[int, int] = (8, 0)) -> None:
        tk.Label(
            padre,
            text=texto,
            bg=HOJA,
            fg=SUAVE,
            font=self.tipo.cuerpo,
            wraplength=640,
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=pady)

    def _primario(self, padre: tk.Frame, texto: str, comando) -> tk.Button:
        b = tk.Button(
            padre,
            text=texto,
            command=comando,
            bg=ACENTO,
            fg=BLANCO,
            activebackground="#345e5a",
            activeforeground=BLANCO,
            font=self.tipo.boton,
            relief="flat",
            bd=0,
            padx=18,
            pady=10,
            cursor="hand2",
        )
        b.pack(anchor="w", pady=(20, 8))
        return b

    def _secundario(self, padre: tk.Frame, texto: str, comando) -> None:
        tk.Button(
            padre,
            text=texto,
            command=comando,
            bg=HOJA,
            fg=ACENTO,
            activebackground=ACENTO_SUAVE,
            activeforeground=ACENTO,
            font=self.tipo.suave,
            relief="flat",
            bd=0,
            padx=0,
            pady=4,
            cursor="hand2",
            anchor="w",
        ).pack(anchor="w")

    def mostrar_inicio(self) -> None:
        hoja = self._limpiar_hoja()
        paso = siguiente_paso()
        self._titulo(hoja, "Por dónde seguir")
        self._frase(hoja, BIENVENIDA)
        tk.Label(
            hoja,
            text=frase_siguiente(paso),
            bg=HOJA,
            fg=ACENTO,
            font=self.tipo.cuerpo,
            wraplength=640,
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(18, 0))
        if paso["tipo"] == "ejercicio":
            datos = encargo(paso["codigo"])
            if datos["ficheros"]:
                self._frase(hoja, f"Abre {datos['ficheros'][0]}", (6, 0))
        self._primario(hoja, "Continuar", self._continuar)

    def _continuar(self) -> None:
        paso = siguiente_paso()
        if paso["tipo"] == "ejercicio":
            self.mostrar_ejercicio(paso["codigo"])
        elif paso["tipo"] == "test":
            self.mostrar_test(paso["unidad"])
        elif paso["tipo"] == "examen":
            self.mostrar_examen()
        else:
            self.mostrar_inicio()

    def mostrar_unidad(self, unidad: str) -> None:
        self.unidad_vista = unidad
        hoja = self._limpiar_hoja()
        info = UNIDADES[unidad]
        est = estado_unidad(unidad)
        self._titulo(hoja, nombre_unidad(unidad))
        self._frase(hoja, f"{info['frase']}  Peso {info['peso']}.")
        self._frase(
            hoja,
            (
                f"Guiados {est['guiados_ok']} de {est['guiados_total']}"
                f"   ·   Prácticas {est['practicas_ok']} de {est['practicas_total']}"
            ),
            (10, 12),
        )
        lista = tk.Frame(hoja, bg=HOJA)
        lista.pack(fill="both", expand=True)
        for codigo in ejercicios_de(unidad):
            self._fila_paso(lista, codigo, TITULOS[codigo], lambda c=codigo: self.mostrar_ejercicio(c))
        marca = etiqueta_estado(f"test-{unidad}")
        self._fila_paso(
            lista,
            f"test-{unidad}",
            f"Test de {info['nombre']}",
            lambda u=unidad: self.mostrar_test(u),
            marca=marca,
        )

    def _fila_paso(self, padre: tk.Frame, codigo: str, titulo: str, comando, marca: str | None = None) -> None:
        marca = marca or etiqueta_estado(codigo)
        color = HECHO if marca == "hecho" else (ESPERA if marca == "repasar" else TINTA)
        fila = tk.Frame(padre, bg=HOJA)
        fila.pack(fill="x", pady=3)
        tk.Label(fila, text="●", bg=HOJA, fg=color, font=self.tipo.pequena).pack(side="left", padx=(0, 8))
        tk.Button(
            fila,
            text=titulo,
            command=comando,
            bg=HOJA,
            fg=color,
            activebackground=ACENTO_SUAVE,
            activeforeground=TINTA,
            font=self.tipo.cuerpo,
            relief="flat",
            bd=0,
            anchor="w",
            cursor="hand2",
        ).pack(side="left", fill="x", expand=True)

    def mostrar_ejercicio(self, codigo: str) -> None:
        hoja = self._limpiar_hoja()
        datos = encargo(codigo)
        self._titulo(hoja, datos["titulo"])
        self._frase(hoja, "Abre el fichero, complétalo, guárdalo y pulsa Comprobar.")
        tk.Label(hoja, text="Abre y edita", bg=HOJA, fg=TINTA, font=self.tipo.boton, anchor="w").pack(
            fill="x", pady=(16, 4)
        )
        for rel in datos["ficheros"]:
            tk.Label(hoja, text=rel, bg=HOJA, fg=ACENTO, font=self.tipo.cuerpo, anchor="w").pack(fill="x")
        tarea = tarea_visible(datos["tarea"])
        if tarea:
            tk.Label(hoja, text="Qué se pide", bg=HOJA, fg=TINTA, font=self.tipo.boton, anchor="w").pack(
                fill="x", pady=(16, 4)
            )
            self._frase(hoja, tarea, (0, 0))
        if len(datos["ficheros"]) > 1:
            self._frase(hoja, "Si hay más de un fichero, completa todos los que pide el comentario.")
        self._aviso = tk.Label(hoja, text="", bg=HOJA, fg=ESPERA, font=self.tipo.suave, anchor="w")
        self._aviso.pack(fill="x", pady=(8, 0))
        self._primario(hoja, "Comprobar", lambda: self._comprobar(codigo))
        if datos["ficheros"]:
            self._secundario(hoja, "Abrir el primer fichero", lambda: self._abrir(datos["ficheros"][0]))
        self._secundario(hoja, "Volver", self.mostrar_inicio)

    def _abrir(self, rel: str) -> None:
        err = abrir_ruta(RAIZ / rel)
        if err and hasattr(self, "_aviso"):
            self._aviso.configure(text=err)

    def _comprobar(self, codigo: str) -> None:
        resultado = comprobar(codigo, mostrar=False, silencio=True)
        self.mostrar_resultado(resultado)

    def mostrar_resultado(self, resultado) -> None:
        hoja = self._limpiar_hoja()
        self._titulo(hoja, TITULOS.get(resultado.codigo, resultado.codigo))
        for tono, texto in bloques_resultado(resultado):
            if tono == "cierre":
                color = HECHO if resultado.aprobado else ESPERA
                tk.Label(
                    hoja,
                    text=texto,
                    bg=HOJA,
                    fg=color,
                    font=self.tipo.cuerpo,
                    wraplength=640,
                    justify="left",
                    anchor="w",
                ).pack(fill="x", pady=(12, 8))
            elif tono == "titulo":
                tk.Label(hoja, text=texto, bg=HOJA, fg=TINTA, font=self.tipo.boton, anchor="w").pack(
                    fill="x", pady=(12, 4)
                )
            elif tono == "hecho":
                tk.Label(hoja, text=texto, bg=HOJA, fg=HECHO, font=self.tipo.suave, anchor="w", wraplength=640, justify="left").pack(
                    fill="x"
                )
            elif tono == "espera":
                tk.Label(hoja, text=texto, bg=HOJA, fg=ESPERA, font=self.tipo.suave, anchor="w", wraplength=640, justify="left").pack(
                    fill="x", pady=(4, 0)
                )
            else:
                tk.Label(hoja, text=texto, bg=HOJA, fg=SUAVE, font=self.tipo.suave, anchor="w", wraplength=640, justify="left").pack(
                    fill="x"
                )
        tk.Label(
            hoja,
            text=frase_siguiente(),
            bg=HOJA,
            fg=ACENTO,
            font=self.tipo.cuerpo,
            wraplength=640,
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(16, 0))
        self._primario(hoja, "Seguir con lo siguiente", self._continuar)
        self._secundario(hoja, "Volver a este ejercicio", lambda: self.mostrar_ejercicio(resultado.codigo))

    def mostrar_test(self, unidad: str) -> None:
        preguntas = preguntas_de(unidad)
        hoja = self._limpiar_hoja()
        if not preguntas:
            self._titulo(hoja, "Test")
            self._frase(hoja, "No hay test para esa unidad.")
            return
        self._test_unidad = unidad
        self._test_preguntas = preguntas
        self._test_i = 0
        self._test_hoja: dict[str, str] = {}
        self._pintar_pregunta_test()

    def _pintar_pregunta_test(self) -> None:
        hoja = self._limpiar_hoja()
        preguntas = self._test_preguntas
        i = self._test_i
        item = preguntas[i]
        info = UNIDADES[self._test_unidad]
        self._titulo(hoja, f"Test de {info['nombre']}")
        self._frase(hoja, f"Pregunta {i + 1} de {len(preguntas)}. No se muestra la respuesta correcta.")
        self._frase(hoja, item["enunciado"], (14, 12))
        self._respuesta = tk.StringVar(value=self._test_hoja.get(item["id"], ""))
        if item.get("linea"):
            tk.Entry(
                hoja,
                textvariable=self._respuesta,
                font=self.tipo.cuerpo,
                bg=PAPEL,
                fg=TINTA,
                relief="flat",
                highlightthickness=1,
                highlightbackground=LINEA,
                highlightcolor=ACENTO,
            ).pack(fill="x", ipady=6)
        else:
            for letra, texto in item["opciones"].items():
                tk.Radiobutton(
                    hoja,
                    text=f"{letra})  {texto}",
                    variable=self._respuesta,
                    value=letra,
                    bg=HOJA,
                    fg=TINTA,
                    activebackground=HOJA,
                    selectcolor=HOJA,
                    font=self.tipo.cuerpo,
                    anchor="w",
                    justify="left",
                    wraplength=620,
                ).pack(fill="x", pady=3)
        self._aviso = tk.Label(hoja, text="", bg=HOJA, fg=ESPERA, font=self.tipo.suave, anchor="w")
        self._aviso.pack(fill="x", pady=(10, 0))
        etiqueta = "Ver el resultado" if i + 1 == len(preguntas) else "Siguiente"
        self._primario(hoja, etiqueta, self._siguiente_test)
        self._secundario(hoja, "Salir sin guardar", lambda: self.mostrar_unidad(self._test_unidad))

    def _siguiente_test(self) -> None:
        item = self._test_preguntas[self._test_i]
        bruto = (self._respuesta.get() or "").strip()
        if not item.get("linea") and bruto in {"1", "2", "3", "4"}:
            self._aviso.configure(text="Elige a, b, c o d.")
            return
        self._test_hoja[item["id"]] = bruto
        if self._test_i + 1 < len(self._test_preguntas):
            self._test_i += 1
            self._pintar_pregunta_test()
            return
        informe = evaluar(self._test_unidad, self._test_hoja, guardar_nota=True)
        self._mostrar_informe_test(informe)

    def _mostrar_informe_test(self, informe: dict | None) -> None:
        hoja = self._limpiar_hoja()
        if not informe:
            self._titulo(hoja, "Test")
            self._frase(hoja, "No se ha podido corregir.")
            return
        info = UNIDADES[informe["unidad"]]
        self._titulo(hoja, f"Resultado del test de {info['nombre']}")
        self._frase(hoja, "No se muestra la opción correcta.")
        color = HECHO if informe["alcanzado"] else ESPERA
        tk.Label(
            hoja,
            text=f"{informe['aciertos']} de {informe['total']}",
            bg=HOJA,
            fg=color,
            font=self.tipo.titulo,
            anchor="w",
        ).pack(fill="x", pady=(12, 4))
        self._frase(hoja, f"Mínimo de este bloque: {informe['minimo']} de {informe['maximo']}.")
        if informe["alcanzado"]:
            self._frase(hoja, "Has llegado al mínimo. Puedes seguir.")
        else:
            self._frase(hoja, "Aún no llegas al mínimo. Puedes repetir el test cuando quieras.")
        for fila in informe["detalle"]:
            if fila["estado"] == "acierto":
                texto, color = f"{fila['id']}   bien", HECHO
            elif fila["estado"] == "blanco":
                texto, color = f"{fila['id']}   en blanco", SUAVE
            else:
                texto, color = f"{fila['id']}   revisar", ESPERA
            tk.Label(hoja, text=texto, bg=HOJA, fg=color, font=self.tipo.suave, anchor="w").pack(fill="x")
        self._primario(hoja, "Volver al inicio", self.mostrar_inicio)
        self._secundario(hoja, "Repetir el test", lambda: self.mostrar_test(informe["unidad"]))

    def mostrar_examen(self) -> None:
        hoja = self._limpiar_hoja()
        self._titulo(hoja, "Examen de práctica")
        self._frase(
            hoja,
            "Va al final. El programa puntúa solo tests y el cálculo. Las cortas las mira el profesor. No se muestra la opción correcta.",
        )
        self._primario(hoja, "Crear un examen", self._crear_examen)
        intentos = listar_intentos()
        if intentos:
            self._secundario(hoja, "Responder el último", lambda: self._responder_examen(intentos[-1], 0))
            self._secundario(hoja, "Ver el resultado del último", lambda: self._ver_correccion(intentos[-1]))
        else:
            self._frase(hoja, "Todavía no hay ningún examen.", (8, 0))

    def _crear_examen(self) -> None:
        carpeta = sortear(None, avisar=False)
        self._responder_examen(carpeta, 0)

    def _responder_examen(self, carpeta, indice: int) -> None:
        preguntas, err = preguntas_publicas(carpeta)
        hoja_ui = self._limpiar_hoja()
        if err or not preguntas:
            self._titulo(hoja_ui, "Examen")
            self._frase(hoja_ui, err or "No se pueden leer las preguntas.")
            return
        respuestas, err_hoja = leer_respuestas(carpeta)
        if err_hoja or respuestas is None:
            respuestas = {str(p["n"]): "" for p in preguntas}
        self._ex_carpeta = carpeta
        self._ex_preguntas = preguntas
        self._ex_hoja = respuestas
        self._ex_i = max(0, min(indice, len(preguntas) - 1))
        self._pintar_pregunta_examen()

    def _pintar_pregunta_examen(self) -> None:
        hoja = self._limpiar_hoja()
        preg = self._ex_preguntas[self._ex_i]
        total = len(self._ex_preguntas)
        self._titulo(hoja, f"Pregunta {preg['n']} de {total}")
        caso = preg.get("caso") or ""
        if caso:
            self._frase(hoja, caso, (10, 6))
            if preg.get("codigo"):
                tk.Label(
                    hoja,
                    text=preg["codigo"],
                    bg=PAPEL,
                    fg=TINTA,
                    font=self.tipo.suave,
                    justify="left",
                    anchor="w",
                    wraplength=640,
                ).pack(fill="x", pady=(0, 8))
        self._frase(hoja, preg.get("enunciado") or "Lee el enunciado de esta pregunta.", (8, 10))
        actual = str(self._ex_hoja.get(str(preg["n"]), "") or "")
        self._respuesta = tk.StringVar(value=actual if preg.get("tipo") != "test" else actual)
        if preg.get("tipo") == "corta" or not preg.get("opciones"):
            tk.Entry(
                hoja,
                textvariable=self._respuesta,
                font=self.tipo.cuerpo,
                bg=PAPEL,
                fg=TINTA,
                relief="flat",
                highlightthickness=1,
                highlightbackground=LINEA,
                highlightcolor=ACENTO,
            ).pack(fill="x", ipady=6)
            if preg.get("tipo") == "corta":
                self._frase(hoja, "Respuesta corta. El profesor la revisa.", (8, 0))
            else:
                self._frase(hoja, "Escribe solo el número.", (8, 0))
        else:
            if actual and actual not in preg["opciones"]:
                self._respuesta.set("")
            for letra, texto in preg["opciones"].items():
                tk.Radiobutton(
                    hoja,
                    text=f"{letra})  {texto}",
                    variable=self._respuesta,
                    value=letra,
                    bg=HOJA,
                    fg=TINTA,
                    activebackground=HOJA,
                    selectcolor=HOJA,
                    font=self.tipo.cuerpo,
                    anchor="w",
                    wraplength=620,
                    justify="left",
                ).pack(fill="x", pady=3)
        self._aviso = tk.Label(hoja, text="", bg=HOJA, fg=ESPERA, font=self.tipo.suave, anchor="w")
        self._aviso.pack(fill="x", pady=(8, 0))
        ultimo = self._ex_i + 1 == total
        self._primario(hoja, "Guardar y ver el resultado" if ultimo else "Siguiente", self._siguiente_examen)
        if self._ex_i > 0:
            self._secundario(hoja, "Anterior", self._anterior_examen)
        self._secundario(hoja, "Guardar y salir", self._guardar_examen_y_salir)

    def _recoger_examen(self) -> bool:
        preg = self._ex_preguntas[self._ex_i]
        bruto = (self._respuesta.get() or "").strip()
        if preg.get("opciones") and bruto in {"1", "2", "3", "4"}:
            self._aviso.configure(text="Elige a, b, c o d.")
            return False
        self._ex_hoja[str(preg["n"])] = bruto
        guardar_respuestas(self._ex_carpeta, self._ex_hoja)
        return True

    def _siguiente_examen(self) -> None:
        if not self._recoger_examen():
            return
        if self._ex_i + 1 < len(self._ex_preguntas):
            self._ex_i += 1
            self._pintar_pregunta_examen()
            return
        self._ver_correccion(self._ex_carpeta)

    def _anterior_examen(self) -> None:
        if not self._recoger_examen():
            return
        self._ex_i -= 1
        self._pintar_pregunta_examen()

    def _guardar_examen_y_salir(self) -> None:
        if not self._recoger_examen():
            return
        self.mostrar_examen()

    def _ver_correccion(self, carpeta) -> None:
        informe, err = corregir_detalle(carpeta)
        hoja = self._limpiar_hoja()
        self._titulo(hoja, "Resultado del examen")
        if err or informe is None:
            self._frase(hoja, err or "No se ha podido corregir.")
            self._primario(hoja, "Volver", self.mostrar_examen)
            return
        self._frase(hoja, "Solo la parte objetiva. Las cortas quedan para el profesor.")
        tk.Label(
            hoja,
            text=f"{informe['nota_test']:.3f} sobre {informe['maximo_test']:.1f}",
            bg=HOJA,
            fg=TINTA,
            font=self.tipo.titulo,
            anchor="w",
        ).pack(fill="x", pady=(12, 6))
        self._frase(
            hoja,
            f"{informe['aciertos']} bien, {informe['fallos']} a revisar, {informe['blancos']} en blanco.",
        )
        self._frase(hoja, "Esta cifra no es la nota sobre 10 del examen de clase.")
        if informe["nota_test"] < 0:
            self._frase(hoja, "La nota es negativa porque cada fallo resta 0,125.")
        cortas = informe["cortas_pendientes"]
        self._frase(hoja, f"Cortas para el profesor: {', '.join(cortas) if cortas else 'ninguna'}")
        for linea in informe["lineas"]:
            estado = linea["estado"]
            n = linea["n"]
            if estado == "acierto":
                texto, color = f"{n}   bien", HECHO
            elif estado == "blanco":
                texto, color = f"{n}   en blanco", SUAVE
            elif str(estado).startswith("corta"):
                texto, color = f"{n}   corta, la mira el profesor", SUAVE
            elif estado == "doble":
                texto, color = f"{n}   había dos marcas", ESPERA
            else:
                texto, color = f"{n}   revisar", ESPERA
            tk.Label(hoja, text=texto, bg=HOJA, fg=color, font=self.tipo.suave, anchor="w").pack(fill="x")
        self._primario(hoja, "Volver al examen", self.mostrar_examen)

    def mostrar_ayuda(self) -> None:
        hoja = self._limpiar_hoja()
        self._titulo(hoja, "Cómo se usa")
        self._frase(hoja, "Tres gestos. El resto lo indica la pantalla.")
        for linea in AYUDA:
            self._frase(hoja, linea, (10, 0))
        self._primario(hoja, "Continuar", self._continuar)

    def correr(self) -> None:
        self.raiz.mainloop()


def arrancar() -> None:
    if not ventana_disponible():
        raise RuntimeError("sin ventana")
    Aplicacion().correr()
