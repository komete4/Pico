# Initial technical audit — revival branch

Date: 2026-11-29. Baseline: `da78ecc3177e9435191ff100a63aa298ad27c22d` from `picocms/Pico:pico-3.0`.

## Mission 001 follow-up

The initial environment limitation below is historical. The repository is now
cloned on WIN11-WORK, with portable PHP 8.4.28, native DOM/mbstring and verified
Composer 2.11.3. Original branch heads were checked unchanged. PR #1 was reviewed,
reproduced against the exact baseline and merged (`6f7f1dd`). Additional core
defects were reproduced and fixed with real file/parser/plugin tests; see
[CORE-REVIEW.md](CORE-REVIEW.md). Dependency updates and the separately tested
historical theme/adapter/installer are recorded in [DEPENDENCIES.md](DEPENDENCIES.md).

The native API 4 package has a separate committed lock, reproducible local
archives, complete file hashes and SBOM; both extracted archive formats passed
real HTTP install/publish/restore checks. [BUILD.md](BUILD.md) gives commands and
limits; [DEPLOYMENT.md](DEPLOYMENT.md) owns actual webserver evidence. The
[roadmap](../../ROADMAP.md) records current acceptance, rather than changing
these original audit observations into retrospective claims. Known strftime
deprecation and broader hosting/plugin/usability gates remain explicit.

## Verified repository inventory

All four fork branch tips matched upstream at review: master 5e8e0a03f4a14d4f70a109e8f5d905fbbad897f6; pico-3.0 da78ecc3177e9435191ff100a63aa298ad27c22d; pico-3.0-alpha f7637ad335a97a639d69f9e7a1ef500762bad6f7; feature/bootstrap-theme cdf54b5a42f5d80c3b497200df00c9edd8c2038d. No open fork PRs at review. Fork issues were disabled. No upstream write, transfer or release is assumed.

The baseline Git tree contains 41 tracked files. lib/ contains 4 PHP files, 137181 bytes total including comments: Pico.php 103618, PicoTwigExtension.php 18458, AbstractPicoPlugin.php 11550, PicoPluginInterface.php 3555. This is not installed package size, dependency count or runtime memory. Core version 3.0.0-dev / API 4. License MIT.

## Strengths to preserve

Small file-based engine, readable and portable content, no mandatory admin/database, event-based extensions, reusable Twig/YAML/Markdown parsers, documented APIs, existing CI structure, clear separation of presentation and content. Current deployment and compatibility assumptions must still be tested.

## Findings and planned resolution

| ID | Priority | Finding / evidence | Roadmap |
| --- | --- | --- | --- |
| A01 | P0 | test.yml installs dependencies and runs PHPCS; no behavioral tests found in tree. | R03 |
| A02 | P0 | build.yml and .build/build.sh target PHP 7.2; Composer declares >=7.2.5; modern runtime policy unresolved. | R04/R07 |
| A03 | P0 | inherited deploy workflows target upstream website; release workflow can use a PAT; scheduled stale bot inherited. Fork must not affect upstream or close its own community contributions automatically. | R02 |
| A04 | P0 | core only suggests default theme/compat adapter; upstream theme branch declares API 3 while core API 4; starter includes PicoDeprecated. Need a coherent tested distribution. | R08/R10 |
| A05 | P1 | composer.json requires mbstring but not DOM; index.php.dist checks both. | R07 |
| A06 | P1 | theme API parsing: absent/invalid descriptor must yield documented compatibility diagnostic rather than TypeError. | R06 |
| A07 | P1 | sort_by remove relies on comparator calls; zero scalar key treated as absent. | R06 |
| A08 | P1 | run() checks 404 with extension against extensionless ID; test desired HTTP status and nested error behavior. | R06 |
| A09 | P1 | file-based content and plugins assume trusted authors; deployment/proxy and private-file protections must be checked in actual webservers. No security certification or confirmed remote exploit. | R09 |
| A10 | P2 | readPages uses repeated membership scans and loads all page sources/metadata; profile before broader caching. | R12/R13 |
| A11 | P2 | error suppression and deprecated date/parser paths can conceal incompatibility; measure and fix based on supported PHP tests. | R07/R13 |
| A12 | P2 | default theme and install experience need real accessibility/usability evidence. | R15/R16 |

## Evidence and limits

Prior audit (2026-11-08) had 13 isolated PHP 8.4.24 checks using transcribed method bodies, not a complete distribution; some edge cases reproduced. On 2026-11-08 the fork owner's [public report](https://github.com/picocms/Pico/issues/716#issuecomment-6728885889) separately describes a PHP 8.3 minimal-theme ZIP and three HTTP checks; those are reported results, not a fresh reproduction in this environment.

Current environment can read GitHub source via connector; local git clone fails DNS and PHP CLI lacks Composer, DOM and mbstring. Full integration, dependency audit, package metrics and benchmarks are not yet verified here. Do not claim a stable or secure release. Tests in CI will be the next evidence.

Source references: [baseline tree](https://github.com/komete4/Pico/tree/da78ecc3177e9435191ff100a63aa298ad27c22d), [core](https://github.com/komete4/Pico/blob/da78ecc3177e9435191ff100a63aa298ad27c22d/lib/Pico.php), [Twig extension](https://github.com/komete4/Pico/blob/da78ecc3177e9435191ff100a63aa298ad27c22d/lib/PicoTwigExtension.php), [manifest](https://github.com/komete4/Pico/blob/da78ecc3177e9435191ff100a63aa298ad27c22d/composer.json), [CI](https://github.com/komete4/Pico/tree/da78ecc3177e9435191ff100a63aa298ad27c22d/.github/workflows), [build script](https://github.com/komete4/Pico/blob/da78ecc3177e9435191ff100a63aa298ad27c22d/.build/build.sh), [theme descriptor](https://github.com/picocms/pico-theme/blob/pico-3.0/pico-theme.yml), [upstream transition #722](https://github.com/picocms/Pico/issues/722), [upstream status #716](https://github.com/picocms/Pico/issues/716). No response to our Nov 29 follow-up at time of review.
