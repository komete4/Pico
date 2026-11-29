# Mission 001 core review

Reviewed on 2026-11-29, starting with upstream `da78ecc3177e9435191ff100a63aa298ad27c22d`
and PR #1 (`8f9bcd3523cad63e67b6d0556bead3f4623a27e4`). This is a bounded source
review with executable regressions, not a security certification or proof that
all supported installations are covered.

## Reviewed

All four files in `lib/`, the two entry points, `config/config.yml.template`,
the dummy plugin event contract, and the PR #1 core diff were read in full.
The review covered routing/path containment, hidden/error files, metadata,
Markdown/Twig integration, page discovery/sorting/tree construction, URL and
input-filter helpers, plugin loading/order/dependencies/compatibility, and
configuration precedence. PR #1's four fixes have no identified merge blocker.
Deployment protection and dependency inventories have separate evidence.

## Reproduced and fixed beyond PR #1

| Area | Observed failure | Minimal correction |
| --- | --- | --- |
| Zero page IDs | `0.md` routed/linked to home; query `?0&q=yes`, rewritten `/0`, page IDs/current-page discovery and substitutions lost zero | Distinguish empty strings/null from the valid string `0` |
| Numeric page names | A site containing `123.md` crashes in `buildPageTree()` under strict types because PHP converts numeric array keys to integers | Convert the page array key back to its string ID before path functions |
| Zero branches | Children of a branch named `0` were not attached to the parent tree | Stop parent traversal on an empty branch, not on any falsy value |
| Numeric object keys | PR #1's zero-key support reached `ucfirst(0)` and raised `TypeError` when looking for object getters | Convert the getter name component to string |
| Windows absolute paths | An absolute `C:/.../content` path was appended to the installation root and rejected as an invalid content directory | Recognize both Windows separator styles in absolute/normalized paths |
| Windows public URLs | Backslashes in the root/script filename caused nested asset directories to lose their relative parent path | Compare normalized filesystem paths when deriving public URLs |
| Empty helpers | Empty URL/path inputs raised string-offset notices; an empty normalized relative path ignored `endSlash=false` | Guard empty inputs and honor the trailing-slash option |
| Disabled plugin dependants | Nonrecursive disable rejected a dependency even when all dependants were already disabled | Consider enabled dependants only |
| Rejected plugin state | Failed enable/disable operations left the target plugin's enabled/manual state changed | Restore that plugin's previous state when checks throw |
| Repeated API checks | A plugin declaring API 5 was rejected once, then accepted on a second enable attempt | Recheck non-native compatibility after a rejected attempt |

No parser, template engine, API namespace, storage model or event architecture
was replaced. Graph-wide plugin transactions are not promised: previously
enabled dependencies may remain enabled if a later dependency in the same
operation fails. The corrected target plugin restores its own state.

## Verified locally

Host: WIN11-WORK, Windows 11 x64, PHP 8.4.28 NTS, with real Composer libraries.

```
php tests/regressions.php       # 13 PR #1 checks
php tests/core-edge-cases.php   # 16 groups on Windows; 14 on Unix
php tests/date-compat.php       # output plus explicit known deprecation
```

`core-edge-cases.php` uses actual temporary content/theme files, the real
Markdown/YAML/Twig libraries, and an error handler that converts every reported
notice/warning/deprecation into an exception, including suppressed parser
diagnostics. It also checks that active/manually enabled plugin dependencies
remain enforced. Temporary fixtures are removed on completion. Two Windows
path groups run only on Windows; the other groups are portable.

For before/after evidence, the four exact upstream `lib/` blobs were extracted
using `git show da78ecc3177e9435191ff100a63aa298ad27c22d:lib/<file>` to an ignored
temporary directory and loaded before the same candidate edge suite, using the
same installed Composer dependencies. Fifteen of sixteen Windows groups failed
against the original core; all sixteen passed with the fixes. The unmodified
upstream files stayed separate from the working tree. Local evidence is saved
in `artifacts/core-edge-baseline.txt` and `artifacts/core-edge-candidate.txt`;
the scripts are the committed, repeatable acceptance checks.

## Explicit remaining compatibility debt

On 2026-11-29, a real `Date: 2026-11-29` header on PHP 8.4.28 produced the correct
date but emitted the PHP 8.1+ `strftime()` deprecation. `date-compat.php` captures
exactly that expected deprecation and verifies UTC output using the historic
`%Y-%m-%d %H:%M:%S` format. Every other diagnostic fails the check. This is not
a globally clean E_ALL result.

The `date_format` strftime contract remains intact for this mission. Replacing
it with PHP `date()` syntax changes existing user configuration; adding an
Intl dependency or a custom format translator needs a separate migration
decision. R07/R13 remain open for that work. Production entry points log
diagnostics with display disabled; the known issue is recorded, not erased.

Further limits: default automatic base-URL inference still trusts forwarded
headers, so deployments must configure an explicit public `base_url` and enforce
proxy boundaries; private files need actual webserver protection. Content,
configuration, plugins and themes remain trusted executable/rendering inputs.
Legacy adapter/theme coverage belongs to its separate compatibility profile.
Malformed metadata/configuration beyond the tested cases, exhaustive plugin
ecosystem behavior, symlink-cycle handling and future theme API policy are not
claimed to be solved by this review.

## R12: page-conflict membership lookup

`readPages()` now builds one file-membership set (`array_fill_keys`) and uses
`isset` for each potential `id/index.md` conflict. Previously every page scanned
the entire discovered-file array. The event still receives precisely `true`
for a conflict or `null` otherwise, and plugins can override either decision.
404 files are still skipped before events. Although the set retains their
names, a conflict candidate always ends in `/index.md`, so a skipped basename
`404.md` cannot be mistaken for an index conflict. No page order changes.

`php tests/page-discovery.php` passes 20 checks covering nested/conflicting
pages, hidden filenames/directories, per-directory 404 files, an ordinary
`deep/404/index.md` page, and explicit plugin keep/drop overrides. Complete
navigation hashes match before/after for both default and override profiles:

```
2ddcff9c67bf8a23689e31a36a4dcec12b3cb8826bfbae086c8c7f9b8897ab9a
2d0153b2b826401696d4d18bdc65f75dd6274530fee78d66e48f0f7cac96d528
```

Measured with `scripts/benchmark.php`, same PHP 8.4.28, installed dependencies,
theme and host, fresh process then seven repeated complete renders. CLI OPcache,
JIT and Twig disk cache were off; operating-system caches were not flushed.
The before source was copied to ignored `.tools/pre-r12/lib` immediately before
the two-line change. JSON artifacts retain every sample and output hash.

| Pages | Before first render ms | After first render ms | Before warm median ms | After warm median ms |
| ---: | ---: | ---: | ---: | ---: |
| 10 | 32.112 | 30.190 | 1.129 | 1.123 |
| 100 | 46.369 | 45.846 | 6.926 | 6.931 |
| 1000 | 121.320 | 140.877 | 74.275 | 73.853 |
| 5000 | 962.749 | 683.116 | 479.274 | 414.270 |

All four complete HTML hashes match before/after. A second 5000-page pair, run
in reverse order (after then before), measured warm medians of 550.929 ms before
and 516.530 ms after, with first renders 1134.374/946.852 ms. This supports a
modest large-site gain on this host, with substantial timing noise; it is not
a universal speed claim. The membership set trades memory for lookup cost:
maximum allocator peak at 5000 pages was 20 MiB before and 22 MiB after in both
pairs (first-render peaks were both 20 MiB); smaller counts stayed at 6/6/8 MiB.

Local evidence: `artifacts/benchmark-{pre,post}-r12-{10,100,1000,5000}.json`,
the two `*-repeat-5000.json` samples, and `page-discovery-{pre,post}-r12.txt`.
The original-index searches in the `sort_by` tie comparator remain a profiling
candidate (R13); no further optimization was bundled into R12.
