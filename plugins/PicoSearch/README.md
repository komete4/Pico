# Pico Search — optional bilingual handbook search

[Español](#español) · [Original plugin](https://github.com/PontusHorn/Pico-Search)

An opt-in adaptation of **Pontus Horn af Rantzien's Pico-Search**, pinned to
[`e82ba7204a90b08bb5ad616e011a2b58fe55f850`](https://github.com/PontusHorn/Pico-Search/tree/e82ba7204a90b08bb5ad616e011a2b58fe55f850)
(`40-PicoSearch.php`, blob `be457a351c6180e6f8f22b4f25b2d24db17d80f7`).
The original [MIT license](LICENSE) is unchanged. This port uses API 4 / Twig 3,
keeps upstream's ranking and `apply_search` filter, and adds no dependency,
database, index service or JavaScript. It is disabled by default and is not
included in the native or editorial distribution.

## Install in a copy of the CabrOS handbook

1. Copy this complete directory to `plugins/PicoSearch/` in your installed copy.
   Remove an older `40-PicoSearch.php` or Composer-installed class with the same
   name first; do not activate two versions.
2. Copy the two Markdown files under [examples/content](examples/content) to
   your site's `content/`, preserving the `en/` subdirectory. Review any existing
   `search.md` or `en/search.md` before copying; do not overwrite owner files.
3. Add to your existing `config/config.yml` or a separate `config/PicoSearch.yml`:

```yaml
PicoSearch:
  enabled: true
```

Open `?search` for Spanish or `?en%2Fsearch` for English with query routing.
With verified rewriting enabled, use `/search` or `/en/search` relative to the
site root. Directory-index pages work too: `content/en/search/index.md` and an
explicit configured `en/search/index` target use Pico's canonical `en/search`
route, while comparisons use the actual page ID. The fallback `pico-search.twig` extends CabrOS's existing `index.twig`
`page` block. It does not change the theme. A theme-owned `pico-search.twig`
takes precedence; other themes can integrate the `apply_search` filter in
their own layout. An explicit `Template` on a configured search page is
respected; its owner must provide that template and handle disabled search.

For discovery, append `{page: en/search, label: Search}` to the existing
`cabros.locales.en.top_links` list and `{page: search, label: Buscar}` to the
Spanish list. Keep the existing links and other configuration. These links are
optional; the search pages also have their normal direct URLs.

The form works without JavaScript. In query mode its named hidden field
`pico_search_page` survives the browser's replacement of a GET action's query.
The plugin accepts only configured existing search pages and redirects to
Pico's own page URL with `q`, for example `?en%2Fsearch&q=Markdown`.
In rewrite mode the form submits directly to `/en/search?q=Markdown`.
No additional endpoint or server rule is installed.

## Language, ranking and exclusions

Results use each page's declared `Language`, falling back to `config.language`
for unmarked pages as the handbook does. There is no folder-based language
guess: the English homepage at `content/index.md` and an English page outside
`en/` remain searchable in English. A search page's own `Language` selects its
result language.

Upstream ranking is retained: exact title phrase score 5; token matches in the
title plus body matches weighted by 0.2; full-word, prefix and in-word scores
with the original frequency caps and optional `low_value_words`. Ties retain
the input order. The body is raw Markdown with Pico's accepted frontmatter
delimiters removed. Other YAML fields, including Description and custom
metadata, are not searched; `%meta.*%` values are not substituted into it.

The filter reads the final page inventory and respects a caller's subset; it
cannot restore a page removed by another plugin. It omits hidden, underscore,
dot, 404, YAML-error and search pages, `Robots: noindex` / `none`,
`Sitemap: false`, `Search: false`, and exact IDs in the existing top-level
`search_excludes` list. Exclusion is editorial filtering, not authentication;
retain your server's private-file protections.

Optional configuration:

```yaml
PicoSearch:
  enabled: true
  pages:
    es: search
    en: en/search
  low_value_words: [the, a, el, la]
search_excludes:
  - cuaderno
  - en/journal
```

An empty query shows the prompt, not all pages; no matches show an explicit
message. Input is UTF-8 text, limited to 200 characters. Array-valued, malformed
UTF-8 or control-character queries are treated as empty. Titles, descriptions
and query text remain escaped by Twig.

## Disable and migrate

Set `PicoSearch.enabled: false` or remove the plugin directory. The supplied
Markdown pages intentionally have **no Template header**: they then render
their ordinary unavailable text (HTTP 200), with no search form or results.
Removing those pages instead gives the ordinary 404. Other pages stay intact.

Replace the old diagnostic `Template: search` pages with the reviewed examples,
or remove that header yourself while keeping your content backed up. A legacy
theme template using an unavailable `apply_search` filter is not a disabled-safe
fallback. The old `/search/term` path and automatic folder scope are not kept:
use the form's canonical `q` URLs and language metadata. This migration avoids
the old rewrite-only redirect in query mode.

## Verify the copy

Use the existing editorial builder workflow to prepare a Pico Lab ZIP. With
Node.js and the locked development dependencies (not CMS runtime dependencies):

```sh
cd tests/browser
npm ci --ignore-scripts
npx playwright install chromium
cd ../..
python tests/search-site.py --archive /path/to/editorial.zip --sha256 ACTUAL_SHA256 --php php --browser --output artifacts/search-browser.json
```

Replace the archive path and checksum with your actual input; an existing
Chromium/Chrome can be selected with `--executable /path/to/chrome`. The harness
verifies the input checksum and manifest before adding this optional plugin
and disposable fixtures. It never edits the input archive. CI checks the real
HTTP flow with PHP 8.3–8.5 and uses no-JavaScript Chromium for EN/ES form-to-result
journeys, query/rewrite routing, desktop/mobile, empty/no matches, disabled
search and directory-index aliases. These are loopback development-router
profiles, not Apache/Nginx/K4 deployment or human-usability evidence.

## Español

Adaptación opcional del **Pico-Search de Pontus Horn af Rantzien**, revisión
`e82ba7204a90b08bb5ad616e011a2b58fe55f850`. Conserva su atribución, licencia MIT
original, ranking y filtro `apply_search`. Usa API 4 / Twig 3, sin dependencias
nuevas, JavaScript, base de datos ni servicio de indexación. Está desactivado
por defecto y no se añade a los ZIP nativo o editorial.

### Instalar y usar

1. En una copia del manual con CabrOS, copia esta carpeta a
   `plugins/PicoSearch/`. Retira una versión anterior con la misma clase.
2. Copia los dos Markdown de `examples/content/` a `content/`, conservando `en/`.
   Compara antes cualquier archivo del propietario que coincida; no lo sobrescribas.
3. Añade `PicoSearch: {enabled: true}` a la configuración existente o a
   `config/PicoSearch.yml`.

Abre `?search` o `?en%2Fsearch`, y con reescritura comprobada `/search` o
`/en/search`, respecto a la raíz del sitio. También admite
`content/en/search/index.md` y el ID configurado `en/search/index`, con la
misma ruta canónica `en/search` que genera Pico. El formulario GET funciona sin
JavaScript y conserva el modo de rutas; en modo consulta usa un campo oculto
validado y una redirección a la URL de Pico. No instala otro endpoint ni reglas
del servidor. La plantilla incluida reutiliza el bloque `page` de CabrOS;
otros temas pueden integrar el filtro o aportar su propia `pico-search.twig`.

Puedes añadir `{page: search, label: Buscar}` a los enlaces existentes de
`cabros.locales.es.top_links`, y `{page: en/search, label: Search}` a los de EN.
Conserva el resto de la configuración. Los ID de página y palabras de poco
valor son configurables en el ejemplo YAML anterior.

### Qué busca

Busca título y cuerpo Markdown, sin cabecera YAML ni sustitución de sus valores.
Usa `Language` de cada página y `config.language` para contenido sin marcar:
la portada inglesa en la raíz y páginas inglesas fuera de `en/` se incluyen en
la búsqueda inglesa. Mantiene los pesos y límites originales del ranking.

Excluye páginas retiradas del inventario, ocultas, con segmentos `_` o `.`,
404, errores YAML, las propias páginas de búsqueda, `Robots: noindex` / `none`,
`Sitemap: false`, `Search: false` e ID exactos en `search_excludes`.
Excluir u ocultar no sustituye el control de acceso del servidor. Una búsqueda
vacía muestra indicaciones y una sin coincidencias lo dice expresamente.
La consulta admite hasta 200 caracteres UTF-8; valores de tipo array, UTF-8
inválido o controles se tratan como vacíos. Twig mantiene el escapado de texto.

### Desactivar y migrar

Usa `PicoSearch.enabled: false` o retira la carpeta. Los ejemplos no tienen
`Template`: conservados sin plugin muestran su mensaje de no disponibilidad
con HTTP 200, sin formulario ni resultados. Si los retiras también, corresponde
el 404 normal. No afecta al resto del manual.

Migra las páginas del piloto con `Template: search` a los ejemplos revisados,
o retira esa cabecera tras guardar una copia. Una plantilla antigua con un
filtro que ya no existe puede fallar al desactivar el plugin. No se mantienen
`/search/palabra` ni la selección automática por carpeta: usa las URL `q` del
formulario y el idioma declarado. No se modifica la web pública ni se publica
un paquete al instalar esta adaptación en una copia.

Para repetir las comprobaciones, usa el comando anterior con un ZIP editorial
preparado por el flujo existente y su SHA-256 real. El arnés verifica el
manifiesto antes de instalar el plugin en una copia desechable y no modifica
el ZIP de entrada. Las dependencias Node/Playwright son sólo de desarrollo.
Se prueban HTTP con PHP 8.3–8.5 y recorridos EN/ES en Chromium sin JavaScript,
con ambos modos de rutas, escritorio/móvil, vacíos, sin resultados,
desactivación y alias `index`. Es una prueba local con el router de desarrollo,
no aceptación humana ni despliegue Apache/Nginx/K4.
