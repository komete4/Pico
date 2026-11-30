---
Title: History
Description: Pico's origins, historical branches, end-of-development notice and the independent komete4/Pico revival.
Language: en
Translations:
  en: "en/history"
  es: "historia"
---

# Preserve the work that came before.

Pico was created by **Gilbert Pellegrom**. **Daniel Rudolf** is credited as lead
developer, alongside the community and other project contributors. We do not
attribute their work to this revival. The
[original MIT license](https://github.com/picocms/Pico/blob/master/LICENSE.md)
permits using, modifying and redistributing the code while retaining its
notices. Included libraries retain their own licenses.

## A simple idea

The project proposed managing a website with text files: Markdown content,
YAML metadata, Twig presentation and PHP extensions. Separating those files
lets you read and copy them without a database. This is a scope choice, not a
performance guarantee or a promise that every site is easy to maintain.
[Pico's original explanation](https://picocms.org/about/) describes that
philosophy. This website applies it with its own laboratory theme.

## The 2.x and 3.0 branches

The [historical changelog](https://github.com/picocms/Pico/blob/master/CHANGELOG.md)
records Pico 2.0.0 on 1 July 2018 and 2.1.4 on 29 August 2020. Among other
changes, the 2.1 line introduced API 3 and theme descriptors. That documentation
explains historical installations whose requirements differ from the current
candidate's.

Pico 3.0 had preliminary versions.
[3.0.0-alpha.2](https://github.com/picocms/Pico/releases/tag/v3.0.0-alpha.2)
is identified as a **pre-release**, not a final version. The `pico-3.0` branch
is the revival's starting point, pinned at
`da78ecc3177e9435191ff100a63aa298ad27c22d`. We do not rename a historical alpha
as a new stable release.

## The end-of-development notice

The [upstream README](https://github.com/picocms/Pico#readme) retains an
end-of-development notice: its maintainers explain that they no longer maintain
Pico and advise against using that line for new sites. They also invite anyone
interested in taking over its continuation to contact them. The notice remains
in the original history. Its old statement about known security problems is
neither an audit of this fork nor a current guarantee.

## An independent revival

`komete4/Pico`, on branch `revival`, preserves the historical branches and
documents a separate experimental recovery. **There is no claim here of
official succession, trademark ownership or representation of the original
team.**

- **M001:** core review, reproduced fixes, pinned dependencies and an installable
  package with a native API 4 theme. Reference integration: `e21d750`.
- **M002:** stabilization, explicit date migration, welcome experience, theme
  and file-based publishing. Reference integration: `b920cec`.
- **M003:** a date-regression correction and preparation of a beta, demo,
  human trial and isolated context, integrated through PRs #5 and #6 as `b506788`.

The [journal](%base_url%?en/journal) links the mission records and the limits of
their tests. Expanding this handbook does not create a new engine version.

## What to preserve when reusing it

You may adapt the handbook's text and theme under the repository's MIT license.
Keep `LICENSE.md`, original notices and the licenses in `vendor/`; do not present
historical authors as responsible for your changes. The example images in this
handbook are local. If you add photographs or third-party content, check their
permissions separately.

For outstanding decisions, use the
[single roadmap](https://github.com/komete4/Pico/blob/revival/ROADMAP.md).
To contribute, see [Project](%base_url%?en/project).
