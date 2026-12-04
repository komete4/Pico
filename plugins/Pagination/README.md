# Pagination — optional ordered archives

[Español](#español) · [Original plugin](https://github.com/rewdy/Pico-Pagination)

An opt-in API 4 / Twig 3 adaptation of Andrew Meyer's **Pico Pagination Plugin
1.7**, pinned to
[`1d15849f4946c62490f25c3b33a3069ddc0d5649`](https://github.com/rewdy/Pico-Pagination/tree/1d15849f4946c62490f25c3b33a3069ddc0d5649).
Its original author and MIT declaration remain in the PHP header; see
[NOTICE.md](NOTICE.md) for precise provenance and terms. No dependency, service,
JavaScript, core or default-theme change is required. Pagination and
[Pico Tags](../PicoTags) are independent optional plugins, disabled by default;
neither is added to the native or editorial ZIP by installing this source tree.

## Install in your own copy

1. Copy this complete directory to `plugins/Pagination/`. Remove a previous
   `10-Pagination.php` or another installed `Pagination` class first; keep a
   backup and do not load both versions.
2. Add to your existing `config/config.yml` or a separate
   `config/Pagination.yml`:

```yaml
Pagination:
  enabled: true
  limit: 5
```

3. Adapt your own theme to pass the desired **ordered** collection. Pagination
   does not choose blog posts, sort dates or mutate global `pages`:

```twig
{% set posts = pages|filter(post => post.id starts with 'posts/' and post.time is not same as('') and not post.hidden) %}
{% set archive = posts|paginate %}
{% for post in archive.pages %}
  <a href="{{ post.url|e('html') }}">{{ post.title|e('html') }}</a>
{% endfor %}
{% if archive.previous_url %}<a rel="prev" href="{{ archive.previous_url|e('html') }}">Previous</a>{% endif %}
{% if archive.next_url %}<a rel="next" href="{{ archive.next_url|e('html') }}">Next</a>{% endif %}
```

Set Pico's existing `pages_order_by: date` and `pages_order: desc` if that is
your intended blog order. Change the example's `posts/` selection to fit your
content. Titles and URLs must remain HTML-escaped, including when a theme
disables automatic escaping.

## Tags first, Pagination second

When both optional plugins are enabled, the filter form is:

```twig
{% set archive = posts|apply_tag_filter|paginate %}
```

Tag filtering runs **before** the count and slice. For a disabled-safe theme,
copy [examples/archive.twig](examples/archive.twig) into your theme and include
it from your layout. It uses guarded `pico_tags.applyTagFilter(posts)` and
`pico_pagination.paginate(selected)` calls, so it still compiles if either
plugin is removed. A missing Twig filter cannot be guarded with an ordinary
`if`: Twig validates filter names during compilation.

The shipped example selects dated, visible `posts/` pages. With Tags alone,
the filtered collection is shown without pagination. With Pagination alone,
the general index is paginated normally. A tag archive (`Filter: alpha`, CSV
or YAML sequence) shows an explicit unavailable message if Tags is disabled;
it never substitutes unrelated posts. With both disabled, the general index
shows all selected posts. The example's messages follow `Language: es` /
`en`, falling back to `config.language`. Its HTML is escaped independently of
the theme's autoescape setting. Adapt its markup to your theme; it installs
no layout or CSS and does not change Pico's native theme.

## State and links

`paginate(array)` returns a map:

| Key | Meaning |
| --- | --- |
| `pages` | Current slice, retaining the supplied keys and order |
| `current_page` | Requested positive page number, clamped to the last page |
| `total_pages` | Number of pages **after** filtering; `0` for an empty collection |
| `total_items` | Count of the complete supplied collection |
| `limit` | Positive per-page limit; default `5` |
| `next_url`, `previous_url` | URL strings, or `null` at the respective boundary |

An empty collection has `current_page: 1`, `total_pages: 0`, and no links.
The named query parameter is `page`; missing, zero, negative, non-integer or
array-valued input uses page 1. Positive out-of-range values, including decimal
strings beyond PHP's integer range, safely clamp to the last page. Leading
zeros are accepted. Invalid limits use `5`; legacy top-level
`pagination_limit` remains a fallback when `Pagination.limit` is absent.

URLs are built by Pico for the **current archive's actual page ID**. For
example, `?tags%2Falpha&page=2` returns to `?tags%2Falpha`, while rewrite mode
uses `/tags/alpha?page=2` and `/tags/alpha`. Directory-index aliases use Pico's
normal canonical route. Other query components survive verbatim: dotted names
such as `view.mode`, repeated `tag` values, their order, empty values and percent
encoding are retained. Only the reserved `page` parameter is replaced; Pico's
initial unnamed query-route does not become an extra named parameter.
If a bare flag would become the first query component without an explicit route
(rewrite or canonical-root URL), only that component gains `=`: `?preview=`
keeps Pico from reading `preview` as a page ID. With an explicit query route,
`?tags%2Falpha&preview` stays unchanged; later bare flags are never normalized.
The first page omits `page=1`. These links require no
JavaScript and no new server rewrite rules.

## Disable and migrate

Set `Pagination.enabled: false` or remove its directory. Keep the guarded
example if archives should continue to render without pagination. Templates
that directly use `|paginate` require the enabled plugin.

This adaptation deliberately retires the original global `paged_pages`,
`page_number`, `total_pages`, `next_page_link` and `prev_page_link` variables,
`/page/N` interception, automatic date filtering/sorting, and HTML-producing
output options. Replace them with explicit `archive` state and your own
escaped links above. The old `pagination_*` options other than `limit` are not
used. Update old archive links to `?page=N` on that archive's Pico URL; review
owner redirects separately if you published `/page/N` links. The global site
inventory and navigation are left intact.

## Español

Adaptación opcional del plugin **Pico Pagination 1.7 de Andrew Meyer** para
API 4 / Twig 3. Conserva su atribución y declaración MIT; la procedencia exacta
y los términos están en [NOTICE.md](NOTICE.md). No necesita Pico Tags,
JavaScript, servicios ni cambios en el núcleo o el tema nativo. Ambos plugins
están desactivados de forma predeterminada y se instalan por separado.

1. En una copia de tu web, copia esta carpeta completa a `plugins/Pagination/`.
   Retira una instalación anterior de `10-Pagination.php` o de la misma clase
   `Pagination`, conservando una copia de seguridad.
2. Añade el bloque YAML de instalación anterior a tu configuración existente
   o a `config/Pagination.yml`. `limit: 5` fija cinco entradas por página.
3. Pasa al filtro `|paginate` la colección **ya seleccionada y ordenada** y
   utiliza `archive.pages` y sus enlaces como en el ejemplo anterior. Para un
   blog por fecha, configura `pages_order_by: date` y `pages_order: desc`.

Si usas Tags, el orden correcto es `posts|apply_tag_filter|paginate`: primero
filtrar, después contar y dividir. Para poder desactivar o retirar cualquiera
de los dos plugins sin romper Twig, copia [examples/archive.twig](examples/archive.twig)
a tu tema e inclúyelo desde su plantilla. Sus métodos están protegidos por
`is defined`; un `if` alrededor de un filtro inexistente no evita el error de
compilación. El parcial selecciona entradas con fecha y visibles bajo
`posts/`; adapta esa selección a tu web. Sus mensajes usan `Language` y la
configuración de idioma y todo el HTML se escapa.

Con Tags solamente, muestra todas las entradas de la etiqueta, sin dividir.
Con Pagination solamente, divide el índice general. Si falta Tags en un
archivo con `Filter`, indica que no está disponible y no mezcla otras
etiquetas. Sin ambos plugins, el índice general sigue mostrando las entradas
seleccionadas. El ejemplo no instala CSS ni modifica el tema.

El mapa devuelto contiene `pages` (claves y orden originales), `current_page`,
`total_pages` (calculado tras filtrar), `total_items`, `limit`, `next_url` y
`previous_url` (`null` cuando no existe ese enlace). Una colección vacía tiene
página actual 1, cero páginas totales y ningún enlace. `page` acepta enteros
positivos: datos ausentes, cero, negativos, no enteros o arrays usan la
página 1; los positivos excesivos se limitan a la última sin desbordamientos.
Se aceptan ceros iniciales. Un límite inválido usa 5; el antiguo
`pagination_limit` se admite si no hay `Pagination.limit`.

Los enlaces usan la URL canónica de Pico del archivo actual y conservan sus
parámetros literalmente: nombres como `view.mode`, valores `tag` repetidos,
su orden, valores vacíos y codificación porcentual. Solo se sustituye el
parámetro reservado `page`. Por ejemplo, `?tags%2Falpha&page=2` vuelve a
`?tags%2Falpha`; con reescritura, `/tags/alpha?page=2` vuelve a `/tags/alpha`.
No se genera `page=1`. Funcionan sin JavaScript y sin reglas nuevas del
servidor. Escapa siempre títulos y URLs al incorporarlos a HTML.

Si una bandera sin valor queda como primer componente de la query sin ruta
explícita (reescritura o raíz canónica), solo se le añade `=`: `?preview=` evita
que Pico la confunda con una página. Con ruta query explícita se conserva
`?tags%2Falpha&preview`; las banderas posteriores no se normalizan.

Para desactivar, usa `Pagination.enabled: false` o retira la carpeta. Conserva
el ejemplo protegido si quieres que el archivo siga funcionando. Migra las
antiguas variables globales `paged_pages`, `page_number`, `total_pages`,
`next_page_link` y `prev_page_link` al mapa `archive`; los antiguos enlaces
`/page/N` pasan a `?page=N` en la URL de cada archivo. Ya no se interceptan
rutas ni se filtran u ordenan fechas automáticamente. Las otras opciones
`pagination_*` y la generación de HTML del plugin original se retiran.
Revisa aparte las redirecciones de enlaces antiguos que hayas publicado.
