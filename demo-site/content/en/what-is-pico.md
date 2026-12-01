---
Title: What is Pico
Description: What a file-based CMS does, when Pico fits and which tasks you will need to handle elsewhere.
Nav: What it is
Language: en
Translations:
    en: en/what-is-pico
    es: que-es-pico
---

# A directory can be a website.

Pico is a file-based content management system, or CMS. Content lives in
readable text inside `content/`. The engine is written in PHP; it reads those
files, interprets their metadata and generates HTML through a Twig template.
It requires no database and includes no administration screen.

## What happens during a visit

When you open an address, the server runs `index.php`. Pico finds the matching
content file, separates its YAML header from the text, applies Markdown and
hands the result to the theme. The browser receives HTML and CSS. Markdown
files should not be downloadable directly: the server must protect sources,
configuration and libraries.

It is not a static-site generator: in the installation described here, PHP
participates in every page request. Nor is it a collaborative editor. If two
people overwrite the same file while uploading, Pico does not resolve that
conflict.

## Three parts you can recognize

| Part | Example | What it determines |
| --- | --- | --- |
| Content | `content/hello.md` | What you say and the page's metadata |
| Configuration | `config/config.yml` | Site address, theme and engine options |
| Presentation | `themes/lab/index.twig` | HTML, navigation, dates and SEO tags |

Public images and documents belong in `assets/`. The libraries in `vendor/`
interpret Markdown, YAML and Twig. Publishing a page does not require editing
them. A plugin is optional PHP code: it extends the engine and deserves a
different review from a sentence or an image.

## Who may find it useful

It fits a manual, project website, personal site or moderate collection of
pages you maintain with an editor. You can copy the site, keep versions and
work on your text offline. A team can also use Git to review changes, although
Git is not required to get started.

The cost of that simplicity is learning a few conventions: save as UTF-8,
respect YAML indentation, choose addresses and upload files to prepared hosting.
Content is portable, but an old Twig template or plugin does not become compatible
just because you copy its directories.

## What you need to handle separately

The package does not provide accounts, editorial permissions, e-commerce,
forms that submit data, full-text search, analytics, comments, scheduled
publication or browser-based image uploads. A future date does not schedule
publication. It includes no AI either: a person or external agent can write
files, and Pico displays the result.

Those features may require a theme, plugin or external service. Before adding
them, consider maintenance and privacy. A transactional catalog or a team that
needs permissions and simultaneous editing may be better served by another
product. No speed or capacity comparison applies to every website.

## Pico and Grav as ways of working

Both belong to the file-based CMS family. Grav has its own configuration,
theme and extension model; its administration interface is an optional
component of its ecosystem. Pico's approach here is narrower: edit text,
use a theme and publish files. We did not benchmark Grav in these tests and
do not claim that Pico is faster, safer or smaller than a particular current
installation. To compare your own case, build the same website with the
features you need and measure the time spent maintaining it too. The
[official Grav documentation](https://learn.getgrav.org/2/basics/what-is-grav)
describes its approach.

Continue with [installation](%base_url%?en/install), or go straight to
[the file structure](%base_url%?en/learn/files-and-routes).
