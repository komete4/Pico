# Current status and evidence

## Maintenance on demand · 2026-12-04

The [demo](https://pico.gks.es/) and [experimental beta](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1)
remain available. The beta packages and checksums are frozen at `1c9f353`.
The [#53 merge](https://github.com/komete4/Pico/commit/eae32c44f57deeaddee66a47aa25da8fbd268291)
adds Tags and Pagination to `revival`. The [acceptance receipt](TAGS-PAGINATION.md)
records 200 HTTP checks per PHP version and 112 browser states with JavaScript disabled.
The [roadmap](../../ROADMAP.md#current-position) records when work may resume.

## Native Coolify panel pilot · #31 · 2026-12-01

The [EN](COOLIFY.md) / [ES](COOLIFY-ES.md) recipe records a completed, isolated
Coolify 4.7.10 deployment of the **published** native beta from `1c9f353`.
Edited content/configuration survived container replacement from the panel;
a verified backup restored in a second resource. The
[dated receipts](metrics/coolify-panel-2026-12-01/evidence.json) distinguish this
actual hosting test from earlier CI contracts and beginner usability. This
documentation branch starts from `revival` `bcf8a63`; it creates no new release
or production Pico deployment. Historical package identities below are unchanged.

## Historical authorization before beta publication · 0.1.0-beta.1

Reviewed **2026-12-01**. Accepted `revival` baseline:
[`ecfe2449df79c2739340e694423ec838efbe169d`](https://github.com/komete4/Pico/commit/ecfe2449df79c2739340e694423ec838efbe169d).
PRs #24/#25/#26 are merged and its seven checks pass. The owner authorizes the
three final homepage adjustments, their reviewed PR/integration, new assets
from the **final green merge**, and the fork prerelease
`revival-v0.1.0-beta.1`. Those final checks, artifacts and publication are pending;
baseline CI does not stand in for them. The final SHA and asset hashes will be
recorded in release notes/manifests after merge, not guessed in this source.

Frozen `179e449`, `f54234a` and `7ef71c2` packages below remain historical,
with every original source/metric/hash intact; they are not the newly authorized
release inputs. No current deployment or upstream message is authorized here.
Sitemap generation, llms content and Pico Local remain deferred.
[BETA.md](BETA.md) owns the publication gates; the [roadmap](../../ROADMAP.md)
remains the ordered backlog.

## Historical #23 addendum · before #24–#26 integration

This records the earlier candidate/deployment state, superseded by the baseline above.

PR #22 is merged at `f4f222bc55d5fd0e490a497a149f805a8c25ccd8`; this is the
source baseline for the bounded [#23](https://github.com/komete4/Pico/issues/23)
crawler-file follow-up. Local native ZIP/tar and preview checks pass; exact-head
CI is recorded in its linked PR and the coordinated production patch is pending.
The candidate adds default-allow
`robots.txt` and exact static-file routing; absent optional sitemap/llms files
return HTTP 404 in the candidate. Core/theme/configuration are unchanged. The live owner's
newer CSS/appearance script, configuration and hola must survive the two-file
delta described in [DEPLOYMENT.md](DEPLOYMENT.md#issue-23-root-crawler-documents).
The owner's PSI report was inspected in Chrome: 100/100/100/92, 323 robots errors,
Lighthouse 13.6.0/mobile, no field data. This is an existing report, not a new scan;
post-deployment measurement is pending. Frozen package identities
below remain unchanged; the following M006 review snapshot predates #22.

## Historical M006 review snapshot · before #22 integration

The following CI/visual statements describe that earlier snapshot, not current PR status.
Reviewed **2026-12-01**. Integrated `revival` merge:
[`f04cb61c62dc2bd95a77894436607ccb671e74ed`](https://github.com/komete4/Pico/commit/f04cb61c62dc2bd95a77894436607ccb671e74ed)
(#20). All four workflows/seven jobs pass on this exact merge. The preceding
#19 merge `8a31348` passed all three recovery workflows before #20 was integrated.
This page reports observed state and evidence. The [roadmap](../../ROADMAP.md)
owns future work; [CHANGES.md](CHANGES.md) owns the concise change history.

Latest visual review: B's concept remains selected, while final visual approval
is pending smaller CabrOS headlines and navigation moved to the header. The
isolated [new EN preview](http://127.0.0.1:8141/) / [ES](http://127.0.0.1:8141/es)
uses a desktop documentation sidebar and a native mobile disclosure without
product JavaScript. It reuses the verified native engine; content/routes and
dependencies are unchanged. Existing `179e449` beta assets below keep their old
appearance, source and hashes. The preview manifest records its separate theme
source; this proposal neither replaces those files nor establishes a release.

## Historical accepted-source snapshot

GitHub confirms `komete4/Pico` is a **public fork of `picocms/Pico`**.
The owner selected `revival` as default and enabled Issues on 2026-11-30;
GitHub read-back confirms both. Historical `master` remains at
`5e8e0a03f4a14d4f70a109e8f5d905fbbad897f6`. Original branches/history are preserved.
PRs #7–#16, including optional CabrOS [#12](https://github.com/komete4/Pico/pull/12),
and now #19/#20 are integrated; [CHANGES.md](CHANGES.md) records the history. CabrOS
remains selectable, with the native starter unchanged as the default.
Source integration does not establish official succession, a public tag/release
or a server rollout. Independent beta `0.1.0-beta.1` is prepared separately at
package source `179e449f6da62f0446c43cdd50e135f0bf42eb72`; PR22 was open at this snapshot and has since merged.

These three runs **completed successfully on #19 merge
`8a313487af67f65b82af8439424f2836976d211b`**:

| Workflow | Exact-head evidence | Scope |
| --- | --- | --- |
| Revival functional checks | [46610239856](https://github.com/komete4/Pico/actions/runs/46610239856) | PHP 8.3/8.4/8.5, real core/dependencies/archives, migration/rollback, reproducibility and themes. |
| Revival deployment checks | [46610239827](https://github.com/komete4/Pico/actions/runs/46610239827) | Real HTTP in the defined local Apache/Nginx/proxy profiles; the name does not imply a server deployment. |
| Beta preparation checks | [46610239830](https://github.com/komete4/Pico/actions/runs/46610239830) | Manual/bilingual archives, browser/HTTP evidence, input protection, local Docker and scripted rehearsal; no independent human or remote-host acceptance. |

For #20 merge `f04cb61`, [functional](https://github.com/komete4/Pico/actions/runs/46611680419),
[servers](https://github.com/komete4/Pico/actions/runs/46611680353) and
[Compose installation](https://github.com/komete4/Pico/actions/runs/46611680256)
passed. [Beta preparation 46611680244](https://github.com/komete4/Pico/actions/runs/46611680244)
also completed successfully: #20's four workflows/seven jobs are green on
`f04cb61c62dc2bd95a77894436607ccb671e74ed`.

Earlier `bad311bc` checks remain historical evidence:
[functional 46389412030](https://github.com/komete4/Pico/actions/runs/46389412030),
[servers 46389412169](https://github.com/komete4/Pico/actions/runs/46389412169) and
[beta 46389411964](https://github.com/komete4/Pico/actions/runs/46389411964).

The tested runtime is **PHP 8.3–8.5 with DOM and native mbstring**, using the
seven-package [distribution lock](../../distribution/composer.lock).
Composer advisory/platform checks belong to each run, not a permanent security
warranty. New commits need their own checks and matching archive manifests.

## Public observation and historical M006 candidates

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
[#18](https://github.com/komete4/Pico/issues/18) delivered bilingual publication and
simpler artifact/container installation through the integrated #19/#20. The [route contract](BILINGUAL.md)
preserves Spanish chapters while giving the root an English counterpart. New
candidate hashes belong to their own commits; earlier measured artifacts below
remain unchanged. The source merges do not publish those files or deploy a site.

The [PR #19](https://github.com/komete4/Pico/pull/19) (EN/ES) and
[PR #20](https://github.com/komete4/Pico/pull/20) (installation) history retains
their earlier review heads `55f2273` and `1fab3d8`. The
[frozen metrics](metrics/mission006/candidates.json) identify clean `f54234a`
archives; later evidence/documentation commits do not rename those archives.
That frozen native ZIP changes only `build-manifest.json` from the exact `bad311bc` CI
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
This historical run exercised the Coolify variant in local Docker. The subsequent #31 pilot verified the native beta in Coolify 4.7.10. Images are
about 515 MB uncompressed on the tested `linux/amd64` platform; that is the PHP/
Apache container footprint, separate from the small Pico ZIP. No OCI bit-for-bit
reproducibility, arm64 acceptance or registry publication is claimed.

## Historical M006 closure and beta review

The owner accepted **B: “Your website is a folder”**, English first with complete
Spanish, and the order #19 → CI → #20 → CI. #19 merged `8a31348` with its three
checks passed before #20 merged `f04cb61`; all four #20 workflows/seven jobs
now pass, completing the ordered integration verification.
The earlier conflict-free composition `e855e4a` passed seven jobs in four workflows:
[functional/theme](https://github.com/komete4/Pico/actions/runs/46536651661),
[servers](https://github.com/komete4/Pico/actions/runs/46536651747),
[beta preparation](https://github.com/komete4/Pico/actions/runs/46536651757) and
[Compose installation](https://github.com/komete4/Pico/actions/runs/46536652023).
This remains prior composition evidence, not a substitute for #20's merge CI;
no frozen archive is relabelled or rebuilt.

The 8-image EN/ES desktop/mobile comparison reuses the 48 existing captures in
`artifacts/beta-review-2026-12-01/index.html`. Editorial B is accepted, not a pending
selection. [BETA.md](BETA.md) owns the single final checklist and
separates integration, beta publication, actual-site changes and future work.
The ready download copies/manifest are in that local review's `downloads/`;
unique names resolve the two manual ZIP basenames without changing bytes.
The selected B69 is now a prepared artifact from package source `179e449`, not just a preview.
[The final candidate record](metrics/mission006/beta-final.json) owns its six
actual native ZIP/tar, website ZIP, theme ZIP and native/website Compose assets.
No prepared `179e449` asset borrows a historical f542 hash. M007/Pico Local and #21 remain deferred.

## Frozen historical beta candidate · package source `179e449`

The package source is `179e449f6da62f0446c43cdd50e135f0bf42eb72`, prepared for
[PR #22](https://github.com/komete4/Pico/pull/22) before its integration. This frozen
candidate is not the new release input authorized above. Distribution versioning is separate from inherited
core/API numbering. Files are retained in
`artifacts/beta-0.1.0-beta.1/delivery/`; their manifests/checksums identify package source `179e449`.

| Package | Files | Extracted bytes | ZIP bytes | ZIP SHA256 |
| --- | ---: | ---: | ---: | --- |
| Native | 379 | 1,642,717 | 521,039 | `4065c46cd65e721241d93056ee6969ed245787890647c24a33ae50f77a0a7228`|
| B69 website | 458 | 1,965,241 | 679,471 | `e5d86c1313eaeb9966e4c6a6c22323f902c99c0b009240796b98d4c21edc5d3a`|

Against frozen f542, the native differs only in INSTALL and its build manifest:
+83 ZIP bytes and +248 extracted bytes. Core, default theme and distribution
lock stay byte-identical; seven runtime libraries remain. These figures belong
to package source `179e449` and do not rewrite any earlier metric.

Local `179e449` evidence passes editorial-package/repeatability, manual 224 HTTP,
bilingual 281 HTTP/876 no-JavaScript browser cases and 13 Compose input checks.
The synthetic `bad311bc` with CabrOS → `179e449` with 69 Markdown → old rehearsal passes 46 HTTP/four safe stops,
including owner-fixture bytes, config/branding and exact rollback. No actual
owner hola source or real-site rollback is implied.

Exact-source Linux [functional 46613597088](https://github.com/komete4/Pico/actions/runs/46613597088),
[servers 46613596843](https://github.com/komete4/Pico/actions/runs/46613596843) and
[Compose 46613596883](https://github.com/komete4/Pico/actions/runs/46613596883) passed.
Native/website/theme metrics and ZIP bytes match Windows/Linux; the same e5d8
website ZIP passed Docker. Final beta/PR checks are linked in PR22, including
[source beta 46613596916](https://github.com/komete4/Pico/actions/runs/46613596916) and
[PR beta 46613650820](https://github.com/komete4/Pico/actions/runs/46613650820).
Their completion is not asserted here: all required checks must be green before
publication.

The new preview is [8130 EN](http://127.0.0.1:8130/) / [ES](http://127.0.0.1:8130/es).
Twelve current EN/ES home captures at 1440/390/320 CSS px, light/dark, no product JS,
found no critical defect in those views. The real 200% observation remains tied
to historical f542 B; it is not reattributed to the `179e449` package. No independent beginner or
assistive-technology certification is claimed.

A following documentation-only commit is a receipt for package source
`179e449`. It neither rebuilds nor rehashes that source; any archives automatically
built from the receipt checkout are not substituted for this frozen set. No public release/tag, registry upload, server change or
upstream message under `komete4` is asserted.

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

The [single beta checklist](BETA.md) distinguishes completed owner/integration
decisions, remaining final-package/asset checks and disclosed limits. A bounded
200% EN/ES observation belongs to historical `f54234a` B (see BETA); it is not
reattributed to a new ZIP. Publication authorization is explicit above; the
remaining final artifact/CI gates are technical. Independent beginner observation
(its result record is blank), broader assistive technology and real-site
upgrade/restore remain separate evidence; a bounded experimental beta may
disclose those limits, while stable needs broader evidence. Repository
enforcement/alert choices are likewise recorded separately, not silently applied.
Supported server acceptance is limited to the documented root-domain profiles;
TLS termination, IIS, panels, subdirectories and arbitrary plugins need their own
review. Custom date/locale formats and ambiguous Markdown need migration review.

The dated [maintenance snapshot](MAINTENANCE.md#repository-and-inherited-automation)
and [community evidence](metrics/mission005/community.json) confirm default
`revival`, enabled Issues, both forms in the actual chooser, and enabled private
reporting with the fork policy/report button. No issue or vulnerability report
was submitted. Intake verification is complete for that observed profile.
That repository snapshot recorded unprotected `revival`; action restrictions, registered legacy-workflow
disabling and dependency alerts remain [proposals](BETA.md#remaining-repository-proposal).
It recorded nine active workflows, including six inherited sources; guarded
publisher/stale jobs are not disabled registrations. That historical review
neither published a release nor touched production.
