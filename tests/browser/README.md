# Native theme browser acceptance

## Optional CabrOS theme

`cabros.mjs` uses the same pinned development tools against the isolated
`scripts/prepare-cabros-demo.py` manual profile. Start the prepared loopback server
and run:

```sh
node tests/browser/cabros.mjs --url http://127.0.0.1:8086/ \
  --output artifacts/cabros-browser
```

Optional `--personal` and `--minimal` URLs add mobile, JavaScript-disabled smoke
checks for those preparation profiles. The main suite exercises six routes
(editorial home, full manual hub, Markdown chapter, complex technical specimen,
three-level navigation and a real 404) at four viewports in light and dark mode:
1440×1000, 390×844, 320×800 and 320×225. The last is the CSS reflow equivalent of
1280px at 400%; it is not a claim of actual browser zoom.

The 48 cases check real HTTP, current navigation, canonical/indexation, image
loading, absence of external resources and product JavaScript, width/reflow,
computed contrast and axe WCAG A/AA plus best-practice rules. Keyboard checks
cover the skip link, focus indication and horizontal arrow scrolling of a wide
table. A separate context disables JavaScript, opens a native section with the
keyboard and checks every same-origin navigation target over HTTP. Screenshots
are captured from the real rendered pages before test-only axe injection. The
script writes machine-readable evidence and fails on assertion errors.

Automated accessibility checks do not establish full assistive-technology or
human usability conformance. Axe may mark partly clipped table text as requiring
manual contrast inspection; computed table foreground/background samples are
also recorded. Evidence belongs in `artifacts/`, outside both installation ZIPs.

## Existing native-theme profile

Development-only tooling. It is excluded from the Pico distribution and adds no
production dependency or JavaScript. The default run tests the prepared native
package's home, Publish, Markdown and missing-page routes. It does not control or
attach to a user's existing browser: CI launches its own headless Chromium.

Requirements: Node >=20, the real built installation, PHP preview server and the
browser/OS dependencies installed by Playwright. Exact tool versions were checked
against the primary npm registry on 2026-11-29:

- [Playwright 1.65.1](https://registry.npmjs.org/playwright/1.65.1), with matching
  playwright-core 1.65.1; Apache-2.0.
- [axe-core 4.14.1](https://registry.npmjs.org/axe-core/4.14.1), no runtime
  transitive packages; MPL-2.0.

`package-lock.json` pins the package integrity hashes. Install development tools
and the matching browser in CI, then start the loopback preview in the repository
root. The preview URL must match the built site's `base_url`; its distributed
example uses `http://localhost:8080/`.

```sh
cd tests/browser
npm ci --ignore-scripts
npx playwright install --with-deps chromium
cd ../..
php -S 127.0.0.1:8080 -t dist/pico scripts/preview.php > artifacts/theme-server.log 2>&1 &
node tests/browser/theme.mjs --url http://localhost:8080/ --output artifacts/theme
```

The caller owns server lifecycle and readiness. `--url` accepts a loopback HTTP(S)
URL ending in `/`; it supports a path prefix if the site's routes and configuration
use it consistently. The test writes evidence even when a case fails and exits
nonzero on failures. Upload `artifacts/theme/` and the preview log with `if: always()`.

## Checks and evidence

Forty page/scenario combinations cover light/dark preferences and these CSS
viewports, at deviceScaleFactor 1:

| Profile | Viewport | Purpose |
| --- | --- | --- |
| Desktop | 1280×900 | Normal layout |
| Mobile | 360×800 | Narrow mobile layout |
| Compact | 320×800 | Narrow content layout |
| Reflow 200 | 640×450 | Effective CSS viewport of 1280×900 at 200% |
| Reflow 400 | 320×225 | Effective CSS viewport of 1280×900 at 400% |

This uses reduced CSS viewport dimensions, not browser zoom or a text-only resize
simulation. W3C's [reflow guidance](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html)
describes 320 CSS pixels as the 1280-wide/400% equivalent. Actual browser zoom,
assistive technology and human usability still need review.

Each case asserts expected HTTP status, one visible h1 inside main, named
navigation, one banner/main/navigation/contentinfo landmark, and the correct
current navigation link. It records document width and checks that the document,
landmarks and prose do not overflow horizontally. Wide code/tables may scroll
inside their own containers; they must not widen the page.

Keyboard tests press Tab from the fresh page, verify the skip link is visible
inside the viewport with a focus outline, then press Enter and check focus moves
to main. A separate 320px browser context disables JavaScript and verifies home,
skip navigation and native page navigation still work.

Product script elements, inline event handlers, javascript URLs and script
resource requests fail acceptance. Remote resource requests are blocked and
reported as failures; external text links are allowed and are not followed.
Only the test injects its local axe source after checking the product markup.

axe checks WCAG 2.0/2.1 A and AA, WCAG 2.2 AA and best-practice rules, with no
excluded product nodes/rules. Any violation fails; unresolved automated
color-contrast checks also fail. All other incomplete checks are retained for
human review. Computed solid-color contrast samples cover branding, navigation,
headings, paragraphs, footer and skip link, using the relevant 4.5:1 or 3:1 text
threshold. These samples supplement axe, and are not a general image/gradient
contrast engine or accessibility certification.

Each case produces a full-page PNG, a case JSON with network/layout/keyboard/
contrast evidence, and full axe results. `summary.json` retains versions, browser
version, profile metadata, every case and failures. Failure screenshots are
additional evidence rather than pixel snapshots with blessed output.

The lab profile now covers ten pages (100 light/dark/viewport cases), including
installation tables, the YAML/Markdown tutorials, Twig examples and local media.
It also checks keyboard activation of the native details/summary section menu;
the HTTP manual suite separately renders every actual page in both URL modes.

## Validation status

Authoring validation on WIN11-WORK: `node --check theme.mjs` succeeds and
`npm audit --json` reports zero vulnerabilities for the exact locked tools.
No browser automation was run locally for this authoring task; the root mission's
native-browser visual review is separate. The headless result remains pending
until the CI job executes against the committed installation artifact.
