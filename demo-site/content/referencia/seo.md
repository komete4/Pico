---
Title: SEO en Pico
Description: Títulos, descripciones, rutas, canonical y robots sin atribuir al núcleo funciones que dependen del tema o del servidor.
Language: es
Translations:
  en: "en/reference/seo"
  es: "referencia/seo"
---

# Hacer comprensible una página.

En Pico el SEO empieza por escribir una página útil y darle una dirección
estable. Los metadatos ayudan a describirla; no garantizan indexación,
posiciones ni una apariencia concreta en un buscador. Separa lo que prepara el
núcleo de lo que realmente imprime el tema y de lo que configura tu servidor.

## Título y descripción

Este front matter usa claves reconocidas por el núcleo:

```yaml
Title: Cómo publicar una página en Pico
Description: Crea un archivo Markdown, añade sus metadatos y comprueba la página en tu alojamiento.
```

Los temas nativo y `lab` ponen `Title` en el elemento HTML `title`, acompañado
de `site_title`, y `Description` en una etiqueta `meta name="description"`
cuando existe. La descripción no se convierte automáticamente en el primer
párrafo visible. Escribe también un encabezado principal claro en el artículo
y organiza los apartados con `##` y `###`.

Comprueba el código fuente de la página entregada por el servidor: un metadato
en YAML no tiene efecto si un tema personalizado nunca lo imprime. Evita
copiar el mismo título y la misma descripción a todas las páginas.

## URLs y enlaces

`content/guia/primer-paso.md` define una ruta. El título puede cambiar sin
renombrar el archivo; renombrarlo cambia su dirección. Elige nombres simples,
con guiones, y enlaza mediante los marcadores de Pico. Este enlace portable es
<code>&#37;base_url&#37;?aprender/primera-pagina</code>.

`rewrite_url: true` permite que Pico genere URLs sencillas cuando el servidor
ya tiene sus reglas. No es una redirección automática de todas las variantes.
Si cambias rutas publicadas, prepara redirecciones HTTP en el servidor o una
implementación específica y comprueba sus destinos. Evita borrar una página
útil dejando enlaces que respondan 404.

## Canonical y robots

El núcleo calcula la URL de cada página. Una etiqueta `link rel="canonical"`
es responsabilidad del tema o de una extensión. El tema nativo mínimo no la
añade; el `lab` de este manual sí la imprime para páginas válidas, usando su
URL generada. No la emite en la 404. Una implementación básica es:

```twig
{% if current_page and current_page.content is defined %}
<link rel="canonical" href="{{ current_page.url }}">
{% endif %}
```

Necesita una `base_url` correcta. No emitas el canonical de portada como
solución universal para una URL inexistente. Una canonical orienta sobre la
dirección preferida; no sustituye redirecciones ni arregla enlaces.
La comprobación de `content` distingue una página servida de una ruta reservada
que puede existir en `pages` pero responde con el contenido 404.

```yaml
Robots: noindex, nofollow
```

`Robots` es una clave del núcleo y ambos temas la imprimen como metadato
`robots`. Puede servir en una página de prueba o en la 404. No protege su
contenido ni convierte la web en privada. Para un laboratorio que no deba
ser público, usa control de acceso del servidor. Un `robots.txt` es un archivo
público separado, gestionado manualmente; no escribas en él rutas secretas
esperando que deje de poder accederse a ellas.

## Qué no viene incluido

El paquete mínimo no genera sitemap XML, feeds RSS/Atom, tarjetas Open Graph,
metadatos sociales ni datos estructurados. Puedes implementarlos en una
plantilla, un proceso externo o un plugin revisado. No basta con inventar
`Sitemap: true` u `og_image` en YAML: alguien debe leer esa clave y producir
la salida correcta. Lo mismo ocurre con analítica y formularios.

Las imágenes necesitan texto alternativo útil en Markdown y dimensiones
razonables; comprueba que sus URLs funcionen. Antes de publicar sigue los
enlaces internos, revisa las páginas sin descripción y abre una ruta inventada:
debe devolver HTTP 404, no una portada con estado 200. Estas comprobaciones
mejoran la calidad del sitio sin añadir un servicio externo.
