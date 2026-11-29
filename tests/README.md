# Revival functional tests

On PHP 8.3–8.5 with Composer, DOM, mbstring and curl:

    composer install --no-plugins --no-scripts
    php tests/regressions.php
    bash tests/http-smoke.sh

The tests use the real core and Composer libraries, with an API 4 theme and a local-only HTTP fixture. Do not expose the fixture publicly. The suite does not yet verify the legacy theme, plugins, actual Apache/Nginx protection, packaged distribution, upgrade or benchmark. CI records the resolved dependencies and audit output. The library intentionally does not commit a lock; a release distribution will have its own pinned lock.

Tests accompany fixes for absent/invalid theme API, zero keys, single-item removal and direct root/nested 404. HTTP additionally covers Unicode/escaping, navigation, nested pages and hidden drafts. Baseline red runs and candidate green runs remain to be recorded before acceptance; no stable release implied.
