---
Title: Página de recursos
Description: Un ejemplo de imagen local, enlace a su archivo y lista reutilizable para revisar una publicación con Pico.
Language: es
Translations:
  en: "en/examples/resources"
  es: "ejemplos/recursos"
---

# Lo necesario, dentro de tu copia.

Una web pequeña puede guardar sus imágenes y documentos junto al contenido
que los explica. Esta página usa un recurso local: no descarga una imagen de
un proveedor ni depende de una cuenta para mostrarla.

## Una imagen que puedes localizar

![Un archivo de texto convertido en página](%assets_url%/manual/archivo.svg)

La imagen está en `assets/manual/archivo.svg`. Su texto alternativo describe
lo que representa. Para verla como archivo, [abre el SVG local](%assets_url%/manual/archivo.svg)
y guárdalo desde el navegador si quieres inspeccionarlo. Es un recurso público
del manual; no sirve para almacenar documentos privados.

Este es el Markdown que la inserta:

<pre><code>![Un archivo de texto convertido en página](&#37;assets_url&#37;/manual/archivo.svg)</code></pre>

El marcador evita fijar un dominio. Si colocas el sitio bajo otra dirección y
configuras correctamente `base_url` y, cuando sea necesario, `assets_url`, no
necesitas editar una URL absoluta en cada página. Conserva las rutas al copiar
el contenido. Cambiar sólo el nombre de una imagen deja roto el enlace anterior.

## Lista antes de publicar

1. Releer `Title`, `Description` y el encabezado principal.
2. Recorrer cada enlace interno y comprobar los fragmentos.
3. Verificar que las imágenes existen y que su texto alternativo aporta sentido.
4. Comprobar el sitio en una ventana estrecha y con teclado.
5. Abrir una dirección inexistente y comprobar que responde con HTTP 404.
6. Confirmar que los archivos privados no se descargan directamente.
7. Conservar una copia y saber cómo restaurarla.

La lista es una ayuda de trabajo. No indica que hayas superado esas comprobaciones.
Registra por separado lo que has observado y los pasos pendientes.

## Recursos que ya contiene este manual

- [Primera página](%base_url%?aprender/primera-pagina), para practicar el ciclo de edición.
- [Markdown](%base_url%?aprender/markdown), para dar estructura al texto.
- [YAML](%base_url%?aprender/yaml), para comprender los metadatos.
- [Archivos y rutas](%base_url%?aprender/archivos-y-rutas), para organizar sin romper enlaces.
- [Fechas](%base_url%?aprender/metadatos-y-fechas), para elegir una salida explícita.

Para una descarga PDF, una fotografía u otro fichero, usa la misma idea: un
archivo público dentro de `assets` y un enlace descriptivo. Revisa tamaño,
licencia y datos personales antes de subirlo. Pico no convierte documentos,
optimiza imágenes ni comprueba permisos de uso por ti.
