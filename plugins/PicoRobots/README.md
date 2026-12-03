# PicoRobots — optional automatic sitemap

[Español](#español) · [Original plugin](https://github.com/PhrozenByte/pico-robots)

This is a sitemap-focused adaptation of **Daniel Rudolf's PicoRobots 1.0.0**
for the independent Pico Revival fork (plugin API 4 / Twig 3). The upstream
[revision c3929fc](https://github.com/PhrozenByte/pico-robots/tree/c3929fc58057103080a3daf04c4b22156217aee8)
and its unchanged [MIT license](LICENSE) preserve the original authorship.
It uses the same Pico installation and dependencies. It is not enabled by
default or included in the minimal native package.

## Enable

1. Copy this complete directory to your site's `plugins/PicoRobots/`.
2. Use the matching sitemap routing from this fork: Apache [`.htaccess`](../../.htaccess),
   the [Nginx profile](../../tests/deployment/nginx.conf), or the optional
   [development router](../../scripts/preview.php). For an existing installation,
   review the relevant routing change while retaining the owner's rules.
   Copying the plugin alone does not update an older server configuration.
3. Add to `config/config.yml` (or `config/PicoRobots.yml`):

```yaml
PicoRobots:
  enabled: true
```

Replace an earlier local copy of this plugin. A Composer-installed plugin with
the same class name takes precedence over a local directory; do not leave the
old API-2 Composer package active alongside this adaptation.

Open your site's `/sitemap.xml`. The adapter uses the existing `index.php`
bootstrap; it must be invoked internally by the server, not exposed as another
public PHP entry point. Leave the launchers, core, theme and Markdown unchanged.
To disable the plugin, set `enabled: false` or remove its directory. A missing
sitemap then returns 404; it does not become an HTML page with status 200.

A root **static `sitemap.xml` always wins**, even when the plugin is enabled.
The plugin does not write or delete that file, `robots.txt` or any Markdown.
If you deliberately replace an old static sitemap with automatic generation,
back up and remove only that static file yourself.

## Publish and exclude pages

Each request reads Pico's current page inventory. Create, edit, rename or delete
a Markdown file and fetch the sitemap again; no generated XML, deployment or
server restart is needed. Responses use `application/xml` and `Cache-Control:
no-store`. English, Spanish and pages without a translation are treated alike.

Records use each page's existing `url`, the same canonical URL exposed to Pico's
themes. With `rewrite_url: false`, `notes/day` is `/?notes%2Fday`; with rewriting
it is `/notes/day`. The home page uses the site's base URL. A canonical URL
appears once. URLs outside that exact configured base URL are excluded, including
foreign URLs supplied by another plugin. Configure the real `base_url` and
`rewrite_url` for your site.

Hidden/underscore/dot pages, 404 pages, inaccessible pages omitted by Pico or
another plugin, Pico-reported YAML parse-error pages and the sitemap endpoint itself are
excluded. Either of these frontmatter entries also excludes a page:

```yaml
Robots: noindex, follow
```

```yaml
Sitemap: false
```

Robot directives are case-insensitive; `none` is also excluded because it means
`noindex, nofollow` ([Google's specification](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag)).
`Sitemap: true` cannot override those exclusions. `Hidden` and sitemap exclusion
are not authentication: protect private material through the server/Pico rules.

The original optional metadata remains available:

```yaml
Sitemap:
  lastmod: 2026-12-03
  changefreq: weekly
  priority: 0.7
```

Otherwise `lastmod` comes from the Markdown file's modification time. Invalid
optional values are omitted; priority is bounded to 0–1. A theme-owned
`sitemap.twig` can override the fallback template. `getSitemap()` retains the
original record shape; the `onSitemap` event can adjust metadata for existing
eligible canonical URLs. It cannot add excluded or invented URLs.

This adaptation does not synthesize robots rules or accept arbitrary extra
URLs from the old plugin's `robots`/`sitemap` configuration arrays. To advertise
the endpoint, retain the current `robots.txt` rules and add a separate line
using your own real public URL, for example:

```text
Sitemap: https://example.org/sitemap.xml
```

A sitemap is discovery metadata, not a guarantee of search indexing.

## Español

Adaptación opcional de **PicoRobots 1.0.0 de Daniel Rudolf**, revisión
`c3929fc58057103080a3daf04c4b22156217aee8`, para API 4 y Twig 3 del fork
independiente Pico Revival. Conserva su autoría y licencia MIT original.
No añade dependencias, no está activo por defecto ni se incluye en el paquete
nativo mínimo.

### Activar

1. Copia esta carpeta completa a `plugins/PicoRobots/` de tu web.
2. Incorpora las reglas de sitemap correspondientes de este fork: Apache
   [`.htaccess`](../../.htaccess), [perfil Nginx](../../tests/deployment/nginx.conf)
   o [router de desarrollo](../../scripts/preview.php). Revisa el cambio y
   conserva las reglas del propietario. Copiar sólo el plugin no actualiza la
   configuración de un servidor antiguo.
3. Añade a `config/config.yml` o `config/PicoRobots.yml`:

```yaml
PicoRobots:
  enabled: true
```

Sustituye una copia local anterior. Un plugin instalado con Composer con la
misma clase tiene prioridad sobre la carpeta local; no dejes activo el paquete
antiguo API 2 de Composer junto a esta adaptación.

Abre `/sitemap.xml` en tu dominio. El adaptador usa el `index.php` existente;
el servidor debe invocarlo internamente, sin exponer otro punto de entrada PHP.
No cambia el núcleo, tema ni Markdown. Para desactivarlo, usa `enabled: false`
o retira la carpeta. Si no hay sitemap, responde 404, sin HTML con estado 200.

Un **`sitemap.xml` estático en la raíz tiene prioridad**. El plugin no escribe
ni borra ese archivo, `robots.txt` o el contenido. Para sustituir a propósito
un XML estático por la generación automática, respalda y retira ese archivo.

### Publicar y excluir

El XML se genera desde el inventario actual de Pico en cada petición: crea,
edita, renombra o borra un Markdown y vuelve a solicitarlo. No hace falta
editar XML, redesplegar ni reiniciar. Usa `application/xml` y `Cache-Control:
no-store`. Incluye páginas EN/ES y páginas sin pareja de traducción.

Usa la URL canónica que Pico entrega al tema: `/?notes%2Fday` sin reescritura,
`/notes/day` con ella y la URL base para inicio. No duplica URL. Ajusta la URL
base real y el modo de rutas en la configuración. Excluye URL fuera de esa base,
incluidas las externas que añada otro plugin.

Excluye páginas ocultas, con segmentos que empiezan por `_` o `.`, 404,
inaccesibles que Pico u otro plugin haya retirado del inventario, páginas con
error de sintaxis YAML anotado por Pico y el propio endpoint. También excluye `Robots: noindex` y
`Sitemap: false` en el frontmatter, aunque se indique `Sitemap: true` junto a
`noindex`. Las directivas no distinguen mayúsculas; `none` también excluye.
Ocultar/excluir no sustituye la protección de material privado en el servidor.

Se mantienen `Sitemap.lastmod`, `changefreq` y `priority` del ejemplo anterior.
Por defecto, `lastmod` es la fecha de modificación del archivo. Los valores
opcionales inválidos se omiten y la prioridad se limita a 0–1. Un `sitemap.twig`
del tema puede sustituir la plantilla. El evento `onSitemap` puede ajustar
metadatos de URL canónicas existentes y elegibles; no añadir URL excluidas o
inventadas.

Esta adaptación no genera `robots.txt` ni interpreta las antiguas listas
`PicoRobots.robots`/`PicoRobots.sitemap` para agregar URL arbitrarias. Conserva
las reglas actuales y añade, si procede, `Sitemap: https://tu-dominio/sitemap.xml`
con tu URL pública real. El sitemap facilita descubrir páginas; no garantiza
su indexación.
