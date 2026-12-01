# Current status and evidence

Reviewed **2026-12-01**. Source baseline: accepted `revival` merge
[`bad311bcf73d342f2733b90733d90fd2253c3e85`](https://github.com/komete4/Pico/commit/bad311bcf73d342f2733b90733d90fd2253c3e85).
This page reports observed state and evidence. The [roadmap](../../ROADMAP.md)
owns future work; [CHANGES.md](CHANGES.md) owns the concise change history.

## Accepted source

GitHub confirms `komete4/Pico` is a **public fork of `picocms/Pico`**.
The owner selected `revival` as default and enabled Issues on 2026-11-30;
GitHub read-back confirms both. Historical `master` remains at
`5e8e0a03f4a14d4f70a109e8f5d905fbbad897f6`. Original branches/history are preserved.
PRs #7–#16, including optional CabrOS [#12](https://github.com/komete4/Pico/pull/12),
are integrated after M003; [CHANGES.md](CHANGES.md) records the history. CabrOS
remains selectable, with the native starter unchanged as the default.
No official succession, recovery beta, tag, release or production deployment is
established by these missions.

GitHub reports these three runs **completed successfully on `bad311bc`**:

| Workflow | Exact-head evidence | Scope |
| --- | --- | --- |
| Revival functional checks | [46389412030](https://github.com/komete4/Pico/actions/runs/46389412030) | PHP 8.3/8.4/8.5, core/dates/paths/parsers, real archives, synthetic migration/rollback, reproducibility, 40 native and 48 optional CabrOS theme scenarios. |
| Revival deployment checks | [46389412169](https://github.com/komete4/Pico/actions/runs/46389412169) | Real HTTP requests in the defined Apache/Nginx/proxy profiles. This job checks local servers; its name does not mean deployment. |
| Beta preparation checks | [46389411964](https://github.com/komete4/Pico/actions/runs/46389411964) | Separate manual ZIP/HTTP/repeatability, 100 lab theme scenarios, automated beginner-kit rehearsal, clean/ignored-input protections and local Docker. No remote deployment or human session. |

The tested runtime is **PHP 8.3–8.5 with DOM and native mbstring**, using the
seven-package [distribution lock](../../distribution/composer.lock).
Composer advisory/platform checks belong to each run, not a permanent security
warranty. New commits need their own checks and matching archive manifests.

## Public observation and M006 candidate

The [30 November assisted K4 LAB session](user-test/ASSISTED-2026-11-30.md)
is now recorded with its [evidence levels](metrics/mission006/assisted-session.json).
It reports package/hash verification, a 15.5-second Docker build, healthy
unprivileged execution, 10 internal HTTP and seven public HTTPS checks, later
CabrOS installation and manual `content/hola.md` publication. SSH/transfers,
manual build/Coolify setup and PowerShell/Linux confusion caused friction.

Initial `bad311bc`, native ZIP and demo provenance match retained CI inputs.
The current modified full tree/mount/image/runtime identity still requires an
actual owner snapshot. The later public crawl independently observes 29 routes
including hola; it does not reveal the private Markdown bytes. These
implementation checks did not deploy or edit the server.

Functional assisted success is not independent beginner acceptance. R16 remains
open; total installation elapsed time, structured help/error counts, backup/
restoration, actual zoom and assistive-technology observations remain distinct.

Issues [#17](https://github.com/komete4/Pico/issues/17) and
[#18](https://github.com/komete4/Pico/issues/18) prepare bilingual publication and
simpler artifact/container installation. The [route contract](BILINGUAL.md)
preserves Spanish chapters while giving the root an English counterpart. New
candidate hashes belong to their own commits; earlier measured artifacts below
remain unchanged. No M006 merge, release, registry push or deployment is implied.

Review candidates are [PR #19](https://github.com/komete4/Pico/pull/19) (EN/ES)
and [PR #20](https://github.com/komete4/Pico/pull/20) (installation). The
[frozen metrics](metrics/mission006/candidates.json) identify clean `f54234a`
archives; later evidence/documentation commits do not rename those archives.
The native ZIP changes only `build-manifest.json` from the exact `bad311bc` CI
ZIP. Its runtime, default theme, seven libraries, 379 files and 1,642,469 extracted
bytes are unchanged. The separate lab manual grows from 29 to 59 Markdown files:
28 real pages per language plus three error files. Its 662,926-byte ZIP adds
63,599 bytes; selecting optional CabrOS produces a 675,535-byte/452-file ZIP.

Two real-archive offline upgrade fixtures pass 92 HTTP checks and eight safe-stop
cases, preserving owner UTF-8/CRLF files, configuration values and old HTML/files
after rollback. The fixture's `hola.md` is synthetic, never the owner's source.
The [copy/rollback proposal](BILINGUAL-ROLLOUT.md) requires an actual owner backup,
file classification and explicit resolution of changes/collisions before a host
switch. Both complete page-language/browser coverage and its limits are in the
candidate CI linked by the metrics; 320/390 px viewports are not actual zoom.

Installation preparer `1fab3d8` passes [exact-push Compose CI](https://github.com/komete4/Pico/actions/runs/46530112047):
13 input checks, 45 native/24 manual HTTP requests, read-only UID 33, persistent
owner edits, recreation, all-data restoration and old/current/old image recovery.
The Coolify variant passes locally on Docker, not in a Coolify panel. Images are
about 515 MB uncompressed on the tested `linux/amd64` platform; that is the PHP/
Apache container footprint, separate from the small Pico ZIP. No OCI bit-for-bit
reproducibility, arm64 acceptance or registry publication is claimed.

## M006 closure and beta review

PR #19 stays open at `55f2273`, #20 at `1fab3d8`; all their checks are green.
The conflict-free composition `e855e4a` passes seven jobs in four workflows:
[functional/theme](https://github.com/komete4/Pico/actions/runs/46536651661),
[servers](https://github.com/komete4/Pico/actions/runs/46536651747),
[beta preparation](https://github.com/komete4/Pico/actions/runs/46536651757) and
[Compose installation](https://github.com/komete4/Pico/actions/runs/46536652023).
This evidence is reused; no frozen archive is relabelled or rebuilt.

The 8-image EN/ES desktop/mobile comparison reuses the 48 existing captures in
`artifacts/beta-review-2026-12-01/index.html`. Editorial B is recommended; owner
acceptance is pending. [BETA.md](BETA.md) owns the single final checklist and
separates integration, beta publication, actual-site changes and future work.
The ready download copies/manifest are in that local review's `downloads/`;
unique names resolve the two manual ZIP basenames without changing bytes.
The editorial 69-page composition is a tested preview; a selected installable
artifact is not yet asserted. Version `0.1.0-beta.1` and the English presentation
under `komete4` remain proposals, not a release or upstream message.

## Integrated documentation and manual

PRs [#7](https://github.com/komete4/Pico/pull/7), [#8](https://github.com/komete4/Pico/pull/8),
[#9](https://github.com/komete4/Pico/pull/9), [#10](https://github.com/komete4/Pico/pull/10)
and [#11](https://github.com/komete4/Pico/pull/11) integrated maintainer guidance,
product-first presentation and the separate Spanish manual.
The frozen manual has 29 Markdown pages, 410 package files, 1,807,650 extracted
bytes and a 599,178-byte ZIP, including the same seven runtime libraries.
[Manual evidence](MANUAL.md) records the exact source/hash, 115 HTTP requests
and 100 browser cases; these are not human usability results. Later README
polish in [PR #13](https://github.com/komete4/Pico/pull/13) and the repository
settings record in [PR #14](https://github.com/komete4/Pico/pull/14) do not change
that frozen manual's identity. Building from a later commit produces its own
source-bound manifests and checksums; do not reuse the frozen hash as its identity.

## Measured artifacts

The [frozen M005 candidates](metrics/mission005/candidates.json), source
`62a465b`, pass the three recovery workflows. Their native ZIP/tar and complete
manual ZIP are byte-identical between WIN11-WORK and Linux CI:

| M005 artifact | Files | Extracted bytes | ZIP bytes | Libraries |
| --- | ---: | ---: | ---: | ---: |
| Native minimum | 379 | 1,642,469 | 520,958 | 7 |
| Complete Spanish manual | 410 | 1,808,033 | 599,322 | 7 |

The manual retains 29 Markdown pages and passes 115 real HTTP requests including
publishing/withdrawal, route modes and rollback. M005 preserves the engine, native theme and seven-library lock. The packaged
security-policy wording is updated; its final clarification makes both native
and manual installations four bytes smaller than the first frozen `b5c3757`
candidates. Earlier candidate files and source-bound records remain preserved.
These are prepared local artifacts, not a release or a completed GKS installation.
Those historical optional CabrOS artifacts carry separate provenance; PR #12
has since been integrated in `bad311bc`.

These are recorded builds, **not sizes or hashes asserted for `29818df` or a
later documentation commit**. The M003 comparison uses the same Windows toolchain
and retains the actual archive hashes in its [JSON evidence](metrics/mission003/distribution-comparison.json).

| Measurement | Accepted M002 `b920cec` | Measured M003 `0393634` |
| --- | ---: | ---: |
| Files in native installation | 379 | 379 |
| Extracted bytes | 1,640,551 | 1,640,706 |
| ZIP bytes | 520,185 | 520,237 |
| tar.gz bytes | 325,080 | 325,140 |
| Locked runtime libraries | 7 | 7 |

The measured increase is **155 extracted bytes**, 52 ZIP bytes and 60 tar.gz
bytes. The dependency lock and all nine license/notice hashes are unchanged.
M002 code commit `7a0620e` has a separately recorded 520,186-byte ZIP;
that is a different build from accepted `b920cec`, not a rounded substitute.
Commit metadata, toolchain and advisory JSON can change archive bytes. Use the
manifest and `SHA256SUMS` from the archive actually being evaluated.

The [historical composition](metrics/historical-distribution.json) measured
466 files / 2,649,128 extracted bytes / 961,173 ZIP bytes, including historical
theme/adapter components. The native package has a different composition;
this is a footprint comparison, not proof of equivalent third-party support.

## What the tests establish

- **Dates:** the default display survives the explicit DateTime migration.
  M003 restores empty-value `Formatted Date` fallback while preserving string
  `'0'`; the historical core passes 10 checks, M002 reproduces six failures and
  the correction passes 12 targeted checks. The date suite has 52 assertions.
  See [review](M003-REVIEW.md) and [migration exercise](DATE-MIGRATION-EXERCISE.md).
- **Update/rollback:** [37 HTTP requests](MIGRATION.md) verify a synthetic
  representative historical site and old/new/old directory switches; original
  files and HTML survive rollback. No real-user adoption or concurrent editing
  result is inferred.
- **Recorded M003 native/demo themes:** 40 native plus 50 lab page/color/viewport cases.
  The committed lab summary records zero axe violations/incomplete checks and
  minimum sampled text contrast 5.865:1. Keyboard and no-product-JavaScript
  navigation pass. These fixtures do not certify all authored pages or replace
  human assistive-technology and actual zoom tests.
- **Sorting:** the M002 5,000-page tied-author profile improved from 1,095 to
  576 ms warm median on WIN11-WORK/PHP 8.4.28, with matching output/order hashes
  and 22 MiB largest complete-render peak. The [method and all samples](STABILIZATION.md)
  describe one measured workload; M003 makes no new speed claim.
- **Repeatability:** Windows/Linux native ZIP/tar and complete prepared container
  context match byte-for-byte at `0393634` with the recorded toolchains. This is
  not an assertion for every toolchain or future source.
- **Container preparation:** [local linux/amd64 evidence](metrics/mission003/k4-container.json)
  records 29 HTTP checks. Its 514,543,307-byte image includes Debian/PHP/Apache,
  distinct from the native Pico package. 23.39 MiB is one post-smoke snapshot,
  not peak memory or a load benchmark. No K4 service was deployed.

## Open acceptance and repository limits

The [beta gates](BETA.md) remain open: a real beginner observation (the result
record is blank), actual browser zoom/GUI editing, remaining repository
enforcement/alert proposals and approval of a concrete artifact/communication. Real-site adoption and
assistive-technology observation also remain open; stable needs broader evidence.
Supported server acceptance is limited to the documented root-domain profiles;
TLS termination, IIS, panels, subdirectories and arbitrary plugins need their own
review. Custom date/locale formats and ambiguous Markdown need migration review.

The current [maintenance snapshot](MAINTENANCE.md#repository-and-inherited-automation)
and [community evidence](metrics/mission005/community.json) confirm default
`revival`, enabled Issues, both forms in the actual chooser, and enabled private
reporting with the fork policy/report button. No issue or vulnerability report
was submitted. Intake verification is complete for that observed profile.
`revival` is still unprotected; action restrictions, registered legacy-workflow
disabling and dependency alerts remain [proposals](BETA.md#remaining-repository-proposal).
Nine workflows are registered active, including six inherited sources; guarded
publisher/stale jobs are not disabled registrations. No release was published
and no production server was touched by this review.
