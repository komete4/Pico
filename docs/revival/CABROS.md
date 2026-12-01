# M004 — optional CabrOS native theme

**M005 review:** PR [#12](https://github.com/komete4/Pico/pull/12) has been
reconciled with `revival` through M005 consolidation and evidence merge `731bf65`. The [independent review](CABROS-VALIDATION.md#m005-independent-review-and-reconciliation)
closes four reproduced metadata/reflow cases without changing the engine,
native default or dependencies. The README now includes authentic optional-theme
captures and retains the native comparison. PR #12 is now integrated in
`bad311bc`; the native default is unchanged. The M004 measurements and frozen paths below are historical
delivery records; new M005 artifacts carry their own source/hash manifests.

Implemented on WIN11-WORK, 2026-11-30, from `revival` base
`91f7b30e8a895fd3457710d3e52ad12a6444f91a`. PRs #9 (manual), #10 (manual evidence)
and #11 (README direction) were verified merged before implementation. The clean
implementation and frozen artifact source is
**`78c0544755e295561f8b94c993c0b62dced9fa9a`**. Subsequent evidence changes do not
alter the engine, theme or demonstration content.

The optional API 4 theme is in [`themes/cabros`](../../themes/cabros). The normal
Pico configuration selects it with `theme: cabros`. The native starter remains
the default; no core, runtime dependency or historical branch was changed.

![Real CabrOS browser captures: light and dark home, handbook, technical page and mobile](images/cabros/cabros-github.jpg)

This is a labelled composition of authentic browser captures, with uniform
scaling/cropping. It is not a mockup. All content is the public Pico handbook or
fictional demonstration material. No private application screenshots were used.

## Open the working demonstrations

| Local address | Profile |
| --- | --- |
| <http://127.0.0.1:8086/> | Editorial home, complete Spanish handbook and technical specimen |
| <http://127.0.0.1:8086/manual> | Original handbook home, retained as the manual hub |
| <http://127.0.0.1:8086/aprender/markdown> | Real chapter and hierarchical navigation |
| <http://127.0.0.1:8086/specimen> | Image, quotes, code and wide table |
| <http://127.0.0.1:8086/specimens/notes/nested> | Three-level navigation |
| <http://127.0.0.1:8087/> | Small fictional personal notebook |
| <http://127.0.0.1:8088/> | Current native theme on the same manual/specimen content |
| <http://127.0.0.1:8089/> | Minimal site without optional front matter |

The final copies are under `artifacts/cabros-final-{manual,personal,native,minimal}`.
Each has `start-command.json`, a `preview.php` router, provenance and a full file
hash inventory outside its document root. The final frozen theme and native
source are both `78c0544`, with `source_dirty: false`.

To restart the manual preview after its own process exits, from the checkout:

```sh
php -S 127.0.0.1:8086 -t artifacts/cabros-final-manual/pico artifacts/cabros-final-manual/preview.php
```

Use an available loopback port when preparing another copy. Do not replace a
running copy. The existing 8080 and 8085 processes were left untouched and still
returned HTTP 200 after delivery preparation. The earlier `Pico-manual` worktree,
manual ZIP and isolated preview were preserved. No service was deployed.

## Install or personalize

The optional package is `artifacts/cabros-final-theme/pico-theme-cabros.zip`.
It contains only `themes/cabros/` and a top-level provenance manifest. Extract
into a normal API 4 Pico site, then set:

```yaml
theme: cabros
```

For a new site, install the normal candidate first and add this ZIP. No Composer
operation, engine update or dependency installation is needed to add the theme.
The [theme guide](../../themes/cabros/README.md) documents tokens, labels,
customization, optional `Template: home`, trusted content, dates and language.
The [demo guide](../../cabros-demo/README.md) gives reproducible preparation
commands. Removing `Template: home` is necessary when returning such a page to
a theme that does not provide that template.

Appearance follows the system's light/dark preference. The separate
[persistent selector proposal](CABROS-DESIGN.md#separate-proposal-persistent-sunmoon-selection)
is not part of this initial package. There is no fake sun/moon control.

## Visual and technical comparison

The [design system](CABROS-DESIGN.md) and [real reference review](cabros-references.md)
explain the connection to CabrOS, FOCO and FOCUS. Cabral.es was inspected but had
no implemented site or commits to use as a reference. Reference projects were
read only; no code, infrastructure or private content became a dependency.

| Measurement, normalized LF bytes | Current native | Optional CabrOS |
| --- | ---: | ---: |
| Runtime theme files: Twig, CSS, YAML | 5,820 | 17,103 |
| CSS | 4,300 | 9,820 |
| Twig | 1,505 | 7,234 |
| CSS gzip, measured locally | 1,594 | 2,786 |
| Theme including guide and MIT notice | 5,820 | 24,063 |
| New runtime dependencies | 0 | 0 |
| Product JavaScript / remote fonts | 0 / 0 | 0 / 0 |

CabrOS adds **11,283 runtime source bytes** for recursive navigation, the explicit
editorial home, accessible table focus, richer typography, responsive layouts,
forced-colors support and print styling. Documentation/license account for
6,960 additional bytes. The CSS gzip figures describe local compression, not a
claim that the PHP preview server negotiates compressed responses.

The optional ZIP is **10,581 bytes**, eight theme files plus its manifest. The
native package remains independent: **379 files, 1,642,299 extracted bytes,
520,910-byte ZIP and seven libraries**. Screenshots, demo profiles, tests and
promotional materials are excluded from both installation packages. The native
default theme remains byte-identical to the distribution source.

| Frozen artifact | SHA-256 |
| --- | --- |
| Optional theme ZIP | `be774d034b43800559bb35be04310f93308f86788d06c0b9f7585c9c62b59858` |
| Native candidate ZIP | `c9e06d8dabc7d023936518e4bea1296c1ef5bb5a76d83dad2f9b104216838864` |

Two clean builds produced byte-identical optional ZIPs. Actual archive
installation and rendering passed on PHP 8.3.37, 8.4.28 and 8.5.13 for fresh and
existing sites; existing engine/content/config files were preserved during
installation, with selection performed through normal configuration.

## Validation and reproducibility

- All ten PHP suites passed on all three runtimes: 30 successful suite runs,
  including 618 theme checks and all 29 original handbook Markdown sources.
- The final frozen preview passed 48 browser cases: six routes, four viewports,
  light/dark, zero axe violations, minimum sampled text contrast 7.00:1,
  contained tables/code, image loading, real 404, canonical/indexation and focus.
- With JavaScript disabled, the skip link and native hierarchical menu work;
  all 33 navigation targets returned 200. Narrow tables respond to ArrowRight.
- The independent four-site HTTP crawl checked 76 HTML pages, six resources,
  2,923 references and 162 fragments: zero broken links, missing fragments or
  external rendering resources. Preview logs had no PHP errors/warnings.
- No product scripts, event handlers, remote font/resource loads or unexpected
  browser errors were observed. External editorial links were not fetched.

[Detailed validation and limits](CABROS-VALIDATION.md) distinguish the tested
profile from universal compatibility. Actual native browser zoom could not be
safely isolated from another active desktop session, so it is **not verified**.
The 320 CSS-pixel cases demonstrate reflow equivalent to 1280px at 400%, not
native zoom. Screen-reader observation and human usability remain manual work.
No other active session was interrupted to obtain those observations.

Committed results are in [metrics/mission004](metrics/mission004). Full browser
reports and PNGs remain in `artifacts/cabros-browser-frozen/`. Run the existing
PHP matrix, `tests/cabros-package.py`, `tests/browser/cabros.mjs` and
`tests/cabros-links.py` as documented in their guides. CI repeats the optional
ZIP build, installation, browser and link checks against the PR's own commit.

## README presentation, awaiting owner review

PR #13 has already replaced the historical README image with authentic native
captures. The reconciled PR #12 presents the CabrOS contact sheet above those
retained native captures, clearly labelled as an optional theme preview awaiting
owner acceptance. Its source [home-light.png](images/cabros/home-light.png) is an
unaltered 1440×850 real browser capture (49,762 bytes); the contact sheet also
shows the dark home, real handbook, code/table and mobile views.

Other real captures:
[dark home](images/cabros/home-dark.png),
[handbook](images/cabros/manual.png),
[code and table](images/cabros/technical.png),
[mobile](images/cabros/mobile.png), and
[same chapter with the native theme](images/cabros/native-comparison.png).
The [capture record](images/cabros/captures.json) identifies browser version,
dimensions, URLs and source. `tests/browser/cabros-presentation.mjs` regenerates
the captures and labelled composition without editing the rendered content.

The final identity, README replacement and any future default change remain
owner decisions. This PR does not merge them, publish a release/tag, change
repository settings, alter upstream or deploy to a server.
