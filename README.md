# LMSGI — recuperación

Repaso de Lenguajes de Marcas para la recuperación. Pesos: UD01 XML 20 %, UD02 HTML y CSS 70 %, UD03 sindicación 10 %.

Este repo no trae claves oficiales, ni el examen de la 1.ª evaluación, ni soluciones de clase.

## 1. Instalar Python 3

Hace falta Python 3.10 o posterior. No hace falta instalar paquetes.

En macOS, abre Terminal y comprueba:

```
python3 --version
```

Si el sistema no encuentra `python3`, instálalo desde [https://www.python.org/downloads/](https://www.python.org/downloads/) y vuelve a abrir Terminal.

En Windows, instala Python desde la misma página y marca «Add python.exe to PATH». Luego, en PowerShell:

```
py -3 --version
```

En ese caso, donde este texto pone `python3`, usa `py -3`.

## 2. Arrancar

Entra en la carpeta del repo:

```
cd lmsgi
python3 repaso.py
```

Sale un menú:

1. Ejercicios guiados
2. Ejercicios prácticos
3. Tests tipo examen
4. Examen de práctica
5. Índice y orden

## 3. Camino de práctica

Sigue el orden de [INDICE.md](INDICE.md).

1. UD01: tres rellenos, una práctica y el test. El XML bien formado hace falta también en UD03.
2. UD02: doce rellenos, ocho prácticas y el test. Aquí va la mayor parte del tiempo.
3. UD03: tres rellenos, una práctica y el test.
4. Un examen de práctica.

No pases de bloque si el autocheck no llega al mínimo. Los mínimos están en INDICE.md.

Edita los ficheros de `ejercicios/`. Después comprueba:

```
python3 repaso.py comprobar ud02-a01
```

El autocheck dice qué pasa, qué falla y qué fichero mirar.

## 4. Examen de práctica

```
python3 repaso.py examen
```

Se crea una carpeta en `intentos/` con `enunciado.md` y `respuestas.json`. Rellena la hoja. Luego:

```
python3 repaso.py corregir intentos/LA-CARPETA
```

Se corrige solo lo objetivo. Las respuestas cortas quedan para el profesor. El programa no imprime la opción correcta.

Misma regla de test que en la evaluación: acierto +0,5, fallo −0,125, blanco 0.

## 5. Ayuda de una IA

Copia el texto de [PROMPT-IA.md](PROMPT-IA.md) en la herramienta que uses. No hace falta una IA concreta. Pide pistas, no la solución pegada. El trabajo que entregas lo escribes tú.

## 6. Qué no hay en este repo

No están las soluciones de UD2, ni las fuentes del examen, ni un banco con la respuesta marcada.
