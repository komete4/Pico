---
Title: SEO in Pico
Description: Titles, descriptions, routes, canonical URLs and robots without assigning theme or server responsibilities to the core.
Language: en
Translations:
  en: "en/reference/seo"
  es: "referencia/seo"
---

# Make a page understandable.

In Pico, SEO starts with writing a useful page and giving it a stable address.
Metadata helps describe it; it does not guarantee indexing, rankings or a
particular search-result appearance. Separate what the core prepares from
what the theme actually prints and what your server configures.

## Title and description

This front matter uses keys recognized by the core:

```yaml
Title: How to publish a page in Pico
Description: Create a Markdown file, add its metadata and check the page on your hosting.
```

The native and `lab` themes put `Title` in the HTML `title` element alongside
`site_title`, and `Description` in a `meta name="description"` tag when present.
The description does not automatically become the first visible paragraph.
Also write a clear main heading in the article and organize sections with
`##` and `###`.

Check the source of the page delivered by the server: YAML metadata has no
effect if a custom theme never prints it. Avoid copying the same title and
description to every page.

## URLs and links

`content/en/guide/first-step.md` defines a route. You can change the title without
renaming the file; renaming changes its address. Choose simple hyphenated names
and link with Pico's markers. This portable link is
<code>&#37;base_url&#37;?en/learn/first-page</code>.

`rewrite_url: true` lets Pico generate pretty URLs once the server already has
the necessary rules. It is not an automatic redirect of every URL variant.
When changing published routes, prepare server HTTP redirects or a specific
implementation and check their destinations. Avoid deleting useful pages
while leaving links that return 404.

## Canonical URLs and robots

The core calculates each page's URL. A `link rel="canonical"` tag is the theme's
or an extension's responsibility. The minimal native theme does not add one;
this handbook's `lab` theme prints it for valid pages using their generated
URLs. It omits it on the 404 page. A basic implementation is:

```twig
{% if current_page and current_page.content is defined %}
<link rel="canonical" href="{{ current_page.url }}">
{% endif %}
```

It requires a correct `base_url`. Do not emit the home page's canonical as a
universal answer for nonexistent URLs. A canonical identifies the preferred
address; it does not replace redirects or repair links. Checking `content`
distinguishes a served page from a reserved route that may exist in `pages`
but return 404 content.

```yaml
Robots: noindex, nofollow
```

`Robots` is a core key and both themes print it as `robots` metadata. It can
be useful for a test page or a 404. It does not protect content or make a site
private. Use server access control for a laboratory that must not be public.
A `robots.txt` is a separate public file maintained manually; do not put secret
paths in it expecting them to become inaccessible.

## Sitemap and editorial index

To publish a sitemap that follows Markdown edits, install [PicoRobots](https://github.com/komete4/Pico/blob/revival/plugins/PicoRobots/README.md) from the `revival` branch and configure its routing. A static `sitemap.xml` at the site root takes precedence. The plugin excludes hidden pages and pages marked `Robots: noindex` or `Sitemap: false`.

The [editorial `llms.txt`](https://github.com/komete4/Pico/blob/revival/cabros-demo/manual/llms.txt) is a short, hand-edited list of English and Spanish installation and first-page guides. New editorial builds on `revival` include it at the site root. Both additions came after the published beta. See [optional plugins](%base_url%?en/reference/plugins) for the other extensions.

## What is not included

RSS/Atom feeds, Open Graph cards and structured data require a template, an external process or an extension that generates them. If you add `og_image` in YAML, your theme must read it and emit the corresponding HTML.

Images need useful alternative text in Markdown and reasonable dimensions;
check that their URLs work. Before publishing, follow internal links, review
pages without descriptions and open an invented route: it must return HTTP
404, not a home page with status 200. These checks improve the site without
adding an external service.
