<h1 align="center">Pico.</h1>

<h3 align="center">The little CMS for the AI era.</h3>

<p align="center">Your website is a folder.<br>Write Markdown. Keep your files. Publish on your own host.</p>

<p align="center">
  <a href="https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1"><strong>Download 0.1.0-beta.1</strong></a> &nbsp;·&nbsp;
  <a href="https://pico.gks.es/">Read the handbook</a> &nbsp;·&nbsp;
  <a href="https://pico.gks.es/?es" lang="es">Leer el manual</a>
</p>

<p align="center"><sub>Open source · MIT · Independent & experimental</sub></p>

<div align="center">
  <table>
    <tr>
      <td align="center" valign="top" width="25%"><h2>1.6 MB</h2></td>
      <td align="center" valign="top" width="25%"><h2>7</h2></td>
      <td align="center" valign="top" width="25%"><h2>0</h2></td>
      <td align="center" valign="top" width="25%"><h2>0</h2></td>
    </tr>
    <tr>
      <td align="center"><sub>Native install¹</sub></td>
      <td align="center"><sub>Runtime libraries</sub></td>
      <td align="center"><sub>Databases</sub></td>
      <td align="center"><sub>Native theme scripts</sub></td>
    </tr>
  </table>
</div>

<p align="center"><sub>¹ Rounded from 1,642,469 installed bytes in the frozen M005 build, excluding the separate manual and optional themes. <a href="docs/revival/STATUS.md#measured-artifacts">Measurement & scope</a>.</sub></p>

## CabrOS · optional theme preview

An editorial theme for articles, personal sites and the complete Pico handbook.
Black and white, system fonts, hierarchical navigation and automatic light/dark
appearance. Select it with `theme: cabros`; the native package keeps its current
default theme. CabrOS was integrated through
[PR #12](https://github.com/komete4/Pico/pull/12) and remains optional.

<p align="center">
  <a href="docs/revival/CABROS.md"><img src="docs/revival/images/cabros/cabros-github.jpg" alt="Authentic CabrOS browser captures: light and dark home pages, the Spanish handbook, code and tables, and mobile navigation." width="1000"></a>
</p>

[Preview and evidence](docs/revival/CABROS.md) ·
[Install the optional theme](themes/cabros/README.md) ·
[Capture provenance](docs/revival/images/cabros/captures.json)

## The native starter

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/native-home-dark.webp">
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/native-home-light.webp">
    <img src="docs/assets/native-home-light.webp" alt="Pico's current native welcome page: A small home for your words, with Home, Publish and Markdown navigation." width="800">
  </picture>
</p>

<p align="center"><sub>The default native theme, captured in a real browser during CI. <a href="docs/assets/README.md">Image sources</a>.</sub></p>

## Small by design

Pico turns Markdown files into a website with a lightweight PHP engine and a
theme. No database, account or administration panel to set up.

- **Write, save, publish.** Edit a file and refresh. The installed site needs no build step.
- **Keep your content.** Back up, move or version ordinary files. Git is optional.
- **Make it yours.** YAML metadata, Twig themes and optional plugins leave room to grow.
- **Work with your tools.** People and external AI agents edit the same files. Pico needs no model, API key or AI service.

For personal sites, documentation, project pages, journals and small knowledge bases.
The native theme uses local CSS and system fonts, with light/dark support and no JavaScript.

## One file. One page.

Create `content/hello.md`:

```markdown
---
Title: Hello
Description: My first page with Pico.
---

# Hello, world.

I just published a page.
```

**Save. Refresh. Done.** Open `?hello` (or `/hello` with URL rewriting configured).
The native theme adds visible pages to navigation.

## Start publishing

On Linux with Docker Compose, [install Pico in one command](docs/revival/ONE-COMMAND.md) · [Instalar en un comando](docs/revival/UN-COMANDO.md).

For Coolify 4.7.10, see the verified [English](docs/revival/COOLIFY.md) and [Spanish](docs/revival/COOLIFY-ES.md) deployment and recovery guides.

1. **[Download the prepared beta](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1)** or **[build one from source](docs/revival/BUILD.md)**.
2. Set your public `base_url` and verify [server protection](docs/revival/DEPLOYMENT.md).
3. Edit `content/index.md`, then add your own pages.

Requires **PHP 8.3–8.5 with DOM and native mbstring**. Git, Python and Composer
are build tools, not requirements of the installed site.

[Installation guide in English](https://pico.gks.es/?en%2Finstall) · [Guía de instalación en español](https://pico.gks.es/?instalar) · [Editable handbook sources](demo-site/README.en.md)

> **Experimental.** The public beta is available for evaluation.
> Evaluate on a copy; production use is not recommended. Human usability,
> assistive-technology and real-site pilot checks remain open.

Content authors, themes and plugins must be trusted: Pico is not an HTML sanitizer.
Keep private drafts outside the published tree. Existing sites should follow
[migration and rollback](docs/revival/MIGRATION.md), including the
[date-format migration](docs/revival/DATES.md) and historical theme/plugin profile.

## Optional extensions on `revival`

The published beta ZIPs predate these additions. Install each plugin from the
development branch in a copy of your site.

- [Pico Search](plugins/PicoSearch/README.md) searches handbook pages in the reader’s language.
- [Pico Tags](plugins/PicoTags/README.md) selects posts by tag. [Pagination](plugins/Pagination/README.md) splits an ordered collection into pages. Use them together to browse a tag archive or install either one on its own.
- [PicoRobots](plugins/PicoRobots/README.md) generates a sitemap from public pages. The [editorial `llms.txt`](cabros-demo/manual/llms.txt) is a separate, hand-edited index of installation and publishing guides.

## Project & origins

The December 2026 milestone is complete. Maintenance follows reported issues and
concrete needs from sites using Revival. [Current status and roadmap](ROADMAP.md#current-position).

[Status & evidence](docs/revival/STATUS.md) · [Roadmap](ROADMAP.md) ·
[Changes](docs/revival/CHANGES.md) · [Contribute](CONTRIBUTING.md) · [Security](SECURITY.md)

Development continues in [`revival`](https://github.com/komete4/Pico/tree/revival).
This is an independent continuation, with no official succession or stable support claimed.

Pico was created by Gilbert Pellegrom and developed by Daniel Rudolf and the
Pico community. We preserve the [MIT license](LICENSE.md), authorship,
[historical changelog](CHANGELOG.md) and
[original README with the upstream end-of-life notice](docs/revival/history/UPSTREAM-README.md).
