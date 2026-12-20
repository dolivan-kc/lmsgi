# LMSGI — recuperación

Repaso de Lenguajes de Marcas. Un paso cada vez: XML, HTML y CSS, y sindicación. Pesos: UD01 20 %, UD02 70 %, UD03 10 %.

Este repo no trae claves oficiales, ni el examen de la 1.ª evaluación, ni soluciones de clase.

## 1. Instalar Python

Hace falta Python 3.10 o posterior. No hace falta instalar paquetes con pip. La ventana usa tkinter, que viene con el instalador de [python.org](https://www.python.org/downloads/). Si la ventana no abre, usa ese instalador: el Python que trae el sistema a veces no incluye tkinter.

### macOS

Abre Terminal y comprueba:

```
python3 --version
```

Si no responde, instala Python desde python.org y vuelve a abrir Terminal. Luego, en la carpeta del repaso:

```
python3 repaso.py
```

### Windows

Instala Python desde python.org y marca «Add python.exe to PATH». Abre PowerShell y comprueba, en este orden:

```
py --version
python --version
```

Usa la primera que responda. En la carpeta del repaso:

```
py repaso.py
```

Si `py` no responde:

```
python repaso.py
```

En Windows, donde otro texto pone `python3`, usa `py` o `python`.

## 2. La primera pantalla

Al arrancar aparecen dos botones:

1. **Usar la terminal.** Abre la práctica con colores y menús cortos.
2. **Abrir la interfaz.** Abre una ventana tranquila, con el siguiente paso a la vista.

Las dos hacen lo mismo: elegir unidad, abrir o comprobar un ejercicio, hacer el test, crear un examen de práctica y ver el resultado. No hay una tercera opción en esa primera pantalla.

Pulsa **Continuar**. Te lleva al siguiente paso. Abre el fichero que se indica, complétalo, guárdalo y pulsa **Comprobar**. Si algo falta, el programa dice qué mirar. No da la solución.

Si la ventana no puede abrirse, el mismo arranque ofrece las dos opciones en la terminal: `1` para la terminal con colores y `2` para la interfaz.

## 3. Camino de práctica

Sigue el orden de [INDICE.md](INDICE.md). Cada unidad cierra con su test.

1. UD01: tres rellenos, una práctica y el test. El XML bien formado hace falta también en UD03.
2. UD02: doce rellenos, ocho prácticas y el test. Aquí va la mayor parte del tiempo.
3. UD03: tres rellenos, una práctica y el test.
4. Un examen de práctica, al final.

No pases de bloque si la comprobación no llega al mínimo. Los mínimos están en INDICE.md.

También puedes comprobar un ejercicio a mano, después de editarlo. En macOS:

```
python3 repaso.py comprobar ud01-a1
```

En Windows, la misma orden con `py` o `python`.

## 4. Examen de práctica

En la terminal con colores o en la ventana, entra en Examen y pulsa crear. Puedes responder ahí mismo. El programa guarda las respuestas.

Si prefieres los ficheros: se crea una carpeta en `intentos/` con `enunciado.md` y `respuestas.json`. Rellena solo `respuestas.json`. No toques `intento.json`. Lo escrito en el enunciado no se corrige.

En cada test escribe solo la letra (`a`, `b`, `c` o `d`). En el cálculo de caja, solo el número.

Esta práctica tiene 20 ítems. El programa puntúa solo los tests y el cálculo (suelen ser 16 o 17). Cada uno vale 0,5. El máximo de esa nota es 8,0 u 8,5, no 10. Las respuestas cortas quedan para el profesor. En el examen de clase las cortas sí suman.

Se corrige solo lo objetivo. El programa no imprime la opción correcta.

Misma regla de test que en la evaluación: acierto +0,5, fallo −0,125, blanco 0. La nota del test puede quedar negativa.

## 5. Ayuda de una IA

Copia el texto de [PROMPT-IA.md](PROMPT-IA.md) en la herramienta que uses. Pide pistas, no la solución pegada. El trabajo que entregas lo escribes tú.

## 6. Qué no hay en este repo

No están las soluciones de UD2, ni las fuentes del examen, ni un banco con la respuesta marcada.

## Si ya conocías la consola sencilla

Las órdenes `comprobar`, `test`, `examen`, `corregir` e `indice` siguen funcionando. El menú antiguo se abre con `--cli`. No hace falta para empezar.
