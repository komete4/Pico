---
Title: A page to read and test
Description: Real typography, an image, quotations, code and tables for evaluating the CabrOS theme.
Author: Pico demo
Date: 2026-11-30
Language: en
Translations:
    en: en/specimen
    es: specimen
---

# A page to read and test.

This page combines real Markdown formats. It is a public, fictional content
sample, with no personal data or references to private operations.

## From text to document

A good page starts with a clear idea. Headings provide structure; paragraphs
leave room to think. **Hierarchy matters** as much as type size. A note can
include *emphasis*, an [internal link](%base_url%?en/learn/markdown) or a snippet
such as `content/index.md`.

> Publishing should feel like saving a file. Design helps people find
> information, then makes room for the words.

![A Markdown file passes through Pico and Twig to become HTML](%assets_url%/manual/file.svg)

### A short path

1. Write a title that explains the content.
2. Organize the text into paragraphs and sections.
3. Check links and reading on a narrow screen.

## Code with its own space

```yaml
site_title: My journal
theme: cabros
language: es
timezone: Europe/Madrid
date_format: 'php:d/m/Y'
```

The bilingual profile deliberately keeps Spanish as the fallback for unmarked
owner content. Each shipped English page declares `Language: en` itself.

```twig
{% for page in pages %}
    {% if not page.hidden %}
        <a href="{{ page.url }}">{{ page.title }}</a>
    {% endif %}
{% endfor %}
```

A long line stays inside its block without widening the whole page:

```text
content/en/reference/a-long-route-that-tests-horizontal-scrolling-in-the-code-block-without-breaking-reading-in-the-rest-of-the-document.md
```

## Reference table

| Part | File or location | Purpose | New dependencies | Publication |
|:--|:--|:--|--:|:--|
| Content | `content/index.md` | Document text and metadata | 0 | The next request |
| Theme | `themes/cabros/index.twig` | Semantic structure and navigation | 0 | Normal configuration |
| Design | `themes/cabros/style.css` | Typography, grid, light and dark | 0 | Local CSS file |
| Settings | `config/config.yml` | Address, language and theme selection | 0 | Site configuration |

The table keeps all its columns. On a narrow screen it can scroll horizontally
within its own space.

## More levels, the same orientation

The [note inside a nested section](%base_url%?en/specimens/notes/nested) checks
navigation beyond two levels. None of these pages needs JavaScript to be read
or navigated.
