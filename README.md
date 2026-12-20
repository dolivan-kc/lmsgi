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

Entra en la carpeta que hayas descomprimido o clonado, se llame como se llame. No hace falta que se llame `lmsgi`.

```
python3 repaso.py
```

Sale un menú:

1. Guiados (rellenar huecos)
2. Prácticas (hacer la página)
3. Test de una unidad
4. Examen de práctica (al final)
5. Índice y orden

Empieza por 1, ejercicio 1. El menú te dice qué fichero abrir. Edítalo, guárdalo y vuelve a pulsar el mismo número para comprobar.

## 3. Camino de práctica

Sigue el orden de [INDICE.md](INDICE.md). El menú agrupa todos los guiados y luego todas las prácticas. El índice cierra cada unidad con su test. Ese es el orden de estudio.

1. UD01: tres rellenos, una práctica y el test. El XML bien formado hace falta también en UD03.
2. UD02: doce rellenos, ocho prácticas y el test. Aquí va la mayor parte del tiempo.
3. UD03: tres rellenos, una práctica y el test.
4. Un examen de práctica.

No pases de bloque si el autocheck no llega al mínimo. Los mínimos están en INDICE.md.

Edita los ficheros de `ejercicios/`. Los códigos están en `INDICE.md` y en el comentario de cada fichero. Después comprueba, por ejemplo:

```
python3 repaso.py comprobar ud01-a1
```

También vale `python3 repaso.py test ud01` al terminar la unidad.

El autocheck dice qué pasa, qué falla y qué fichero mirar. No cuenta el comentario de partida como respuesta.

## 4. Examen de práctica

```
python3 repaso.py examen
```

Se crea una carpeta en `intentos/` con `enunciado.md`, `respuestas.json` e `intento.json`. Rellena solo `respuestas.json`. No toques `intento.json`. Lo escrito en el enunciado no se corrige.

En cada test escribe solo la letra (`a`, `b`, `c` o `d`), entre comillas. En el cálculo de caja, solo el número.

Luego usa la ruta que imprimió `examen`, no un texto de ejemplo:

```
python3 repaso.py corregir
```

Sin ruta, se corrige el último intento. También puedes copiar la orden completa que salió al sortear.

Esta práctica tiene 20 ítems. El programa puntúa solo los tests y el cálculo (suelen ser 16 o 17). Cada uno vale 0,5. El máximo de esa nota es 8,0 u 8,5, no 10. Las respuestas cortas quedan para el profesor y no entran todavía. En el examen de clase las cortas sí suman.

Se corrige solo lo objetivo. El programa no imprime la opción correcta.

Misma regla de test que en la evaluación: acierto +0,5, fallo −0,125, blanco 0. La nota del test puede quedar negativa.

## 5. Ayuda de una IA

Copia el texto de [PROMPT-IA.md](PROMPT-IA.md) en la herramienta que uses. No hace falta una IA concreta. Pide pistas, no la solución pegada. El trabajo que entregas lo escribes tú.

## 6. Qué no hay en este repo

No están las soluciones de UD2, ni las fuentes del examen, ni un banco con la respuesta marcada.
