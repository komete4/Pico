# Mission 002: paths, configuration and measured sorting

Evidence: 2026-11-29, WIN11-WORK, PHP 8.4.28 NTS and the real locked libraries.
Comparison baseline: accepted Mission 001 commit `e21d750`. This work addresses
the remaining specific cases rather than repeating the initial source audit.

## Reproduced and corrected

`tests/path-config.php` initially reproduced eight failures: arrays in
`content_dir`/`assets_dir` were silently replaced by defaults; invalid theme and
quoted boolean values ended in TypeError; an empty extension was accepted;
`content_dir: '0'` used the wrong directory; and a real Windows junction back
to an ancestor kept recursing until the test's 24-call safety guard stopped it.

The corrections retain the public `getFiles()` signature and recursive subclass
dispatch. A private set contains only real directories currently on the active
call path; revisiting an ancestor returns no additional files. A `finally`
block clears each entry, including when traversal throws. A global visited set
would incorrectly discard a second legitimate alias and is not used.

Two separate aliases to the same trusted external directory are still
enumerated as different logical paths. This preserves Pico's existing symlink
semantics: content authors and filesystem layout must be trusted; a symlink is
not a private-file boundary. Tests use actual junctions on Windows and actual
symlinks on Unix, including an injected exception followed by another complete
scan of the same Pico instance. Root directory separators are retained, and an
empty directory argument has an explicit invalid-argument diagnostic.

Configuration checks are intentionally narrow: `content_dir`/`assets_dir` accept
strings and the existing null/false defaults; `theme` needs a nonempty string;
`rewrite_url`/`debug` need booleans or null; `content_ext` needs a nonempty string
without path separators or NUL. Existing config precedence and shallow mapping
merges are unchanged. The string `'0'` now names the intended content/assets
directory. No generic schema or URL rewriting system was added.

All **13 path/configuration groups** pass locally with E_ALL diagnostics as
exceptions. They also verify real encoded/backslash traversal attempts cannot
render an outside sentinel, malformed config YAML stays an explicit parser
failure, an unrequested malformed page records its YAML error, and requesting
that page surfaces the parser diagnostic. These are bounded regressions, not
a claim that every malformed configuration or hosting environment is covered.

## Profile before optimizing

`scripts/benchmark.php` now records inclusive file enumeration, page discovery,
page sorting, tree construction, Twig setup and Twig render timings. Discovery
includes enumeration; Twig render includes setup. Independent phase medians
must not be added together. The measurements include profiler overhead.

The fixture `tests/fixtures/benchmark/index.twig` is the exact native theme from
`e21d750` (SHA-256 `39faa7d08fca842d559111c2a852add80a8c4afe181fe25894b31a5877c64315`).
The ongoing theme work cannot affect this comparison. A second fixed fixture
changes only the page loop to `pages|sort_by("author")`; the generated pages use
20 author groups, exercising stable ties found in real theme sorting.

Each final measurement pair ran sequentially, with the same installed libraries
and content generator, in separate fresh PHP processes followed by seven warm
renders. CLI OPcache, JIT and Twig disk cache were off. Operating-system caches
were not flushed. Full raw samples and hashes are committed in
[`metrics/mission002/rendering.json`](metrics/mission002/rendering.json).

The profile found repeated original-position searches inside the `sort_by` tie
comparator. It now builds the key-to-position map once and indexes it directly.
The comparison/fallback rules, key preservation and output order are unchanged.
`tests/sort-stability.php` passes four large checks: 2000 pages with repeated
authors, numeric-looking keys, Traversable input and missing-key removal.

| Pages | Plain theme before/after warm ms | Sorted theme before/after warm ms | Isolated filter before/after warm ms |
| ---: | ---: | ---: | ---: |
| 10 | 1.230 / 1.209 | 1.218 / 1.211 | 0.004 / 0.004 |
| 100 | 7.735 / 7.293 | 8.068 / 7.583 | 0.261 / 0.221 |
| 1000 | 74.004 / 77.057 | 113.779 / 98.098 | 17.236 / 3.645 |
| 5000 | 434.940 / 419.275 | 1094.654 / 576.379 | 504.355 / 24.266 |

Complete HTML hashes match before/after for **both themes at all four sizes**;
isolated sorted-key hashes match at all sizes too. The largest complete-render
allocator peaks remain **22 MiB** on both sources. Results at small sizes are
near noise; there is no general claim that ordinary page rendering became
faster. The demonstrated gain is the heavily tied theme sort: at 5000 pages,
Twig render median fell from 642.851 to 49.546 ms and complete render median
from 1094.654 to 576.379 ms. The isolated filter confirms the improvement does
not come from filesystem cache changes.

For the plain 5000-page theme, page discovery remains the main cost: before/after
inclusive medians are 408.742/394.771 ms, enumeration 100.803/92.498 ms, core page
sorting 9.712/9.649 ms, tree construction 2.999/2.869 ms and Twig render
11.873/12.021 ms. Disk/cache/host noise is material. No additional enumeration,
metadata-cache or parser optimization was applied without evidence.

## Repeat

Export `lib/` from `e21d750` to a temporary directory, then run the same commands
with that source directory and with `.`:

```sh
php tests/path-config.php
php tests/sort-stability.php
php scripts/benchmark.php <source> 5000
php scripts/benchmark.php <source> 5000 vendor/autoload.php tests/fixtures/benchmark/sort-author.twig
php scripts/benchmark-sort.php <source> 5000
```

The benchmark's third argument can point to the same installed Composer
autoload file for both source trees; the fourth selects the fixed Twig fixture.
Fresh-run values, every warm sample, PHP/OS details, source hashes, output hashes
and memory are in the JSON evidence. Apache/Nginx, date-format migration,
distribution changes and the new presentation have their separate checks.
