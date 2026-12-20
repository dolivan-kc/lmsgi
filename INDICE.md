# Índice — qué ejecutar, en orden

Arranque: entra en la carpeta descomprimida y ejecuta `python3 repaso.py`

Comprobar un ejercicio: edita el fichero y luego `python3 repaso.py comprobar CODIGO`

El menú agrupa guiados, prácticas, tests y examen. Este índice es el orden de estudio: cada unidad cierra con su test.

## UD01 XML (20 %)

1. `ud01-a1` — `ejercicios/ud01/a1.xml` — edita y comprueba
2. `ud01-a2` — `ejercicios/ud01/a2.xml` — edita y comprueba
3. `ud01-a3` — `ejercicios/ud01/a3.xml` — edita y comprueba
4. `ud01-b1` — `ejercicios/ud01/b1.xml` — edita y comprueba
5. `python3 repaso.py test ud01` — mínimo 5/6

Mínimo de relleno: 3/3. Práctica: 1/1.

Enunciados: `ejercicios/ud01/ENUNCIADOS.md`. El trabajo está también en el comentario de cada XML.

## UD02 HTML y CSS (70 %)

6. Guiados, uno a uno: `ud02-a01` … `ud02-a12`. A02, A11 y A12 son carpetas (`ejercicios/ud02/a02/`, `a11/`, `a12/`). El resto son HTML sueltos en `ejercicios/ud02/`.
7. Prácticas: `ud02-b01` … `ud02-b08`. Haz B07 y B08; cuentan para el mínimo. B06, B07 y B08 son carpetas. B01 pide también `b01-explicaciones.txt`. B02 parte de `b02.md`. B04 pide `b04-respuesta.txt`. B05 pide `b05-respuestas.txt`. B06 no se toca `tarjeta.html`; el cálculo va en `ancho.txt`.
8. `python3 repaso.py test ud02` — mínimo 12/16

Mínimo de relleno: 10/12. Prácticas: 6/8.

Cada fichero lleva la tarea en un comentario. `ejercicios/ud02/ENUNCIADOS.md` solo recuerda el orden y los ficheros extra.

## UD03 Sindicación (10 %)

9. `ud03-a1` — `ejercicios/ud03/a1.rss`
10. `ud03-a2` — `ejercicios/ud03/a2.atom`
11. `ud03-a3` — `ejercicios/ud03/a3.html` (anuncia `noticias.rss` y `noticias.atom`, que están en la misma carpeta)
12. `ud03-b1` — código `ud03-b1`; ficheros en `ejercicios/ud03/b01/` (`ciclo.rss`, `ciclo.atom`, `index.html`)
13. `python3 repaso.py test ud03` — mínimo 4/5

Enunciados: `ejercicios/ud03/ENUNCIADOS.md`.

## Cierre

14. `python3 repaso.py examen`
15. Rellena solo `respuestas.json`. No toques `intento.json`.
16. Copia la ruta que imprimió `examen`, por ejemplo `intentos/intento-AAAAMMDD-HHMMSS-sN`, o ejecuta `python3 repaso.py corregir` para el último intento.

La nota que imprime el programa es solo la parte objetiva, sobre 8,0 u 8,5. Las cortas las revisa el profesor.

Ayuda: copia `PROMPT-IA.md`.
