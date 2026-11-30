<h1 align="center">Pico.</h1>

<p align="center"><strong>The little CMS for the AI era.</strong></p>

<p align="center">Your website is a folder.<br>Write Markdown. Keep your files. Publish on your own host.</p>

<p align="center">
  <a href="distribution/site/INSTALL.md"><strong>Get started</strong></a> &nbsp;·&nbsp;
  <a href="docs/revival/README.md#handbook--use-pico">Handbook</a> &nbsp;·&nbsp;
  <a href="demo-site/README.md">Explore Pico Lab</a>
</p>

<p align="center"><sub>Open source · MIT · Independent experimental revival</sub></p>

Pico turns ordinary Markdown files into a website. No database to set up.
No mandatory administration panel. No proprietary content format. Just your
files, a lightweight PHP engine and a theme.

<p align="center"><sub>From the original project: Pico 2.1 with its historical theme.</sub></p>

[![Historical Pico 2.1 welcome page in the original turquoise theme; not the current revival theme](https://picocms.github.io/screenshots/pico-21.png)](https://github.com/picocms/picocms.github.io/blob/master/screenshots/pico-21.png)

<p align="center"><sub>Original Pico project screenshot, shown temporarily as historical context. The current revival ships a different native theme; a new screenshot will accompany its visual refresh.</sub></p>

## Small by design

| **~1.6 MB** | **7** | **0** | **0** |
| :---: | :---: | :---: | :---: |
| Native installed package¹ | Runtime libraries | Databases | Native-theme scripts |

¹ Recorded M003 measurement, not a universal package-size or performance claim.
[See the measurements and test scope.](docs/revival/STATUS.md#measured-artifacts)

- **Write, save, publish.** Markdown files are your pages. No mandatory build
  step or publishing dashboard on the installed site.
- **Keep your content.** Copy, back up, move or version your files with tools
  you already use. Git is optional.
- **Make it yours.** YAML metadata and Twig themes separate content from
  presentation. Extend the engine with optional plugins.
- **AI-friendly by nature.** People and external agents edit the same files.
  Pico itself needs no model, API key or AI service.
- **Light on the browser.** The native theme uses local CSS, system fonts and
  light/dark color preferences, without client-side scripts.

Personal websites, documentation, project pages, journals and small knowledge
bases are natural fits. Pico is not a visual page builder, a SaaS platform
or an anonymous multi-user publishing service.

## One file. One page.

Create `content/hello.md` in a text editor:

```markdown
---
Title: Hello
Description: My first page with Pico.
---

# Hello, world.

I just published a page.
```

**Save. Refresh. Done.** Open `?hello` (or `/hello` when URL rewriting is
configured). The native theme adds visible pages to navigation.

```text
content/
├── index.md          Home
├── hello.md          A page
└── notes/
    ├── index.md      A section
    └── first.md      A nested page
```

Pico reads the Markdown and YAML metadata and renders the result through a Twig
template. You write the content; the engine takes care of displaying it.

## Start publishing

| | |
| --- | --- |
| **[Install Pico](distribution/site/INSTALL.md)** | Already have a prepared ZIP? Extract, configure, verify protection, then edit a page. |
| **[Build a candidate](docs/revival/BUILD.md)** | Prepare a verified local archive from source. Git, Python and Composer are build tools, not installed-site requirements. |
| **[Read the handbook](docs/revival/README.md#handbook--use-pico)** | Learn publishing, routes, metadata, configuration, migration and deployment. |
| **[Explore Pico Lab](demo-site/README.md)** | A real Spanish reference site built with Pico, with [editable pages](demo-site/content) and a [separate manual package](demo-site/INSTALAR.md). |
| **[Try CabrOS](themes/cabros/README.md)** | An optional monochrome API 4 theme with a [working manual demo](cabros-demo/README.md). The native default remains unchanged. |

The tested PHP range is **8.3–8.5** with native DOM and mbstring.
There is no public recovery beta or release download yet. Use the candidate
for evaluation, and configure [server protection](docs/revival/DEPLOYMENT.md)
before exposing a site. Content authors, themes and plugins must be trusted;
Pico is not an HTML sanitizer. Keep private drafts outside the published tree.

Existing Pico sites should follow [migration and rollback](docs/revival/MIGRATION.md),
including the [date-format migration](docs/revival/DATES.md) and separate
historical theme/plugin compatibility profile.

## Built to stay small

This is an independent effort in `komete4/Pico` to continue Pico's original
file-first philosophy. We have recovered modern PHP compatibility, a tested
native package and reproducible builds, and are preparing the first experimental
beta. Human usability, real-site adoption and contributor intake remain open.

[Status](docs/revival/STATUS.md) · [Roadmap](ROADMAP.md) ·
[Changes](docs/revival/CHANGES.md) · [Development](docs/revival/README.md#development--maintain-pico) ·
[Contribute](CONTRIBUTING.md) · [Security](SECURITY.md)

Pico was created by Gilbert Pellegrom and developed by Daniel Rudolf and the
Pico community. We preserve its [MIT license](LICENSE.md), authorship, the
[historical changelog](CHANGELOG.md) and the
[original README and upstream end-of-life notice](docs/revival/history/UPSTREAM-README.md).
No official succession or stable support is claimed. Development targets
`revival`.
