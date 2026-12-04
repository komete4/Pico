---
Title: Journal
Description: Evidence and decisions from the independent revival of Pico.
Author: Recovery team
Date: 2026-11-30
Language: en
Translations:
  en: "en/journal"
  es: "cuaderno"
---

# A journal of decisions.

Recovering Pico means preserving what is useful, fixing what fails and checking
the result. These are the verified stages of our work.

## Mission 001: an installable foundation

We reproduced defects in the original code, introduced rendering tests and
prepared ZIP and tar.gz archives with their dependencies included. The native
theme uses API 4; the historical theme and its adapter are tested separately.

The integrated baseline was `e21d750`. Original history and credits remained
intact.

## Mission 002: stabilize and publish

Candidate `b920cec` added protection against symlink cycles, configuration
diagnostics and an explicit migration of date formatting to PHP DateTime.
It also improved the theme and welcome experience.

Tests covered PHP 8.3, 8.4 and 8.5, a representative historical migration with
a return to the previous directory, and 40 light/dark theme scenarios. These
technical tests do not replace observing someone without experience.

## Mission 003: prepare an honest beta

[PR #5](https://github.com/komete4/Pico/pull/5) corrected an M002 regression:
empty `Formatted Date` values once again use the historical automatic fallback,
while explicit text `'0'` is preserved.
[PR #6](https://github.com/komete4/Pico/pull/6) integrated beta preparation,
this demonstration and an isolated deployment context. The integrated result
is `b506788`.

The [M003 record](https://github.com/komete4/Pico/blob/revival/docs/revival/MISSION003.md)
collects the tests and their limits. Reproducible-file and container measurements
belong to `0393634`; they are not attributed to every subsequent commit. The
checks in that record ran locally or in CI; they do not, on their own, identify
the site observed later.

An installation/publishing session with a person remains pending, as do real
observations of browser zoom, GUI editing and assistive technologies. Automated
reflow tests do not replace those observations. On 30 November, Issues were
enabled in the fork and `revival` became its default branch. M005 verified the
form chooser and private security channel; branch protections remain a proposal.
At the close of that November entry, the first public beta was still in preparation.

The site has been observed accessible at `https://pico.gks.es/`. The owner
edited `?hola`, whose source file is absent from this repository. That
publication does not reveal the deployed commit, package hash or PHP version,
nor complete the beginner observation in R16. We do not reconstruct or
translate Markdown we do not have.

The date displayed above this article comes from its Markdown metadata.
The site's format is `php:d/m/Y`; it does not depend on `strftime()` or an
automatic translation of old configuration.

## The handbook as test content

The demo grows through explanations, editable examples and a package separate
from the native installer. This website's navigation, metadata and images use
the same public interfaces we explain. No engine feature is added merely to
write the handbook.

The [handbook record](https://github.com/komete4/Pico/blob/revival/docs/revival/MANUAL.md)
describes the construction and validation of that work. M003 figures remain
bound to their own commit; they do not measure the expanded ZIP. Your manual
installation and observations will be recorded when they happen.

## 1–4 December 2026

On 1 December the fork published [0.1.0-beta.1](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1) with prepared native and bilingual website packages. The [installation guide](%base_url%?en/install) explains which ZIP to choose and how to verify it. Later changes on `revival` added [optional search, tags and pagination](%base_url%?en/reference/plugins), an [optional sitemap and an editorial guide index](%base_url%?en/reference/seo). The downloads on the release page keep their original contents.

[Exact status and figures](https://github.com/komete4/Pico/blob/revival/docs/revival/STATUS.md) · [M003 evidence](https://github.com/komete4/Pico/blob/revival/docs/revival/MISSION003.md) · [Single roadmap](https://github.com/komete4/Pico/blob/revival/ROADMAP.md) · [Read about the project](%base_url%?en/project)
