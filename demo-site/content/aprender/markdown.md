---
Title: Escribir con Markdown
Description: Aprende Markdown con ejemplos reales de encabezados, listas, enlaces, imágenes, tablas y código en Pico.
Language: es
Translations:
    en: en/learn/markdown
    es: aprender/markdown
---

# Escribir sin pelearte con el formato.

Markdown es texto con pequeñas marcas para expresar estructura. Pico lo
transforma en HTML mediante Parsedown y, en su configuración predeterminada,
Parsedown Extra. El tema aplica colores, márgenes y tipografía al resultado.
El contenido y su presentación siguen en archivos separados.

## Párrafos y énfasis

```markdown
Un párrafo termina al dejar una línea en blanco.

Puedes escribir **negrita**, *énfasis* y `content/index.md`.
```

Un párrafo termina al dejar una línea en blanco.

Puedes escribir **negrita**, *énfasis* y `content/index.md`.

Con `content_config.breaks: false`, un salto de línea dentro del mismo párrafo
no fuerza por sí solo un salto visible. Para separar ideas, usa párrafos. Para
un salto deliberado, Markdown admite dos espacios al final de la línea; evita
llenar de saltos manuales un texto que debe adaptarse al móvil.

## Encabezados y listas {#estructura}

Reserva un `#` para el título principal del artículo; organiza debajo con `##`
y `###`. No elijas el nivel sólo por su tamaño visual. Esta página muestra un
único título principal; los ejemplos siguientes están dentro de bloques de
código y no añaden encabezados reales al documento.

```markdown
# Título de mi página

## Preparación

- Una copia de seguridad.
- Un editor de texto.

## Pasos

1. Modifica el archivo.
2. Guarda y comprueba.
```

Una lista necesita espacio respecto del párrafo anterior. Mantén el mismo
marcador en cada lista y sangra sus continuaciones con coherencia.

## Enlaces e imágenes

Un enlace combina texto descriptivo y destino. Una imagen añade `!` delante
y su texto alternativo describe lo que aporta, para quien no puede verla:

<pre><code>[Lección de YAML](&#37;base_url&#37;?aprender/yaml)

![Un archivo de texto convertido en página](&#37;assets_url&#37;/manual/archivo.svg)</code></pre>

[Lección de YAML](%base_url%?aprender/yaml)

![Un archivo de texto convertido en página](%assets_url%/manual/archivo.svg)

Los marcadores con porcentajes son una función de Pico, no de Markdown. Pico
los sustituye antes de procesar el formato, incluso dentro de un bloque de
código. Para enseñar literalmente esos marcadores en una página como esta,
usamos entidades HTML dentro de un bloque `pre`/`code`.

## Tablas, citas y código

```markdown
| Archivo | Función |
| --- | --- |
| index.md | Portada |
| 404.md | Mensaje de error |

> Conserva una copia antes de cambiar una web.
```

| Archivo | Función |
| --- | --- |
| `index.md` | Portada |
| `404.md` | Mensaje de error |

> Conserva una copia antes de cambiar una web.

Para enseñar código, enciérralo entre líneas de tres acentos graves y añade
opcionalmente un nombre como `yaml` o `markdown`. El navegador lo muestra como
texto. Añadir ese nombre no instala coloreado de sintaxis ni ejecuta el ejemplo.
Los bloques anchos pueden desplazarse horizontalmente sin ensanchar toda la página.

## Fragmentos y límites

Este enlace vuelve al apartado [Encabezados y listas](#estructura). Su destino
existe porque añadimos `{#estructura}` al encabezado; es una extensión de
Markdown Extra. También existen tablas, notas al pie y listas de definición,
pero conviene probar las extensiones que ya use tu contenido al migrar.

Markdown puede contener HTML y el modo predeterminado acepta HTML del autor.
No es un formato seguro para publicar entradas de desconocidos sin revisión.
`content_config.escape` cambia el tratamiento de las etiquetas, pero no convierte
Pico en una plataforma de contenido no confiable. Revisa también enlaces y
archivos antes de publicar contenido generado por un agente.

[Siguiente: entender YAML →](%base_url%?aprender/yaml)
