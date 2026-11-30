# CabrOS theme validation

## M005 independent review and reconciliation

The PR was reconciled with `revival` at `29818df` and then the M005 documentation
merges `62a465b` and `731bf65`, including the current README, native screenshots and verified
intake documentation. The README now presents
authentic CabrOS captures as an **optional theme preview awaiting owner acceptance**;
it retains the native comparison. The engine, native distribution/default and
seven-library lock have no diff against that base.

The bounded independent review reproduced and corrected four theme cases:

- `0.md` was a real HTTP 200 page but lost its canonical link, received `noindex`
  and displayed a 404 label. Page identity now uses an explicit empty-string check.
- The valid `Formatted Date: '0'` display disappeared through Twig truthiness.
- `Author: '0'` displayed in the body but disappeared from the head metadata.
- Single-word editorial titles such as “Documentación” overflowed a 320px
  viewport (427px measured). The hero now permits word wrapping; six real
  Chromium checks across three titles and both modes fit the 320px viewport.

Focused changes are in `1f74be0` and `e45b891`. The PHP theme suite now passes
**628 checks including all 29 original manual pages**. Optional ZIP installation
into new/existing sites preserves their files. The reconciled head receives its
own CI and fresh artifact manifests; M004 archives and captures below retain
their original source identity. Human visual acceptance, actual browser zoom
and assistive-technology observations remain separate and unperformed.

## Frozen M004 evidence

Local acceptance on WIN11-WORK, 2026-11-30. These results describe the optional
API 4 theme and its isolated demonstration, not a new engine release or a hosted
deployment. No core code, native default theme, other project or existing preview
on ports 8080 and 8085 was changed for these checks.

## Real PHP and content checks

The ten suites below passed locally on **PHP 8.3.37, 8.4.28 and 8.5.13**:

- `tests/regressions.php`: 13 core regression checks.
- `tests/core-edge-cases.php`: 16 core edge-case groups.
- `tests/page-discovery.php`: 20 discovery checks.
- `tests/theme-api.php`: 11 real theme descriptors.
- `tests/date-compat.php`: 52 date checks with `E_ALL`.
- `tests/m003-metadata.php`: 12 metadata checks.
- `tests/path-config.php`: 13 path/configuration groups, including real junctions.
- `tests/sort-stability.php`: four large stable-sort checks.
- `tests/markdown-compat.php`: 14 parser compatibility checks.
- `tests/cabros-theme.php`: **618 checks**, including all **29 original handbook
  Markdown documents** and synthetic edge cases.

The theme suite uses the real Pico core, Twig, YAML and Markdown parsers. It
checks full rendered content; metadata/title/description/author/language escaping;
the existing trusted-author HTML boundary; authors without dates; no front
matter; language and robots overrides; explicit editorial home; real 404 status,
forced noindex and absent canonical; hidden-page exclusion; generated-table
keyboard focus; subdirectory/query URLs; three-level navigation and missing
parent pages. PHP diagnostics become exceptions. Each temporary site is removed
after the run. PHP 8.5's explicit-status-line diagnostic required a correction to
the multi-request test harness, not the engine.

The existing PHP 8.4 portable runtime was reused. Additional runtimes are
isolated under ignored `.tools/php83` and `.tools/php85`; no system runtime or
running service was replaced. Their official Windows x64 NTS download checksums
were verified before execution:

| Runtime | Official source | ZIP SHA-256 |
| --- | --- | --- |
| 8.3.37 | [PHP Windows downloads](https://www.php.net/downloads.php?os=windows&version=8.3) | `38808a798485e1c0938dfcce7e942131415fc6c7834f83a5a85a4c4edb5539d6` |
| 8.5.13 | [PHP Windows downloads](https://www.php.net/downloads.php?os=windows&version=8.5) | `4ae6c72bc0ca4f6b8f3e9b107874bae0135699f3aabe6c26a1f6103d040eea97` |

Machine-readable local evidence: `artifacts/cabros-validation/php-matrix.json`
(30 successful suite runs). CI runs the theme suite in the existing PHP
8.3/8.4/8.5 matrix and tests installation of the actual optional ZIP into fresh
and existing candidate sites.

## Browser, accessibility and resources

`tests/browser/cabros.mjs` passed **48/48 cases** against the real isolated
loopback server at `http://127.0.0.1:8086/`. Six pages were checked in light and
dark mode at four CSS viewports:

| Content | Viewports |
| --- | --- |
| Editorial home; complete manual hub; real Markdown chapter; technical specimen with image, code and wide table; third-level nested page; actual 404 | 1440×1000, 390×844, 320×800, 320×225 |

Every case checks expected HTTP status, one H1, document language, current-page
navigation, canonical/indexation behavior, loaded images, no horizontal page or
landmark overflow, locally contained wide tables, no external rendering requests,
no product scripts or event handlers, no unexpected browser errors, visible skip
navigation and focus, computed foreground/background contrast, and axe WCAG A/AA
plus best-practice violations. **Zero violations** were reported. The lowest
sampled text contrast was **7.00:1**. Six narrow technical cases also focused the
table and confirmed that ArrowRight moves its horizontal scroll position.

A first run exposed a genuine keyboard issue with a scrolling Markdown table.
The theme now adds only `tabindex="0"` to the parser's literal generated
`<table>` opening tag within the existing trusted-content boundary. The final
48-case rerun passed. Authored HTML tables with existing attributes remain the
author's responsibility; the installation guide explains the same focus
attribute. No client script or core patch was introduced.

A separate JavaScript-disabled context opened a native `details` menu with the
keyboard and fetched all **33 same-origin navigation targets**, each HTTP 200.
Additional JavaScript-disabled mobile checks passed for the fictional personal
site on port 8087 and metadata-free minimum site on port 8089.

The test produces actual browser PNGs before injecting its local accessibility
checker. Full-page and first-screen desktop captures, light/dark home, technical
content, mobile, personal and minimal captures are kept in
`artifacts/cabros-browser-frozen/`, beside `summary.json` and detailed axe reports.
They are development evidence outside the engine and optional theme ZIPs. The
browser tools retain the repository's existing pinned versions; no production
dependency was added.

The final run used the clean implementation at `78c0544`, with both the engine
and optional theme built from that commit. Committed machine-readable summaries
are in [metrics/mission004](metrics/mission004); frozen archives, manifest
inventories and authentic captures are indexed in [the delivery record](CABROS.md).

## Limits of these results

320 CSS pixels is the reflow equivalent of a 1280-pixel viewport at 400%; the
automated checks do **not** claim actual browser zoom. Native zoom was not
verified because safe desktop input could not be isolated from another active
browser session. No other session was interrupted to obtain that check.

Automated checks do not establish complete screen-reader or human usability
conformance. Axe marks some partly clipped table text as requiring manual
contrast inspection; the computed table foreground/background samples pass.
The persistent mode switch remains a separately documented enhancement: the
delivered theme follows the operating system's light/dark preference without
JavaScript, storage or a pretend control.
