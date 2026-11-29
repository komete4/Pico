# Pico · independent revival

Publish Markdown. Keep your files.

Pico renders a folder of Markdown pages with YAML metadata and Twig templates.
This is the **experimental, independent continuation in `komete4/Pico`**.
It preserves Pico's history and MIT license. No official handover has been agreed,
and this work is not a stable release.

[Documentation](docs/revival/README.md) · [Current evidence](docs/revival/STATUS.md) ·
[Roadmap](ROADMAP.md) · [Contribute](CONTRIBUTING.md)

## Where we are

`revival` integrates M003 at **`b506788`**, after M002 `b920cec`.
The prepared package includes a native API 4 theme and seven locked libraries.
PHP **8.3, 8.4 and 8.5**, archive installation, publishing/restore, theme and
Apache/Nginx/proxy checks pass on that exact accepted head. See the
[commit-bound results and metric sources](docs/revival/STATUS.md).

The first observed beginner session, actual browser zoom/editor observations,
real-site adoption and working default-branch reporting intake remain open.
No recovery beta, tag, release or deployment has been published by these missions.
Use the candidate for evaluation; production acceptance has not been established.
The [roadmap](ROADMAP.md) is the only ordered backlog.

## Keep it small

- Readable files first. A text editor is enough to write a page.
- No mandatory database, administration interface, account, build step or service
  on the installed site. No product JavaScript or remote fonts in the native theme.
- People and external AI tools use the same Markdown files. Pico calls no model,
  holds no AI keys and adds no writing API.
- Keep existing libraries and compatibility where tested. Change behavior with
  evidence and migration guidance; preserve authorship and licenses.

## Try the candidate

There is no recovery release download yet. A developer can prepare local archives
from a clean checkout with Git, Python 3.12+, Composer 2 and PHP 8.3–8.5 with DOM
and native mbstring:

```sh
git clone --branch revival https://github.com/komete4/Pico.git
cd Pico
python scripts/build-dist.py
```

The builder produces `dist/pico/`, ZIP, tar.gz, checksums, a manifest and SBOM.
It runs platform and dependency advisory checks; it has no publish option.
Record the source commit and use that build's hashes. The
[build guide](docs/revival/BUILD.md) explains verification and local tool paths.

On a prepared PHP host, extract the archive into a new directory, set the full
`base_url` in `config/config.yml`, and confirm private-file denial using the
[installation guide](distribution/site/INSTALL.md) and
[tested server profiles](docs/revival/DEPLOYMENT.md). Then edit
`content/index.md`, save and refresh. Host configuration is part of installation.

For a local preview, set `base_url` to `http://127.0.0.1:8080/` in the built copy:

```sh
php -S 127.0.0.1:8080 -t dist/pico scripts/preview.php
```

The optional preview is loopback-only development tooling. Stop it with Ctrl+C.

## Publish a page

Save this as UTF-8 in `content/hello.md`:

```markdown
---
Title: Hello
Description: A page kept in a file.
---

# Hello, world.

These words are mine.
```

Refresh and open `?hello`; the native theme includes it in navigation.
Copy the file before editing so you can restore it. The
[publishing guide](docs/revival/PUBLISHING.md) covers links, dates, nested pages,
private drafts and a bounded request for an external agent.

## Before migrating

The tested runtime range is PHP 8.3–8.5 with DOM/native mbstring. Historical
requirements do not describe this candidate. Custom `%`/`strftime` date formats
must migrate explicitly to `php:` DateTime syntax; the default display is preserved.
Parser updates can change ambiguous Markdown. API 3 themes need their separate
compatibility profile; arbitrary plugins are not covered by that test.

[Back up, preview in a separate directory and retain a rollback target](docs/revival/MIGRATION.md).
TLS termination, IIS, hosting panels and subdirectory hosting are outside the
current server acceptance profile. Markdown authors, themes, plugins and local
configuration must be trusted. Keep drafts/secrets outside the published tree;
Pico is not an HTML sanitizer. Read the [security policy](SECURITY.md).

## Community and continuity

Public documentation is in English; Spanish working discussion and evaluation
materials are welcome. The [existing Spanish demo](demo-site/README.md) is an
intentional evaluation site, with minimal light/dark styling. Its sources belong
to this repository; no hosted recovery website is asserted here.

Send small PRs to **`komete4/Pico:revival`** following [CONTRIBUTING.md](CONTRIBUTING.md).
Issues are currently disabled and historical `master` is still the default.
Prepared intake files do not make reporting operational. Follow the fork's
[private security route](SECURITY.md) for vulnerabilities; no response SLA is
promised. [Maintenance and governance](docs/revival/MAINTENANCE.md) explain the
remaining ownership, default-branch and workflow decisions.

Pico was created by Gilbert Pellegrom and developed by Daniel Rudolf and the
Pico community. Keep the [original MIT notice](LICENSE.md), contributor history
and [third-party notices](docs/revival/DEPENDENCIES.md). The
[historical changelog](CHANGELOG.md) remains separate from the
[revival change record](docs/revival/CHANGES.md).

Upstream stopped development and advised against new Pico sites. Its
[original end-of-life notice and README](docs/revival/history/UPSTREAM-README.md)
are preserved with historical context. The revival does not supersede that
notice for upstream releases or claim upstream ownership or support.
