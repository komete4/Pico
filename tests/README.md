# Revival functional tests

On PHP 8.3–8.5 with Composer, DOM, mbstring and curl:

    composer install --no-plugins --no-scripts
    php tests/regressions.php
    php tests/core-edge-cases.php
    php tests/page-discovery.php
    php tests/theme-api.php
    php tests/date-compat.php
    php tests/path-config.php
    php tests/sort-stability.php
    php tests/markdown-compat.php
    php tests/cabros-theme.php
    bash tests/http-smoke.sh
    bash tests/legacy-profile.sh

The tests use the real core and Composer libraries, with an API 4 theme and a local-only HTTP fixture. Do not expose the fixture publicly. Core edge cases, date migration, path/configuration and page discovery convert PHP diagnostics to exceptions. DateTime replaces strftime; the date suite requires zero deprecations and documents the explicit format migration. Path tests use actual Unix symlinks or Windows junctions, including cycles and legitimate aliases. The separate legacy profile installs the pinned API 3 theme, PicoDeprecated and real Composer installer. CI records resolved dependencies and audit output. The library retains ranges; `distribution/composer.lock` pins the prepared package.

Tests accompany fixes for absent/invalid theme API, zero keys, single-item removal and direct root/nested 404. HTTP additionally covers Unicode/escaping, navigation, nested pages and hidden drafts. PR #1 passed PHP 8.3/8.4/8.5 CI and was reproduced on WIN11-WORK PHP 8.4.28 before merge. Additional numeric route, Windows path, plugin state and page-discovery regressions have dedicated executable tests; no stable release is implied.

Build/install/archive reproducibility checks: see [BUILD.md](../docs/revival/BUILD.md).
Actual Apache/Nginx/proxy checks: see [DEPLOYMENT.md](../docs/revival/DEPLOYMENT.md).

The optional CabrOS theme has a separate real-engine acceptance suite. It renders
all 29 original handbook documents and synthetic metadata, escaping, author-only,
no-frontmatter, 404, editorial-home, subdirectory, and recursive-navigation cases.
It uses only temporary public fixtures and does not change the manual or native
theme. Browser acceptance is documented in [browser/README.md](browser/README.md).

`scripts/benchmark.php SOURCE_ROOT COUNT AUTOLOAD` renders 10/100/1000/5000 pages
in a fresh PHP process followed by seven warm-process requests. Its JSON reports
all samples, inclusive phase timings, peak memory and output hash; OS caches are
not flushed. Its default theme fixture is pinned to e21d750, isolating core
changes from the native theme redesign. The optional fourth argument selects
the author-sorting profile. `scripts/benchmark-sort.php` measures the actual
Twig filter in isolation.

`tests/migration.py` exercises a complete synthetic historical site, an upgrade
with explicit date-format conversion and a directory-switch rollback on the same
HTTP server. See [MIGRATION.md](../docs/revival/MIGRATION.md) for its 37 requests,
source/hash checks and limits. Native-theme acceptance is a separate profile.

## Before/after evidence

On PHP 8.4, after installing dependencies, run `bash tests/baseline-red.sh` from a checkout containing the pinned upstream commit. It copies the exact original core and the candidate's already resolved dependencies/fixtures into an isolated temporary directory; it deliberately asserts the four old behaviors (including direct error-page HTTP 200), then exits. It does not modify the working tree. Run the normal candidate commands separately. This is a one-time comparison against the original baseline, not an expectation that future Pico versions exhibit those bugs.
