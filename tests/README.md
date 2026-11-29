# Revival functional tests

On PHP 8.3–8.5 with Composer, DOM, mbstring and curl:

    composer install --no-plugins --no-scripts
    php tests/regressions.php
    php tests/core-edge-cases.php
    php tests/page-discovery.php
    php tests/date-compat.php
    php tests/markdown-compat.php
    bash tests/http-smoke.sh
    bash tests/legacy-profile.sh

The tests use the real core and Composer libraries, with an API 4 theme and a local-only HTTP fixture. Do not expose the fixture publicly. Core edge cases and page discovery convert PHP diagnostics to exceptions; the date test captures one explicit historic strftime deprecation. The separate legacy profile installs the pinned API 3 theme, PicoDeprecated and real Composer installer. CI records resolved dependencies and audit output. The library retains ranges; `distribution/composer.lock` pins the prepared package.

Tests accompany fixes for absent/invalid theme API, zero keys, single-item removal and direct root/nested 404. HTTP additionally covers Unicode/escaping, navigation, nested pages and hidden drafts. PR #1 passed PHP 8.3/8.4/8.5 CI and was reproduced on WIN11-WORK PHP 8.4.28 before merge. Additional numeric route, Windows path, plugin state and page-discovery regressions have dedicated executable tests; no stable release is implied.

Build/install/archive reproducibility checks: see [BUILD.md](../docs/revival/BUILD.md).
Actual Apache/Nginx/proxy checks: see [DEPLOYMENT.md](../docs/revival/DEPLOYMENT.md).
`scripts/benchmark.php SOURCE_ROOT COUNT AUTOLOAD` renders 10/100/1000/5000 pages
in a fresh PHP process followed by seven warm-process requests. Its JSON reports
all samples, peak memory and output hash; OS caches are not flushed.

## Before/after evidence

On PHP 8.4, after installing dependencies, run `bash tests/baseline-red.sh` from a checkout containing the pinned upstream commit. It copies the exact original core and the candidate's already resolved dependencies/fixtures into an isolated temporary directory; it deliberately asserts the four old behaviors (including direct error-page HTTP 200), then exits. It does not modify the working tree. Run the normal candidate commands separately. This is a one-time comparison against the original baseline, not an expectation that future Pico versions exhibit those bugs.
