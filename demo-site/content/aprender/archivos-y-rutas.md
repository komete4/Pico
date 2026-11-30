---
Title: Archivos y rutas
Description: Relaciona carpetas con URLs, organiza index.md, enlaces y recursos, y distingue navegación oculta de privacidad.
Language: es
Translations:
    en: en/learn/files-and-routes
    es: aprender/archivos-y-rutas
---

# Una carpeta también es una estructura web.

Pico busca archivos con la extensión configurada, `.md` por defecto, dentro de
`content`. El identificador de una página es su ruta relativa sin esa extensión.
Usa nombres sencillos, en minúsculas y separados por guiones: facilitan escribir
direcciones y mover la web entre sistemas sensibles o no a las mayúsculas.

## De archivo a dirección

| Archivo | Identificador | Ruta con reescritura | Sin reescritura |
| --- | --- | --- | --- |
| `content/index.md` | `index` | raíz del sitio | raíz del sitio |
| `content/contacto.md` | `contacto` | `contacto` | `?contacto` |
| `content/guias/index.md` | `guias/index` | `guias` | `?guias` |
| `content/guias/editar.md` | `guias/editar` | `guias/editar` | `?guias/editar` |

Son rutas relativas a `base_url`. Pico también puede codificar la barra de una
ruta en su enlace de consulta, como `?guias%2Feditar`; representa el mismo
identificador. `index.md` ofrece la portada de su carpeta. Evita crear a la vez
`guias.md` y `guias/index.md`: compiten por la misma dirección y el índice de la
carpeta tiene prioridad en el descubrimiento normal.

No necesitas crear todos los índices intermedios para servir una página anidada,
pero sí conviene crearlos si quieres que el lector encuentre una introducción
al visitar esa sección.

## Enlaces que sobreviven a una mudanza

Para enlazar dentro del sitio, escribe el marcador de Pico seguido de `?` y el
identificador. Por ejemplo, este es el código de un enlace a la lección de YAML:

<pre><code>[Aprender YAML](&#37;base_url&#37;?aprender/yaml)</code></pre>

Pico convierte ese patrón según la configuración de reescritura. El resultado
real es [Aprender YAML](%base_url%?aprender/yaml). Evita fijar en cada artículo el
dominio o una dirección de tu ordenador. Un enlace que empiece por `/` se refiere
a la raíz del dominio y puede saltarse la subcarpeta de una instalación.

Markdown Extra admite identificadores explícitos para encabezados. Escribe
`## Mi apartado {#mi-apartado}` y enlaza a `#mi-apartado`. Pico no añade
automáticamente un identificador a cada encabezado como hace GitHub: si necesitas
un destino estable, escríbelo de forma explícita y compruébalo.

## Imágenes y descargas

Guarda recursos públicos en `assets`, no entre el código PHP ni junto a secretos.
El [ejemplo de recursos](%base_url%?ejemplos/recursos) muestra una imagen local y
un enlace de descarga. Un recurso publicado debe poder compartirse: cualquiera
que conozca su URL puede solicitarlo. Cambiar su nombre exige actualizar enlaces.

## Oculto no significa privado

`Hidden: true` marca una página para que un tema que respete `page.hidden` la
omita de la navegación. **Su URL continúa funcionando.** Un nombre de archivo o
segmento de carpeta que empiece por `_` también marca la página como oculta y el
enrutador normal de Pico impide servirla como página. Ninguna de estas
convenciones sustituye la protección del servidor contra la descarga directa
del archivo Markdown. No guardes contraseñas, datos personales ni borradores
privados dentro del árbol publicado.

## Cuando no existe una página

`content/404.md` proporciona el mensaje general de error. Puede existir un
`404.md` en una subcarpeta para personalizar los fallos de esa sección. Pico los
omite de la lista de páginas y la petición de una ruta inexistente devuelve
estado HTTP 404. Escribir `/404` no convierte ese archivo en un artículo normal.
Prueba una dirección inventada y comprueba el estado, además del texto visible.

[Siguiente: escribir con Markdown →](%base_url%?aprender/markdown)
