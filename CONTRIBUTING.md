# Contributing to the independent Pico revival

Development happens in **[komete4/Pico](https://github.com/komete4/Pico), targeting
`revival`**. This is an experimental independent recovery of Pico, not an official
succession or a stable release. Original authorship, history and MIT notices stay
intact. Historical branches such as `master` and `pico-3.0` are preserved rather
than used for recovery changes.

Pico publishes Markdown files without a database, mandatory administration UI,
external service or AI in the core. Prefer a small fix or simplification, retain
readable files and existing parser/template libraries, and explain any user-visible
compatibility change. The ordered backlog is [ROADMAP.md](ROADMAP.md); current
candidate scope and outstanding beta gates are in [BETA.md](docs/revival/BETA.md).

Public documentation is primarily English; Spanish working discussion and
evaluation records are welcome. Start from the [documentation index](docs/revival/README.md)
and [current evidence](docs/revival/STATUS.md). Keep future work in the single
roadmap and dated results in their mission records. See
[maintenance and governance](docs/revival/MAINTENANCE.md) for ownership and
inherited workflow/enforcement boundaries.

## A small contribution is enough

A clearer explanation, a reproducible bug report, a tested fix or a migration
experience can be useful. Start with one concrete problem; use the existing
[roadmap](ROADMAP.md) if it already covers that work. No new feature proposal
or large refactor is required to help.

## Report a problem or testing result

Issues are enabled and `revival` is the default branch (read back 2026-11-30).
Use this fork's [issue chooser](https://github.com/komete4/Pico/issues/new/choose)
for reproducible recovery-line bugs and installation/migration feedback. Include the
exact commit or archive hash, PHP/server versions, minimal content/configuration,
steps, expected/observed output and commands actually run. Remove credentials,
private content and unrelated personal data. Say which theme/plugins are active.
Try a clean native package when separating a core problem from a third-party one.

Suspected vulnerabilities go through the fork's [private reporting route](https://github.com/komete4/Pico/security/advisories/new),
not a public issue or PR. Read [SECURITY.md](SECURITY.md). Do not send fork-specific
support or security reports to the original authors. No response SLA is promised.
The two forms and security/scope links were verified in the live chooser on
2026-11-30. If it is unavailable,
report that to the fork owner; do not open a workaround issue upstream.

## Start a small branch

Fork `komete4/Pico`, fetch its `revival` branch and create one branch per change.
For example, after replacing `YOUR_ACCOUNT` with your own GitHub account:

```sh
git clone https://github.com/YOUR_ACCOUNT/Pico.git
cd Pico
git remote add revival-source https://github.com/komete4/Pico.git
git fetch revival-source revival
git switch -c revival-fix-description revival-source/revival
composer install --no-plugins --no-scripts
```

Open the PR against **`komete4/Pico:revival`**, including when your fork's default
branch is still historical `master`. Preserve original branch refs and notices;
avoid unrelated cleanup, force-pushing shared branches and broad rewrites. Do not
modify upstream websites, other repositories or production services as part of a
Pico change. A project maintainer reviews and integrates the concrete diff.

## Validate the change

Use PHP 8.3–8.5 with native DOM/mbstring and Composer 2. Python 3.12+ is used for
artifact tests; Bash/curl for HTTP checks. Node/browser tooling is development-only
and is unnecessary for running an installed site.

```sh
composer validate --no-check-publish
composer check-platform-reqs
php tests/regressions.php
php tests/date-compat.php
php tests/markdown-compat.php
bash tests/http-smoke.sh
git diff --check
```

Run the focused regression for your change and the relevant acceptance profile.
[tests/README.md](tests/README.md) lists the full core/path/discovery suite,
[BUILD.md](docs/revival/BUILD.md) covers actual ZIP/tar installation and repeatability,
and [tests/browser/README.md](tests/browser/README.md) covers theme checks. Test with
the real Composer libraries; syntax checks alone do not demonstrate a fix. Record
what ran and what remains untested. Documentation-only changes need appropriate
link/example/YAML checks rather than a new runtime dependency.

Keep existing code style and narrow patches. `.phpcs.xml` describes the historical
PSR-2-based style and global class layout; optional style tooling is not bundled
in production. Do not assume `vendor/bin/phpcs` exists in the runtime installation.
Update local user/developer guidance when behavior changes. In this recovery line
there is no obligation or authorization to edit the upstream website.

### Developer Certificate of Origin

By contributing to Pico, you accept and agree to the following terms and conditions for your present and future contributions submitted to Pico. Except for the license granted herein to Pico and recipients of software distributed by Pico, you reserve all right, title, and interest in and to your contributions. All contributions are subject to the following DCO + license terms.

```
Developer Certificate of Origin
Version 1.1

Copyright (C) 2004, 2006 The Linux Foundation and its contributors.
1 Letterman Drive
Suite D4700
San Francisco, CA, 94129

Everyone is permitted to copy and distribute verbatim copies of this
license document, but changing it is not allowed.


Developer's Certificate of Origin 1.1

By making a contribution to this project, I certify that:

(a) The contribution was created in whole or in part by me and I
    have the right to submit it under the open source license
    indicated in the file; or

(b) The contribution is based upon previous work that, to the best
    of my knowledge, is covered under an appropriate open source
    license and I have the right under that license to submit that
    work with modifications, whether created in whole or in part
    by me, under the same open source license (unless I am
    permitted to submit under a different license), as indicated
    in the file; or

(c) The contribution was provided directly to me by some other
    person who certified (a), (b) or (c) and I have not modified
    it.

(d) I understand and agree that this project and the contribution
    are public and that a record of the contribution (including all
    personal information I submit with it, including my sign-off) is
    maintained indefinitely and may be redistributed consistent with
    this project or the open source license(s) involved.
```

All contributions to this project are licensed under the following MIT License:

```
Copyright (c) <YEAR> <COPYRIGHT HOLDER>

Permission is hereby granted, free of charge, to any person
obtaining a copy of this software and associated documentation
files (the "Software"), to deal in the Software without
restriction, including without limitation the rights to use,
copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the
Software is furnished to do so, subject to the following
conditions:

The above copyright notice and this permission notice shall be
included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES
OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
OTHER DEALINGS IN THE SOFTWARE.
```

Please note that developing a *plugin* or *theme* for Pico is *not* assumed to be a contribution to Pico itself. By developing a plugin or theme you rather create a 3rd-party project that just uses Pico. Following the spirit of open source, we want to *encourage* you to release your plugin or theme under the terms of an [OSI-approved open source license](https://opensource.org/licenses). After all, Pico is open source, too!

## Pull request review

Explain the concrete trigger and resulting behavior, a small reproduction and
before/after evidence. Document compatibility/migration and a practical rollback
where relevant. Link roadmap work or an existing report when available; no issue
number is required for an independent, reproducible improvement. Avoid security-sensitive public
reproductions. Keep attribution and third-party notices in copied/edited material.

The certificate and MIT contribution terms above are retained verbatim from
Pico's historical contribution guide. A `Signed-off-by` trailer is the usual way
to record your DCO certification (`git commit -s`); add only a truthful sign-off
of your own. Do not sign on someone else's behalf or rewrite historical commits
to retrofit new workflow conventions.

## Maintenance, versioning and candidates

Recovery work uses small reviewed PRs into `revival`. Acceptance CI exercises
PHP 8.3/8.4/8.5 with actual dependencies, prepared artifacts, the native theme and
separate legacy/deployment profiles. The historical publisher, `make publish`
and inherited website jobs are not the recovery release procedure. Supported
local builds use `scripts/build-dist.py`; follow its clean-source and fresh-output
requirements in [BUILD.md](docs/revival/BUILD.md).

Keep the engine's API/version history meaningful. Document breaking configuration,
content and theme/plugin behavior before merging it. Semantic Versioning remains
the reference for any eventual fork release, but the recovery line has not adopted
an official upstream version, public tag or stable label. A maintainer must choose
and approve a clearly independent candidate identifier and its exact commit and
checksums before any future public release; see [BETA.md](docs/revival/BETA.md).

Maintenance is based on reproducible reports and available capacity: review new
security advisories, supported PHP patch levels and regressions; fix confirmed
problems with focused tests. The seven runtime libraries stay deliberate and
locked for the prepared package. Broader updates need their own tested rationale,
not a blanket update in an unrelated PR. There is no promised review cadence or
response SLA, and contributors are not asked to maintain upstream assets.
