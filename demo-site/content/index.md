---
Title: Home
Description: Publish Markdown with a small open-source CMS. Learn Pico, keep your files and help an independent experimental continuation.
Language: en
Translations: {en: index, es: es}
---

# Your words. Your files.

Your website is a folder. Pico turns Markdown files into pages on your own PHP
host, without a database, administration panel or mandatory external service.
Write with a text editor, save and refresh. People and external agents work with
the same files; Pico does not call an AI model.

**[Start with Pico](%base_url%?en/what-is-pico)** ·
**[Install a prepared copy](%base_url%?en/install)** ·
**[Publish your first page](%base_url%?en/publish)**

<!-- pico-one-command:start -->
<h2 id="pico-one-command">Install Pico in one command</h2>

On Linux with Docker and Docker Compose already installed, run this from an empty directory. Pico will be available at `http://127.0.0.1:8132/` on that machine.

```bash
( pico_installer=$(mktemp) && trap 'rm -f -- "$pico_installer"' EXIT && curl -fsSL 'https://raw.githubusercontent.com/komete4/Pico/0174bdbc90532a99f8f8ef6168cbbd28129179c9/scripts/install-native.sh' -o "$pico_installer" && bash "$pico_installer" )
```

[Requirements, backup and recovery](%base_url%?en/install#pico-one-command)
<!-- pico-one-command:end -->

## Learn at your own pace

This handbook is built with Pico. Its Markdown, YAML, Twig and local images are
editable examples of the product they explain.

1. **[Learn](%base_url%?en/learn):** files, routes, Markdown, YAML, metadata and
   a first page, with source and rendered examples.
2. **[Reference](%base_url%?en/reference):** configuration, themes, optional
   plugins, SEO and measured performance.
3. **[Maintain your site](%base_url%?en/maintain):** security, backups, migration,
   troubleshooting and working with external agents.
4. **[Editable examples](%base_url%?en/examples):** a project, a journal and
   local resources. Copy and adapt the files.

Use **EN / ES** to read the same chapter in the other language. Spanish chapters
keep their existing addresses; [the Spanish home](%base_url%?es) has its own URL.

## One folder, one website

Each page is an ordinary `.md` file. YAML at the beginning supplies its metadata;
a Twig theme presents the content. Keep your files, back them up and move them
when you change hosts. Git is optional.

![A Markdown file passes through Pico and Twig to become HTML](%assets_url%/manual/file.svg)

The prepared native installation includes all seven runtime libraries. Composer
and build tools are not needed on the destination host. The complete handbook
and optional CabrOS theme are separate packages. Follow the
[installation guide](%base_url%?en/install) to find prepared artifacts and their
checksums, and to check PHP/server requirements for your copy.

## A project with a history

Pico was created by **Gilbert Pellegrom** and developed by **Daniel Rudolf and
the Pico community**. We preserve that authorship, history, MIT license and the
licenses of the libraries it uses.

This is an **independent, experimental continuation**. It does not claim an
official succession or a stable release. Read the [history](%base_url%?en/history),
[project](%base_url%?en/project) and [work journal](%base_url%?en/journal).

## Join the community

Read the [source and roadmap](https://github.com/komete4/Pico/tree/revival), try
a copy, improve an explanation or report a reproducible problem. The
[contribution guide](https://github.com/komete4/Pico/blob/revival/CONTRIBUTING.md)
and [issue forms](https://github.com/komete4/Pico/issues/new/choose) explain how.
Report suspected vulnerabilities through the fork's
[private security channel](https://github.com/komete4/Pico/security/advisories/new).

The [demonstration site](https://pico.gks.es/) shows Pico in use. Evaluate each
package using its own manifest and documented support scope; a public
installation does not establish a stable release or completed beginner testing.

## What we are checking

- Installation, publication and restoration with understandable file workflows.
- Navigation, mobile reading and keyboard access without product JavaScript.
- Compatibility, reproducible packages, protected private files and rollback.

Automated checks do not replace observed beginner use, actual browser zoom or
assistive-technology testing. Use a separate copy when evaluating changes and
keep private drafts outside the published tree.
