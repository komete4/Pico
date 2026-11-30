# Pico.

**The little CMS for the AI era.**

A tiny flat-file CMS. Write Markdown, save a file, open your website.
No database. No mandatory admin panel. Your content stays yours.

[Get started](distribution/site/INSTALL.md) · [Handbook](docs/revival/README.md#handbook--use-pico) · [Development](docs/revival/README.md#development--maintain-pico)

> **Independent revival · Experimental · MIT licensed.** This is the
> `komete4/Pico` continuation, not an official upstream release. A prepared
> evaluation package can be built from source; there is no public beta download yet.

## One file. One page.

Create `content/hello.md` in any plain text editor and save it as UTF-8:

```markdown
---
Title: Hello
Description: My first page with Pico.
---

# Hello, world.

I just published a page.
```

Open `?hello` on your Pico site (or `/hello` with configured URL rewriting).
Change the text, save and refresh. The native theme adds visible pages to navigation.

```text
content/
├── index.md          Home
├── hello.md          A page
└── notes/
    ├── index.md      A section
    └── first.md      A nested page
```

Pico reads Markdown, understands its YAML metadata and renders it through a Twig
template. The files are the interface. Edit them by hand, with Git or with an
external AI agent. Pico needs no AI account, model, API key or writing service.

## Small by design

| | |
| --- | --- |
| **~1.6 MB** | Installed native package in recorded M003 measurements |
| **7 libraries** | Locked PHP dependencies |
| **0 databases** | Content lives in ordinary files |
| **0 product scripts** | Native theme uses local CSS and system fonts |

See [the measured artifacts](docs/revival/STATUS.md#measured-artifacts) for source,
size and scope. Themes and plugins are optional ways to extend the experience;
no external service or compilation step is required to publish on an installed
site.

## Get started

**Already have a prepared candidate ZIP?** Use PHP 8.3–8.5 with native DOM and
mbstring. Extract into a new, restricted site directory, configure the public
address, verify server protection, then open the site and edit a file.
[Installation in three steps](distribution/site/INSTALL.md) explains how.

**Need to build the package?** The [build guide](docs/revival/BUILD.md) covers Git,
Python, Composer, checksums and a local preview. Those build tools are not needed
on the prepared site's host. There is no recovery release to download yet.

**Already use Pico?** Read [migration and rollback](docs/revival/MIGRATION.md)
before upgrading. PHP requirements, parser behavior and custom
[date formats](docs/revival/DATES.md) have changed. Historical themes/plugins
require their own compatibility checks.

Keep authors, themes and plugins trusted, and private drafts outside the
published directory. Configure [webserver protection](docs/revival/DEPLOYMENT.md)
before making the site public.

## Explore

- [Handbook](docs/revival/README.md#handbook--use-pico) — installation, files,
  publishing, metadata, dates and migration.
- [Pico Lab](demo-site/README.md) — Spanish evaluation site, itself built with
  Pico. Its source is included; no hosted demo is claimed.
- [Development](docs/revival/README.md#development--maintain-pico) — architecture
  evidence, builds, tests and contribution guidance.
- [Roadmap](ROADMAP.md) · [Status](docs/revival/STATUS.md) ·
  [Changes](docs/revival/CHANGES.md) · [Security](SECURITY.md)

## A little project with a history

Pico was created by Gilbert Pellegrom and developed by Daniel Rudolf and the Pico
community. This independent effort continues its original small, file-first
philosophy, preserving the [MIT license](LICENSE.md), authorship and history.
Read the [historical upstream README and end-of-life notice](docs/revival/history/UPSTREAM-README.md)
and [historical changelog](CHANGELOG.md).

We are not claiming official succession or stable support. Human usability,
real-site adoption and reporting intake are still open; see
[status and beta readiness](docs/revival/BETA.md).
Development targets `revival`; see [how to contribute](CONTRIBUTING.md).
