---
Title: Troubleshooting
Description: Check paths, extensions, YAML, dates, CSS and server protection without guessing or exposing internal errors.
Language: en
Translations:
  en: "en/maintain/troubleshooting"
  es: "cuidar/diagnostico"
---

# Start with what you can observe.

Record the URL you opened, what you expected and what happened. A server error,
a 404 page, a broken image and a correct page with the wrong title are different
problems. Change one thing and check the same URL again; restoring a known
configuration often explains more than trying random options.

## The home page does not open

Confirm that the document root points to the extracted `pico/` containing
`index.php`, rather than its parent directory or the complete repository. Check
PHP 8.3–8.5, DOM and mbstring in the hosting panel. The prepared ZIP includes
`vendor/`; GitHub's automatic source-code ZIP is not that installation package.

If every Apache request returns 403, review the modules and allowed directives
with the administrator. The supplied rules fail closed when `mod_rewrite` is
missing. Do not remove protection to make the home page appear. For a 500
response, consult the private PHP and server logs; keep stack traces and
internal paths away from visitors.

## A page is missing or absent from the menu

Check the exact path in `content`, capitalization and the `.md` extension, not
`.md.txt`. A directory with `index.md` represents its section; do not also create
a file with the same name expecting two independent routes. Use
`?folder/page` to check a route before you have verified pretty URLs.
`rewrite_url` only changes how Pico generates links.

A name beginning with `_` anywhere in its path is not served as a normal page.
A normal file with `Hidden: true` remains accessible by URL, even if the theme
omits it from the menu. Section navigation may place a page within its own
level rather than adding it to the header. Check both the route and the
template before attributing the problem to the engine.

## YAML or dates fail

The block starts on the first line and closes with another `---` line. Use
spaces, check indentation and duplicate keys, and quote text containing `: `.
`debug: false` is a boolean; `debug: 'false'` is a string and the core rejects
it. See the [YAML tutorial](%base_url%?en/learn/yaml).

Dates require valid values and a format such as `date_format: 'php:d/m/Y'`.
Replacing a month name or removing `%` from an old format is not enough.
`Time` is a Unix integer, not a numeric string. An incorrect date on another
page can surface while navigation is built: the core diagnostic identifies
that file. Invalid YAML on a page you did not request can be recorded as
`YAML_ParseError`; review every article.

## Broken CSS, images and links

Check the complete `base_url`, including its scheme and any subdirectory, and
make sure it does not still point to localhost or a different public address.
Twig asset URLs have no trailing slash. The `lab` theme needs both its own CSS
and `themes/default/style.css`. Images belong in `assets/`; check filenames
and capitalization, especially when moving from Windows to Linux.

Look at the URL the browser is trying to load. Granting write permission does
not fix a missing file. If you use caching, rule out an old browser, proxy or
template response before repeating the change.

## Prepare a useful report

Record the candidate commit or manifest, ZIP hash, PHP version, server, theme
and plugins. Add minimal steps, expected and actual results, the HTTP status
and a snippet without private data. Reproduce the problem in a copy with
invented content if the site contains sensitive information.

Consult [the project's status and contact routes](%base_url%?en/project) before
sending the report. The fork's bug/testing forms and private security channel
were verified in M005; the maintenance record separates that verification
from branch protections that remain pending. Do not send revival problems
to the original authors.
