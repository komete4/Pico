---
Title: Entrada de diario
Description: Una entrada editable para practicar fechas y registrar la experiencia de una instalación manual.
Author: Página de ejemplo
Date: '2026-11-30 10:00:00 Europe/Madrid'
Formatted Date: '30 de noviembre de 2026 · fecha didáctica'
Language: es
Translations:
  en: "en/examples/journal"
  es: "ejemplos/diario"
---

# Mi primera instalación, por escribir.

La fecha que acompaña a esta página es **un dato didáctico**, no la hora de una
instalación, una publicación o una prueba humana realizada. Esta entrada deja
preparada la estructura para que registres tu propia sesión. Cambia la fecha,
el autor y el texto cuando tengas hechos que contar.

## Qué quería comprobar

Instalar un paquete preparado en una carpeta independiente, comprender qué
archivo corresponde a cada página y publicar un cambio sin aprender a programar
el motor. El hosting debe estar configurado antes de medir la tarea de escribir
una página: resolver PHP o las reglas del servidor es un trabajo distinto.

## Qué conviene anotar durante la sesión

- El nombre exacto del paquete y su suma SHA-256.
- La configuración utilizada, ocultando cualquier dato privado.
- El primer archivo que encontraste y el que acabaste modificando.
- El paso en el que dudaste, el mensaje de error y la ayuda que necesitaste.
- Si el enlace, la imagen, la página 404 y la restauración funcionaron.

Anota los tiempos sólo si los has medido. Explica tu experiencia técnica: una
persona que sabe configurar hosting y Git puede probar Pico por primera vez,
pero su sesión no representa automáticamente a alguien que nunca ha gestionado
una web. Ambas experiencias son útiles si se describen con precisión.

## Qué enseña la fecha de esta página

Abre `content/ejemplos/diario.md`. `Date` contiene una fecha textual con zona
horaria. `Formatted Date` elige las palabras visibles, mientras que `meta.time`
conserva el instante que puede usar el tema para su atributo `datetime`.

Para probar el formato automático, haz una copia, elimina la línea
`Formatted Date` y recarga. Con `date_format: 'php:d/m/Y'` se espera una salida
numérica de día, mes y año. Después restaura la copia. Cambiar `locale` no
traduce automáticamente los nombres de meses del formateador DateTime.

Cuando tengas una experiencia real, sustituye estos apartados por lo ocurrido.
Si todavía no has terminado, escribe “pendiente” y conserva las dudas. Una
nota honesta permite mejorar el manual; una lista marcada por adelantado no.

[Entender metadatos y fechas](%base_url%?aprender/metadatos-y-fechas) ·
[Abrir la página de recursos](%base_url%?ejemplos/recursos)
