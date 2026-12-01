---
Title: Your website is a folder.
Description: Write Markdown. Keep your files. Publish. Pico is a small independent CMS with no database.
Language: en
Translations:
    en: index
    es: es
Template: home
Kicker: INDEPENDENT PUBLISHING
Deck: Write in Markdown, publish your site, and take your content with you by copying the folder.
BridgeScores:
    - {label: Performance, value: 100}
    - {label: Accessibility, value: 100}
    - {label: Best practices, value: 100}
    - {label: SEO, value: 100}
BridgeLinkLabel: Desktop PageSpeed, 1 Dec 2026
BridgeLink: https://pagespeed.web.dev/analysis/https-pico-gks-es/kp21jhftac8kzpum3iaynh?form_factor=desktop
Stats:
    - {value: '509 KiB', label: Native ZIP}
    - {value: '.md', label: Markdown content}
    - {value: '0', label: Databases}
    - {value: 'MIT', label: Open-source license}
Links:
    - {page: en/install, label: Getting started, description: From a folder to your first page.}
    - {page: manual, label: The handbook, description: Learn on the site you are reading.}
    - {page: en/project, label: The project, description: Independent. Open source. MIT.}
---

<!-- pico-one-command:start -->
<h2 id="pico-one-command">Install Pico in one command</h2>

On Linux with Docker and Docker Compose already installed, run this from an empty directory. Pico will be available at `http://127.0.0.1:8132/` on that machine.

```bash
( pico_installer=$(mktemp) && trap 'rm -f -- "$pico_installer"' EXIT && curl -fsSL 'https://raw.githubusercontent.com/komete4/Pico/0174bdbc90532a99f8f8ef6168cbbd28129179c9/scripts/install-native.sh' -o "$pico_installer" && bash "$pico_installer" )
```

[Requirements, backup and recovery](%base_url%?en/install#pico-one-command)
<!-- pico-one-command:end -->

<div class="home-sections" markdown="1">

<section markdown="1">

## Content sets the pace.

An article, a technical reference, an image or a simple page: one visual
language, room for different kinds of writing. The
[type and layout specimen](%base_url%?en/specimen) exercises the same theme with
real HTML generated from Markdown.

Pico retains its history, original authorship and MIT license. This is an
experimental independent revival. Check your package's manifest, installation
instructions and support scope before using it.

</section>

<section markdown="1">

## Small by design.

Pico turns a folder of Markdown files into a website. You own the words, the
structure and the files. No database. No administration panel. No external
service to render a page.

The handbook is available in English and Spanish. Start with your first Markdown page, then explore templates, plugins and how to maintain your site.

[Read the handbook →](%base_url%?manual)

</section>

</div>
