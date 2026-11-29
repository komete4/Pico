# Mission 003: independent review of Mission 002

2026-11-29; accepted M002 source `b920cece01459c446daf36ff6ff97dd7d41d903d`,
compared with M001 `e21d750e858aa005acfcf89ab14427bf45ada4b7`.
Local evidence: Windows, portable PHP 8.4.28, real installed dependencies.
This review targets M002 changes rather than repeating the general core audit.

## Dates and metadata

One regression reproduced before correction: M002's strict empty-string check
treated YAML `Formatted Date: false`, `0` and `[]` as display overrides. M001
automatically formatted a dated page, or returned an empty string without a date.
The changed result also violated the documented string result for those inputs.
The new test failed six assertions on the accepted M002 core; the ten historical
empty-value assertions passed with the exact M001 core preloaded.

The minimal condition restores historical empty-value fallback while retaining
M002's explicit display string `'0'`. No format translator or new metadata field
was introduced. `tests/m003-metadata.php` now passes 12 assertions under E_ALL,
including translated text and `'0'` bypassing a legacy format setting.
`tests/date-compat.php` still passes all 45 assertions without deprecations.

Reproduce all three states locally or in CI with the same real dependencies:

```sh
python tests/m003-baseline.py --php .tools/php84/php.exe
# Unix/CI, with PHP on PATH:
python tests/m003-baseline.py
```

The helper exports only `lib/Pico.php` from the two exact commits to temporary
files. `PICO_M003_BASELINE_CORE` selects a core without changing the test mode:
M002 uses the normal `php:` format and all 12 checks, reproducing exactly six
failures. Only M001 receives `--pre-m002`, which selects its historical formatter,
runs the ten historical checks and permits only its `strftime()` deprecation.
The corrected working-tree core then passes all 12 normal checks.

The required `php:` prefix, English native date names, integer Time validation,
timestamp zero support and contextual metadata exceptions are documented M002
decisions, not additional defects found by this review.

## Configuration, paths and API

The public file-discovery signature and recursive subclass dispatch remain.
The active-directory guard preserves separate aliases and cleans up after an
exception; the actual Windows junction tests pass. Narrow configuration type
checks are explicit M002 decisions. No additional regression was reproduced in
the reviewed configuration, path, metadata-error or stable-sort changes.

Executed checks: 13 path/configuration groups, 4 large stable-sort checks,
13 original core regressions, 16 core edge-case checks and 20 page-discovery
checks all pass with the corrected core.

## Preview and build

The accepted clean `dist/pico` manifest identifies `b920cece`. Running
`python tests/preview-paths.py --site dist/pico --php .tools/php84/php.exe`
copies that installation and passes seven real loopback HTTP checks, including
private/outside junction denial and a preserved public alias. The M003 core fix
does not change the preview router or package builder.

The M002 build delta retains the seven libraries and removes only generated CLI
launchers; its canonical entry ordering and manifest changes were reviewed.
No new archive was built in this focused review, and no additional preview/build
defect was reproduced. Repository/build acceptance and human UI trials are
separate work. PHP 8.3/8.5, Unix symlinks, hosted servers and arbitrary third-party
sites were not rerun here. No upstream write, release or deployment occurred.
