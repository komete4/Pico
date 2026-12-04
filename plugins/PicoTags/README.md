# Pico Tags — optional tag archives

[Español](#español) · [Original plugin](https://github.com/PontusHorn/Pico-Tags)

An opt-in API 4 / Twig 3 adaptation of **Pontus Horn af Rantzien's Pico Tags**
at [`197b50dd3cea5fe2174381f377afcf7774f4ec32`](https://github.com/PontusHorn/Pico-Tags/tree/197b50dd3cea5fe2174381f377afcf7774f4ec32).
The original [MIT license](LICENSE), including its 2015 copyright notice, is
unchanged. This plugin adds no dependency, JavaScript, endpoint or global
navigation filter. It is disabled by default and works without Pagination.

## Install in your own copy

1. Copy this complete directory to `plugins/PicoTags/` inside your Pico site.
   Remove an older flat `PicoTags.php` or another installed class with the same
   name first. Do not activate two versions.
2. Add to your existing `config/config.yml` or a separate `config/PicoTags.yml`:

```yaml
PicoTags:
  enabled: true
```

3. Give posts `Tags` and a tag archive `Filter`. Both accept comma-separated
   strings or YAML sequences of strings. Matching is case-sensitive and
   **any** listed filter tag is enough. Whitespace, empty tokens and duplicate
   tags are removed. Quote numeric-looking tags such as `"0"` in YAML; numbers,
   booleans, mappings and nested sequences are not tag strings.

`content/posts/first.md`:

```yaml
---
Title: First post
Date: 2026-01-20
Tags: alpha, news
---
```

`content/tags/alpha.md`:

```yaml
---
Title: Alpha
Filter: [alpha]
Template: tag-archive
---
```

Create `themes/YOUR-THEME/tag-archive.twig` using your theme's own layout and
the following list. It deliberately selects only non-hidden dated posts
before applying Tags. Adapt the `posts/` prefix to your content structure.
An example is a template you install, not a change to the native theme.

```twig
{% autoescape 'html' %}
{% set posts = pages|filter(p => p.id starts with 'posts/' and p.time and not p.hidden) %}
{% if pico_tags is defined %}
  <ul>
  {% for post in pico_tags.applyTagFilter(posts) %}
    <li><a href="{{ post.url }}">{{ post.title }}</a></li>
  {% else %}
    <li>No posts with this tag.</li>
  {% endfor %}
  </ul>
{% else %}
  <p>Tag filtering is unavailable.</p>
{% endif %}
{% endautoescape %}
```

Open `?tags%2Falpha`, or `/tags/alpha` with verified URL rewriting. There is
no JavaScript requirement. Without a `Filter`, filtering returns the supplied
collection unchanged. With a filter, the returned collection keeps the
original keys and order; it never replaces or mutates Pico's global `pages`.
It does not add authentication or invent an exclusion policy: pass the public
collection you want displayed, retaining the server's private-file rules.

## Twig interfaces and Pagination

When enabled, the original interfaces remain available:

```twig
{% set selected = posts|apply_tag_filter %}
{% set tags = get_all_tags() %}
```

`get_all_tags()` reads Pico's final page inventory instead of an earlier
snapshot. The helper equivalents are `pico_tags.applyTagFilter(posts)` and
`pico_tags.getAllTags()`. Use an `is defined` guard as above when a template
must also compile with the plugin disabled or absent; a literal unavailable
Twig filter or function can fail template compilation even inside a branch.

With the optional [Pagination adaptation](../Pagination/README.md), **filter
before counting and slicing**:

```twig
{% set selected = posts|apply_tag_filter %}
{% set archive = selected|paginate %}
{% for post in archive.pages %} ... {% endfor %}
```

Both plugins must be enabled for that literal filter chain. For a combined
example that also handles either plugin being absent, see Pagination's
installation instructions. Tags has no dependency on Pagination and does
not sort, count or split archives.

## Disable and provenance

Set `PicoTags.enabled: false` or remove this directory. The guarded example
above shows its unavailable message without accidentally listing other tags.
Keep the template installed if Markdown pages still name it in `Template`.

Adaptation changes: correct API 4 metadata-header direction, Twig 3 events
and registrations, explicit opt-in, string normalization, a guarded helper,
and final-inventory tag discovery. Upstream's Tags/Filter match-any behavior
and collection-based filtering remain. No automatic global pagination occurs.

Pinned original `PicoTags.php` blob: `1d7edf33fcc05317d84ff7554bca33eeab5bce01`.
Original source SHA-256:
`0759de0b0e6373bff4d2e26bd5d8d77c255d84c1e70b128eb893f9d82ae560b6`.
Unmodified `LICENSE` SHA-256:
`587581f2e95b80aa8e40320c1ad4288ce7f1e0a0c74b3ddf3e6f1f16b1ae3f47`.

## Español

Adaptación opcional del plugin MIT de **Pontus Horn af Rantzien**, con su
licencia original intacta. Funciona con API 4 / Twig 3, está desactivado por
defecto y no necesita Pagination, JavaScript ni servicios externos.

1. Copia esta carpeta completa a `plugins/PicoTags/` de tu sitio. Retira antes
   una versión antigua con la misma clase; no actives dos copias.
2. Añade `PicoTags: {enabled: true}` a tu configuración existente.
3. Escribe `Tags: alpha, news` en las entradas y `Filter: [alpha]` en la
   página del archivo. También puedes usar secuencias YAML para ambos campos.
   Coincide cualquiera de las etiquetas indicadas, respetando mayúsculas.
   Se eliminan espacios externos, elementos vacíos y duplicados. Las etiquetas
   deben ser texto; escribe `"0"` entre comillas en YAML. No uses números,
   booleanos, mapas ni listas anidadas como etiquetas.
4. Instala en tu tema la plantilla del ejemplo anterior con el nombre
   `tag-archive.twig`; adapta la colección `posts/` a tu sitio. Traduce sus
   mensajes a «No hay entradas con esta etiqueta» y «El filtro de etiquetas no
   está disponible». La página debe declarar `Template: tag-archive`.

Abre `?tags%2Falpha` o `/tags/alpha` si tienes reescritura comprobada. El
ejemplo selecciona primero las entradas fechadas y no ocultas. Después,
`pico_tags.applyTagFilter(posts)` filtra esa colección conservando sus claves
y orden. Sin `Filter`, devuelve la colección sin cambios. No modifica la
navegación global, no aporta autenticación y no sustituye las protecciones
del servidor: selecciona explícitamente el contenido público que mostrarás.

Con el plugin activado puedes usar `posts|apply_tag_filter` y
`get_all_tags()`. Esta última función consulta el inventario final de Pico.
La variable `pico_tags` permite comprobar `is defined` antes de llamar a sus
métodos; así la plantilla también compila cuando el plugin está desactivado
o no existe. No basta con esconder un filtro inexistente en una rama Twig.

Si usas también [Pagination](../Pagination/README.md), aplica primero Tags y
después `paginate`, como en la cadena anterior. No cuentes ni dividas las
entradas antes de filtrar. Consulta su ejemplo combinado para permitir que
cualquiera de los dos plugins esté ausente.

Para desactivar, usa `PicoTags.enabled: false` o elimina esta carpeta. La
plantilla protegida muestra el mensaje de indisponibilidad en lugar de
mezclar etiquetas. Conserva la plantilla mientras algún Markdown la nombre.
La adaptación no cambia el núcleo, los temas ni el formato de contenido.
