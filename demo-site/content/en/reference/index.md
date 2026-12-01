---
Title: Reference
Nav: Reference
Description: Configuration, Twig themes, plugins, SEO and performance in the Pico installation running this handbook.
Language: en
Translations:
  en: "en/reference/index"
  es: "referencia/index"
---

# Understand the pieces.

Once you have published a page, you can adjust the site without turning it
into a different platform. This reference describes the independent `revival`
line: historical Pico instructions may refer to another PHP version, API or
theme.

| I want to change… | Where to start |
| --- | --- |
| Address, language, dates and ordering | [Configuration](%base_url%?en/reference/configuration) |
| HTML, navigation and appearance | [Twig themes](%base_url%?en/reference/themes-twig) |
| Engine behavior | [Plugins and compatibility](%base_url%?en/reference/plugins) |
| How a page is presented to search engines | [SEO](%base_url%?en/reference/seo) |
| Package size and recorded measurements | [Performance](%base_url%?en/reference/performance) |

Content remains in `content/`, configuration in `config/`, and HTML/CSS in
`themes/`. A PHP plugin has more power than an article. Before mixing those
layers, make a backup and change one thing. You will then know which change
produced the result.

This handbook is also an example: open its Markdown files and `lab` theme,
compare a file with the page and reuse what you need while preserving the
license. [Everyday maintenance](%base_url%?en/maintain) explains how to do that
with a backup, review and a way back.
