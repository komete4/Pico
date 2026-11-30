---
Title: Temas Twig
Description: Crea una plantilla API 4, conoce las variables y filtros de Pico y conserva el escape HTML.
Language: es
Translations:
  en: "en/reference/themes-twig"
  es: "referencia/temas-twig"
---

# El tema pone el marco.

Pico convierte Markdown en HTML y entrega ese contenido a Twig. La plantilla
decide dónde van el título, la navegación y el pie. CSS decide su aspecto.
Editar un tema exige conocer HTML y algo de Twig; para escribir artículos no
necesitas aprenderlos.

## Tu primera plantilla

Trabaja en una copia local. Crea `themes/mi-tema/pico-theme.yml`:

```yaml
api_version: 4
```

Después crea `themes/mi-tema/index.twig`:

```twig
<!doctype html>
<html lang="{{ config.language|default('es') }}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{{ meta.title }} · {{ site_title }}</title>
  {% if meta.description %}
  <meta name="description" content="{{ meta.description }}">
  {% endif %}
</head>
<body>
  <a href="#contenido">Saltar al contenido</a>
  <header><a href="{{ 'es'|link }}">{{ site_title }}</a></header>
  <main id="contenido" tabindex="-1">{{ content }}</main>
</body>
</html>
```

Cambia `theme: mi-tema` en la configuración de esa copia. Mantén
`twig_config.autoescape: html`. Este ejemplo muestra contenido real, pero no
tiene todavía el menú, el CSS y la revisión de accesibilidad del tema `lab`.
Puedes partir de `lab` para conservar esas piezas en vez de reconstruirlas.

Las expresiones `{{ ... }}` muestran valores; `{% ... %}` controla condiciones
y bucles. El Markdown del artículo no se ejecuta como una plantilla Twig.
Una página con `Template: ficha` elige `ficha.twig` dentro del tema activo;
debes crear esa plantilla, no escribir una ruta a cualquier archivo.
La [referencia oficial de Twig](https://twig.symfony.com/doc/3.x/templates.html)
explica la sintaxis general.

## Datos que entrega este núcleo

| Variable | Qué contiene |
| --- | --- |
| `content` | HTML preparado del artículo actual |
| `meta` | Metadatos actuales, con claves como `title` y `description` |
| `config`, `site_title` | Configuración y nombre del sitio |
| `pages` | Páginas indexadas por ID, con `id`, `url`, `hidden` y `meta` |
| `current_page` | Datos de la página actual; puede faltar en una 404 |
| `previous_page`, `next_page` | Páginas vecinas según la estructura y el orden |
| `base_url`, `assets_url` | Direcciones base, sin barra final en Twig |
| `theme_url`, `themes_url`, `plugins_url` | Direcciones de recursos |
| `version` | Versión interna del núcleo; no certifica una release del fork |

Un menú sencillo recorre páginas visibles:

```twig
<nav aria-label="Páginas"><ul>
{% for item in pages %}
  {% if not item.hidden %}
  <li><a href="{{ item.url }}"{% if current_page and item.id == current_page.id %} aria-current="page"{% endif %}>{{ item.title }}</a></li>
  {% endif %}
{% endfor %}
</ul></nav>
```

Para una web grande, agrupa por ramas; `pages('aprender')` obtiene las páginas
hijas directas de esa sección. `page('aprender/yaml')` devuelve los datos de una
página por ID. Una página índice conserva el ID `aprender/index`, aunque su URL
pueda terminar en `/aprender/`.

## Filtros reales y confianza

`'aprender/yaml'|link` construye la URL de una página. `url` sustituye
marcadores de URL de Pico. `sort_by(['meta', 'orden'])` ordena por una clave
anidada. `markdown` interpreta una cadena como Markdown; para insertar el
contenido de otra página usa `'ejemplos/proyecto'|content`, que prepara sus
marcadores y conserva el resultado de análisis.

`content`, `content` como filtro y `markdown` producen HTML confiado.
No añadas `|raw` a títulos o descripciones para corregir caracteres: su escape
protege el contexto HTML. Un tema y el Markdown con HTML requieren autores de
confianza. Tampoco uses una URL proporcionada por cualquiera como destino sin
validar su esquema; escapar comillas no convierte cualquier URL en segura.

El contrato concreto está en
[Pico.php](https://github.com/komete4/Pico/blob/revival/lib/Pico.php) y
[PicoTwigExtension.php](https://github.com/komete4/Pico/blob/revival/lib/PicoTwigExtension.php).
Comprueba móvil, teclado, 404 y metadatos después de modificar una plantilla.
