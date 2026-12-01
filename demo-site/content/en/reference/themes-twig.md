---
Title: Twig themes
Description: Create an API 4 template, understand Pico's variables and filters, and preserve HTML escaping.
Language: en
Translations:
  en: "en/reference/themes-twig"
  es: "referencia/temas-twig"
---

# The theme provides the frame.

Pico converts Markdown to HTML and passes that content to Twig. The template
decides where the title, navigation and footer go. CSS controls their
appearance. Editing a theme requires HTML and some Twig; you do not need to
learn either to write articles.

## Your first template

Work in a local copy. Create `themes/my-theme/pico-theme.yml`:

```yaml
api_version: 4
```

Then create `themes/my-theme/index.twig`:

```twig
<!doctype html>
<html lang="{{ config.language|default('en') }}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{{ meta.title }} · {{ site_title }}</title>
  {% if meta.description %}
  <meta name="description" content="{{ meta.description }}">
  {% endif %}
</head>
<body>
  <a href="#content">Skip to content</a>
  <header><a href="{{ base_url }}/">{{ site_title }}</a></header>
  <main id="content" tabindex="-1">{{ content }}</main>
</body>
</html>
```

Set `theme: my-theme` in that copy's configuration. Keep
`twig_config.autoescape: html`. This example displays real content, but does
not yet include the `lab` theme's menu, CSS or accessibility review. You can
start from `lab` to preserve those pieces rather than rebuilding them.

Expressions such as `{{ ... }}` display values; `{% ... %}` controls conditions
and loops. An article's Markdown is not executed as a Twig template. A page
with `Template: card` selects `card.twig` inside the active theme; create that
template rather than supplying a path to any arbitrary file. The
[official Twig reference](https://twig.symfony.com/doc/3.x/templates.html)
explains the general syntax.

## Data supplied by this core

| Variable | Contents |
| --- | --- |
| `content` | Prepared HTML for the current article |
| `meta` | Current metadata, including keys such as `title` and `description` |
| `config`, `site_title` | Configuration and site name |
| `pages` | Pages indexed by ID, with `id`, `url`, `hidden` and `meta` |
| `current_page` | Current page data; it may be absent on a 404 |
| `previous_page`, `next_page` | Neighboring pages according to structure and order |
| `base_url`, `assets_url` | Base addresses without a trailing slash in Twig |
| `theme_url`, `themes_url`, `plugins_url` | Asset addresses |
| `version` | Internal core version; it does not certify a fork release |

A simple menu loops over visible pages:

```twig
<nav aria-label="Pages"><ul>
{% for item in pages %}
  {% if not item.hidden %}
  <li><a href="{{ item.url }}"{% if current_page and item.id == current_page.id %} aria-current="page"{% endif %}>{{ item.title }}</a></li>
  {% endif %}
{% endfor %}
</ul></nav>
```

For a larger website, group by branches; `pages('en/learn')` gets that section's
direct children. `page('en/learn/yaml')` returns a page's data by ID. An index
page retains the ID `en/learn/index`, even when its URL ends in `/en/learn/`.

## Real filters and trust

`'en/learn/yaml'|link` constructs a page URL. `url` substitutes Pico URL markers.
`sort_by(['meta', 'order'])` sorts by a nested key. `markdown` interprets a
string as Markdown; to insert another page's content, use
`'en/examples/project'|content`, which prepares its markers and caches the
parsed result.

`content`, the `content` filter and `markdown` produce trusted HTML. Do not add
`|raw` to titles or descriptions to fix characters: escaping protects their
HTML context. A theme and Markdown containing HTML require trusted authors.
Do not accept an arbitrary supplied URL as a destination without validating
its scheme either; escaping quotation marks does not make every URL safe.

The exact contract is in
[Pico.php](https://github.com/komete4/Pico/blob/revival/lib/Pico.php) and
[PicoTwigExtension.php](https://github.com/komete4/Pico/blob/revival/lib/PicoTwigExtension.php).
Check mobile, keyboard, 404 and metadata behavior after modifying a template.
