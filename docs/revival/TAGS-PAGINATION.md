# Optional tag archives: acceptance receipt

Integrated on December 4, 2026 in [PR #53](https://github.com/komete4/Pico/pull/53).
This receipt covers [#52](https://github.com/komete4/Pico/issues/52), using the
[#46 pilot](https://github.com/komete4/Pico/issues/46#issuecomment-7383315914).
The pilot established two distinct failures: Pagination sliced the global
inventory before Tags filtered it, and its next/previous links lost the archive.

## Installation and interface

Install either directory independently, preserving its notices:

- [Pico Tags: EN/ES installation, metadata and original MIT license](../../plugins/PicoTags/README.md).
- [Pagination: EN/ES installation, interface and migration](../../plugins/Pagination/README.md).
- [The actual combined Twig example](../../plugins/Pagination/examples/archive.twig).

Both plugins are disabled by default. There are no new runtime dependencies,
core changes, native-theme changes or additions to the native/editorial ZIPs.
Templates pass an ordered public collection through Tags **before** Pagination.
Pagination counts and slices that supplied collection; its links use Pico's
current archive ID and retain named query context. No global inventory is sliced.

The original Tags filter/function names remain. The adapted Pagination now
actually supplies `paginate`, returning explicit state instead of the original
global `paged_pages` and `/page/N` interception. The migration guide documents
these intentional template/link changes. The guarded example also compiles when
either plugin is absent or disabled, and reports unavailable tag filtering
instead of substituting unrelated posts.

## Leading bare flag correction — 2026-12-04

The [bare-flag receipt](metrics/pico-tags-pagination-2026-12-04/bare-leading-flag.json)
records the remaining failure in `a84daa8`: Alpha page 2 returned HTTP 200 with
A6–A7, but following its rendered `/tags/alpha?preview` link returned **404**.
Pico gives an initial bare query component precedence as a page route, even
when URL rewriting is enabled. The previous parameter-fidelity tests did not
exercise this removal of the preceding `page=2` component.

Clean code/test commit `45dd4eb40137056b8965d0538eb0e840bba4edec` passed
**200 HTTP checks and 112 browser states**. Real rendered links were followed
without JavaScript, in desktop/mobile viewports and both URL modes:

```text
/tags/alpha?page=2&preview          → 200, Alpha 2/2, A6–A7
/tags/alpha?preview=               → 200, Alpha 1/2, A1–A5
/tags/alpha?preview=&page=2        → 200, Alpha 2/2, A6–A7

/?tags%2Falpha&page=2&preview      → 200, Alpha 2/2, A6–A7
/?tags%2Falpha&preview             → 200, Alpha 1/2, A1–A5
/?tags%2Falpha&preview&page=2      → 200, Alpha 2/2, A6–A7
```

Only a first bare component without an explicit query route gains `=`. Later
bare flags and their encoded spelling are untouched, including when a named
parameter already occupies first position. Explicit query routes retain bare
`preview` exactly. The same guard covers canonical-root URLs; checks also cover
a first empty component and the literal flag `0`, without changing Pico's core.
The existing dotted names, duplicate `tag` values, their order, percent encoding,
archive totals and optional-plugin profiles remain green.

The versioned receipt selects detailed observations/traces for the new cases,
with counts and profile verdicts for the full run. The recipe and CI artifacts
retain the complete JSON/captures. Source hashes match Git blobs; the following
receipt commit changes documentation only. The native input, seven libraries,
Windows/PHP/browser environment and development-router limits are unchanged.
The PR records the final SHA and all seven CI check results and execution links.

## Earlier query-preservation correction — 2026-12-04

The initial acceptance below did not cover dotted names or repeated query keys.
Its `parse_str()` / array-based URL construction normalized `view.mode` to
`view_mode` and collapsed `tag=alpha&tag=beta` to `tag=beta`. The new regression
first reproduced that failure against `d4723f1`. The
[updated receipt](metrics/pico-tags-pagination-2026-12-04/query-preservation.json)
includes the failing observation and the passing run from clean code/test commit
`f37dc14b52f8483fc9e3b19912cd30f77522248f`.

Pagination now retains the original query components, in order, and passes a
literal string to Pico's URL builder. It only interprets/removes the reserved
`page` parameter and excludes Pico's initial unnamed route. Names, repeated
values, empty values and percent encoding are not normalized.

**166 HTTP checks and 76 browser states passed**, retaining all earlier archive
and optional-plugin profiles. In both query and rewrite modes, at desktop and
mobile sizes with JavaScript disabled, real next/previous links produced:

```text
?tags%2Falpha&view.mode=cards&tag=alpha&tag=beta
?tags%2Falpha&view.mode=cards&tag=alpha&tag=beta&page=2
?tags%2Falpha&view.mode=cards&tag=alpha&tag=beta

/tags/alpha?view.mode=cards&tag=alpha&tag=beta
/tags/alpha?view.mode=cards&tag=alpha&tag=beta&page=2
/tags/alpha?view.mode=cards&tag=alpha&tag=beta
```

The forward link adds only `&page=2`; the return URL is byte-for-byte identical
to the original, restoring exactly A1–A5 after A6–A7. A second round trip also
preserves `%76iew%2Emode`, `empty=`, `%20` spaces, lower-case percent escapes and
encoded `&`/`=`. No request URL is reconstructed in the tests to hide a link bug.
The same native input, Windows/PHP/browser environment and development-router
limits apply as below. The source hashes match Git blobs; the following receipt
commit changes documentation only. CI reruns this expanded contract in all three
PHP versions and Chromium, with exact execution links recorded in the PR.

## Initial acceptance — 2026-12-03

The [frozen JSON receipt](metrics/pico-tags-pagination-2026-12-03/windows-preview.json)
records **142 HTTP checks** and **52 browser states** from clean source commit
`05e9104f0d6a9d6a4b531a0a0e3966da12eeed82`. Recorded source SHA-256 values match
that commit's Git blobs. The subsequent receipt commit changes documentation only.

Environment: Windows 11 Pro x64, version `10.0.26300`, build `26300`; PHP
`8.4.28`; Node `24.19.0`; Playwright `1.65.1`; Chromium `159.0.8154.6`.
The HTTP server used unchanged `scripts/preview.php`, listening only on loopback.

Input: the native CI ZIP from `revival` commit
`47356b562b1efcf1bc63eee04beb5ff61c496f51`,
[functional run 47131714967](https://github.com/komete4/Pico/actions/runs/47131714967),
artifact `revival-dependencies-php-8.4`. Its SHA-256 is
`5de2495c8433ea669f61dbb5fff679db31aa8681859e6267feb5836bf3ead7c7`.
This is a CI candidate, not a new identity for the published beta. The harness
verified all 379 manifest entries and seven libraries before adding disposable
content/configuration, the optional plugins and its test-layout wrapper. It
copied the shipped Twig example byte for byte. All original engine/default-theme
files and the input ZIP remained unchanged.

| Archive | Actual next/previous links, query and rewrite, JS disabled |
| --- | --- |
| alpha | A1–A5 → A6–A7 → exactly A1–A5; 7 entries, 2 pages |
| beta | B1–B4; 4 entries, 1 page, no next/previous |
| All posts | 5 → 5 → 1 → 5 → 5; all 11 in date order, no duplicates |

The interleaved date order is A1, B1, A2, B2, A3, A4, B3, A5, B4, A6, A7.
Browser controls were clicked at 1280×900 and 390×844, without product JavaScript.
Visible titles, membership, totals and destinations were checked. Alpha controls
are Spanish and the general index English. Both custom `Language` metadata and
a theme mapping `Language` to `language` were exercised.

Five HTTP profiles passed both URL modes: both enabled; Tags with Pagination's
source absent; Pagination with Tags' source absent; both installed with default
disabled flags; both explicitly disabled. Tags alone shows all seven alpha/four
beta entries. Pagination alone still paginates the general index. Disabled tag
archives show the explicit unavailable message. Extra checks cover CSV/YAML
match-any filters, the string tag `0`, empty collections, malformed/array/huge
page inputs, named context including accents, and directory-index archive aliases.
No warning, deprecation or fatal error appeared in the PHP logs.

Selected real captures: [alpha first](metrics/pico-tags-pagination-2026-12-03/query-desktop-alpha-first.png),
[next](metrics/pico-tags-pagination-2026-12-03/query-desktop-alpha-next.png),
[back](metrics/pico-tags-pagination-2026-12-03/query-desktop-alpha-back.png),
[mobile first](metrics/pico-tags-pagination-2026-12-03/rewrite-mobile-alpha-first.png),
[mobile next](metrics/pico-tags-pagination-2026-12-03/rewrite-mobile-alpha-next.png),
[mobile beta](metrics/pico-tags-pagination-2026-12-03/rewrite-mobile-beta.png).

## Reproduce

Development prerequisites: Python 3, PHP 8.3–8.5 with DOM/mbstring, Composer;
Node/npm and Playwright's Chromium for the browser checks. From a clean checkout,
build an input using the existing native recipe:

```sh
python3 scripts/build-dist.py
```

Inside `tests/browser`, install the locked development tools with
`npm ci --ignore-scripts` and `npx playwright install --with-deps chromium`.
Return to the repository root and run:

```sh
python3 tests/tags-pagination.py --archive dist/pico-revival-candidate.zip \
  --sha256 "$(sha256sum dist/pico-revival-candidate.zip | cut -d' ' -f1)" \
  --php php --browser --output artifacts/tag-archives-browser.json
```

On Windows, pass an explicit `--php` path and use `Get-FileHash` for the expected
SHA-256. `--executable` can select an existing Chromium. Omit `--browser` for HTTP
only. Extraction and execution require a matching SHA-256 and full manifest;
the harness uses fresh temporary directories and refuses production origins.

CI runs the HTTP contract in PHP 8.3/8.4/8.5 and the no-JavaScript browser contract
in `beta-local`, retaining JSON and browser captures as artifacts. The PR links
the exact candidate's CI results.

## Español y límites

Instala cada plugin por separado siguiendo sus instrucciones EN/ES enlazadas
arriba. Ambos requieren activación explícita. Filtra la colección por etiqueta
antes de pasarla a `paginate`; adapta tu plantilla usando el ejemplo protegido.
La guía de Pagination explica cómo migrar las variables y rutas del plugin antiguo.

Prueba reproducible: genera el nativo, instala las herramientas de navegador y
ejecuta el comando anterior con el SHA-256 real. El recibo actualizado registra
200 peticiones HTTP y 112 estados de navegador en escritorio/móvil,
query/reescritura y sin JavaScript. Conserva literalmente `view.mode`, ambos
valores de `tag`, su orden y codificación: solo añade `page=2` al avanzar y
recupera la URL original al volver. Si al retirar `page=2` queda una bandera
inicial sin ruta query explícita, solo esa bandera gana `=` para evitar el 404;
con ruta explícita, `?tags%2Falpha&preview` permanece intacta. El recorrido
2→1→2 verifica Alpha con A6–A7, A1–A5 y A6–A7 respectivamente.
Alpha conserva 5+2 y la vuelta exacta;
beta tiene 4; el general 5+5+1. El recibo inicial queda conservado como histórico.

Es una prueba sintética del router local de desarrollo. No acredita Apache,
Nginx, K4, una sesión humana independiente ni una certificación de accesibilidad.
Los autores y términos originales se conservan por separado: LICENSE de Pontus
Horn af Rantzien en Tags, cabecera MIT de Andrew Meyer y NOTICE en Pagination.
La [PR #53](https://github.com/komete4/Pico/pull/53) se integró en `revival`
el 4 de diciembre de 2026 y quedó cerrada la [issue #52](https://github.com/komete4/Pico/issues/52).
