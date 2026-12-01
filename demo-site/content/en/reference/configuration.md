---
Title: Configuration
Description: Configure the URL, theme, dates, content and Twig with real options from the revival core.
Language: en
Translations:
  en: "en/reference/configuration"
  es: "referencia/configuracion"
---

# One file for the site.

`config/config.yml` contains decisions affecting every page. An article's
metadata describes that article; changing `Title` in Markdown does not change
the site's global name. Save both as UTF-8 text and keep a copy of the working
configuration file.

## A small starting point

For a new installation using the native theme, a complete example is:

```yaml
site_title: My journal
base_url: https://example.org/
rewrite_url: false
debug: false
timezone: Europe/Madrid
language: en
date_format: 'php:d/m/Y'
theme: default
twig_config:
    autoescape: html
    debug: false
    cache: false
```

Replace the address with the real one, including a trailing slash and any
subdirectory. `rewrite_url: false` generates links such as `?hello`. Use `true`
when you have verified server rewriting; this option does not install Apache
or Nginx rules. Private-file protection is necessary in both cases. An explicit
`base_url` also avoids relying on address headers sent by a visitor or proxy.

This demo uses `theme: lab`, which needs `themes/lab/` and retains
`themes/default/style.css`. `language` is an option these themes use for the
HTML `lang` attribute; setting it does not translate articles or create language
versions. `timezone` affects dates. `locale` exists, but does not translate
the DateTime formatter's English names: see
[metadata and dates](%base_url%?en/learn/metadata-and-dates).

## Content and ordering

These are core options:

```yaml
content_dir: content/
content_ext: .md
assets_dir: assets/
pages_order_by: alpha
pages_order: asc
content_config:
    extra: true
    breaks: false
    escape: false
    auto_urls: true
```

You can normally omit the paths. `content_ext` changes which extension is
discovered; it does not convert Word documents. Ordering accepts `alpha`,
`date` or `meta`, and `asc` or `desc`. To sort by custom metadata:

```yaml
pages_order_by: meta
pages_order_by_meta: order
pages_order: asc
```

Then add `order: 10`, `order: 20` and so on to the pages' front matter. The
theme decides which pages to display and how to group the menu; sorting
`pages` does not itself create navigation levels.

`extra` enables Markdown Extra. `breaks` controls line breaks; `auto_urls`
controls automatic links. `escape` escapes article HTML, but does not turn
the engine into a safe filter for anonymous submissions.

## Twig and custom settings

`twig_config.strict_variables: true` helps detect missing variables during
development. It can expose assumptions in a theme that previously produced
empty values; test it in a copy. A Twig cache needs a private writable path
outside the published directory, such as an absolute path prepared by the
administrator. The cache compiles templates; it does not avoid reading all
pages. To start, `cache: false` keeps the installation free of server writes.

A custom key such as `motto: Your words. Your files.` is available to Twig as
`config.motto`; the core assigns it no special function. Do not store passwords
here: the theme receives the configuration.

## How files are combined

The core loads `config.yml`, followed by other `config/*.yml` files, preserving
already defined values. PHP `setConfig()` has earlier priority. Combining these
options is shallow: one map is not recursively merged with another file. For a
first site, keep one definition of each key and edit a single `config.yml`.

The [repository's commented template](https://github.com/komete4/Pico/blob/revival/config/config.yml.template)
lists more options. After each adjustment, check the home page, a nested page,
a date and a nonexistent URL. If something fails, restore the previous file
and follow [troubleshooting](%base_url%?en/maintain/troubleshooting).
