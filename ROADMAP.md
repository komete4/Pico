# Pico revival roadmap

Experimental independent continuation in `komete4/Pico`. Reviewed 2026-11-30
against integrated `revival` baseline `bad311bcf73d342f2733b90733d90fd2253c3e85`.
This is the **single ordered backlog**; mission records retain completed evidence,
not parallel plans. No official succession or stable release is implied.

## Current position

M001 established the tested core and installable package. M002 stabilized dates,
paths, sorting and the native theme. M003 fixed the reproduced date-metadata
regression and prepared a real demo, human observation kit and isolated container
context. Later PRs #7–#11 and #13–#14 integrated the product README, complete
Spanish manual, maintainer guidance and verified community-settings changes.
All three recovery workflows pass on integrated `bad311bc`; their exact-source links are in
[STATUS.md](docs/revival/STATUS.md).
[Current status and exact metrics](docs/revival/STATUS.md) separate source
acceptance from older measured artifacts; [changes](docs/revival/CHANGES.md)
link the merged PRs.

Technical archive installation and synthetic migration/rollback are verified.
The owner reports a manual installation and a published page; the public Spanish
site and `?hola` are observed. Deployed commit/hash/PHP identity is unknown. A
recorded beginner session and real-site upgrade/rollback are still unobserved. On 2026-11-30 the
owner changed the default branch to `revival` and enabled Issues; both settings
were read back, with historical refs preserved. The two issue forms and PR/security
policy are present on the default branch. M005 verified the live issue chooser,
both forms and the enabled private-reporting route without submitting a report.
Enforced branch checks and dependency alerts still require specifically
authorized settings changes; see [beta gates](docs/revival/BETA.md).

## Next decisions, in order

1. **R11 / R16 — observe use.** Run the existing
   [fresh-archive beginner protocol](docs/revival/user-test/OBSERVER.md); record
   experience, language, host setup, time, failures, help and restore result.
   Complete actual browser zoom/GUI editing and assistive-technology observations.
   Do not replace these with scripted HTTP or reduced-viewport results.
2. **R11 / R18 / R20 — finish repository enforcement.** Default branch, Issues,
   the live chooser/forms and private reporting are verified. Review the remaining
   branch/check, Actions and dependency-alert proposals in
   [MAINTENANCE.md](docs/revival/MAINTENANCE.md), authorize the concrete settings
   separately, then read them back. M005 changes none of those settings.
3. **R11 — pilot an existing site.** Preview that site's Markdown, themes/plugins,
   dates and hosting, then record its own update/rollback. The synthetic fixture
   does not close this gate. Contact/invitations are a separate action.
4. **R18 / R19 — decide on a bounded experimental beta.** Select the exact source,
   artifacts/hashes, independent name, support limits and communication after the
   [minimum beta gates](docs/revival/BETA.md) are met. Publication, tags/releases
   and any deployment remain separate owner decisions.
5. **R20 — maintain within capacity.** Review dependency/security reports and
   supported runtimes through small tested PRs. Establish commitments only when
   people and capacity exist; no response or release schedule is promised.

## M006 — bilingual publication and simpler installation

- **[#17](https://github.com/komete4/Pico/issues/17), R11/R17:** complete EN/ES
  presentation and handbook. English root, Spanish home `?es`, preserved Spanish
  chapter URLs, explicit same-unit pairs, language-filtered menus and real 404s.
  The [route table](docs/revival/BILINGUAL.md) precedes implementation. Preserve
  owner-authored files such as `?hola`; their source is not in this repository.
  Implemented for review in [PR #19](https://github.com/komete4/Pico/pull/19):
  59 Markdown files, 28 real pages per language, three localized error documents,
  complete examples/assets/package instructions and a paired editorial overlay.
  The native runtime is byte-identical to `bad311bc` except its build manifest.
  Both offline upgrade profiles pass old/new/old checks and four collision stops;
  [the rollout proposal](docs/revival/BILINGUAL-ROLLOUT.md) preserves owner files
  instead of overlaying a ZIP. Full no-JavaScript page/route/browser checks belong
  to the linked candidate CI and reports, not a human-accessibility certification.
- **[#18](https://github.com/komete4/Pico/issues/18), R10/R11:** reuse existing ZIP,
  manual and protected container builders for clear ZIP vs source instructions
  and a local Compose/Coolify build-and-run contract with persistent host data.
  Check edit/recreate/backup/restore without giving the web worker write access.
  Implemented for review in [PR #20](https://github.com/komete4/Pico/pull/20),
  `1fab3d8`: 13 input/rejection checks and real disposable Docker CI pass for
  native/manual startup, 45/24 HTTP requests, host edits, recreation, all-data
  restore, the Coolify Compose variant and rollback to the exact previous image.
  Docker is absent on WIN11-WORK; the actual Coolify panel remains unobserved.
  Registry/architecture/maintenance choices remain a proposal, with no image push.
- [Frozen candidate metrics](docs/revival/metrics/mission006/candidates.json)
  bind the new archives to clean `f54234a`, separately from the installation
  preparer's commit. The native ZIP stays 379 files/520,956 bytes; the lab manual
  is 443 files/662,926 bytes (+33 files/+63,599 ZIP bytes over `bad311bc`).
  CabrOS remains optional, with no new runtime library or product JavaScript.
- **R16:** owner-reported installation and the visible page are genuine use
  evidence, not the unrecorded beginner protocol. Experience, elapsed time,
  failures, assistance and restoration remain missing. Actual zoom, GUI/assistive
  technology and a real site's upgrade/rollback are separate observations.
- Stop at reviewable PRs and new source-bound artifacts. No M006 merge, server
  access, release/tag, registry publication, upstream post or sensitive settings
  change is authorized. The community-presentation draft requires owner review.

## Ordered backlog

Done means the documented profile is complete, with the limits below.
They do not establish universal compatibility, security or accessibility.

| ID | Status | Work and acceptance scope |
| --- | --- | --- |
| R00 | Done | Pin upstream `pico-3.0` at `da78ecc3177e9435191ff100a63aa298ad27c22d`; preserve original refs and history. |
| R01 | Done | Product contract, audit, evidence and this single backlog. |
| R02 | Done for revival | Guard inherited upstream publishers/stale jobs; pin recovery actions and restrict token permissions. Default branch corrected; remaining enforcement/settings verification stays an R19 gate. See [maintenance](docs/revival/MAINTENANCE.md). |
| R03 | Done | Real-library core and HTTP acceptance on PHP 8.3/8.4/8.5. |
| R04 | Done | Locked distribution, Composer validation/platform/advisory checks and recorded dependency evidence. Audit results are dated. |
| R05 | Done | Reproducible package footprint, page-count latency and memory fixtures with machine/runtime and output hashes. |
| R06 | Done | Reproduce and fix core regressions: theme APIs, numeric IDs/keys, sorting, routing and plugin/discovery behavior. |
| R07 | Done for tested range | PHP 8.3–8.5, DOM/native mbstring; paired parser update and explicit DateTime migration. No silent locale conversion or untested-runtime support. |
| R08 | Done for tested profiles | Native API 4 package; separate pinned API 3 theme/PicoDeprecated profile and synthetic migration. Other themes/plugins need their own preview. |
| R09 | Done for tested profiles | Read-only Apache/Nginx/root-domain/proxy HTTP protection. TLS, IIS, panels and subdirectories remain outside acceptance. |
| R10 | Done locally/CI | ZIP/tar manifests, SBOM, checksums, clean install, reproducibility and directory-switch rollback. Public release is R19. |
| R11 | Open | User/support/install/migration guidance and live intake verified; one real-site pilot and hosting acceptance remain. Repository enforcement proposals need specific authorization. |
| R12 | Done | Remove quadratic membership lookup with nested/conflicting/hidden-page regression evidence. |
| R13 | Done for measured hotspot | Profile discovery/metadata/sorting/Twig; tied-author position map improves measured fixture with identical HTML/order hashes. No new cache/parser rewrite without evidence. |
| R14 | Done for measured scope | Minimal distribution and generated-launcher trimming; seven libraries and license notices retained. Record net package growth honestly. |
| R15 | Done for starter profile | Semantic keyboard/mobile/light/dark theme; 40 native automated cases plus manual narrow-view/skip checks. Actual zoom and assistive-technology observation remain open acceptance work. |
| R16 | Open | Observe a beginner extracting, configuring, editing/publishing, backing up/restoring. Under five minutes on a prepared host is a target, not a measured claim. |
| R17 | Done for file contract | Human/external-agent Markdown/YAML examples, preview and restore; no AI runtime, writable HTTP API or MCP in core. |
| R18 | Open | Decide independent compatibility/governance commitments with community evidence. No official handover is agreed. |
| R19 | Open | Owner-approved independent prerelease only after artifact, migration, licenses, reporting, maintenance scope and beta evidence are reviewed. Stable needs a separate decision and broader evidence. |
| R20 | Open | Sustainable report/security/dependency/runtime review and contributor participation; no SLA without capacity. |

## Product and operating rules

Publish files, not a platform. Keep readable Markdown/YAML, paths and Twig
compatibility where practical. No mandatory database, admin UI, accounts,
background workers, analytics, client framework or external service. An editor
or external agent writes the same files; the core does not call AI services.
Git is optional for a beginner and useful for review/automation.

Prefer measured simplifications using maintained libraries. Do not chase feature
parity or replace parsers merely to reduce bytes. A smaller package must not add
hosting or maintenance complexity. Preserve MIT attribution and third-party
notices. Small reviewable PRs target `revival`; reproduce bugs before fixing them
and identify tests actually run. Discuss compatibility breaks before integration.

Keep historical branches, upstream, other projects, domains and production
settings outside recovery changes. No force pushes, release, tag, deployment or
settings change is authorized by a checked roadmap item. Security-sensitive
findings use the [private policy](SECURITY.md). English is the public documentation
language; Spanish working discussion is welcome.

## M005 — consolidation and optional CabrOS acceptance

PR [#12](https://github.com/komete4/Pico/pull/12), merged in `bad311bc`, implements CabrOS as an optional
API 4 theme selected with `theme: cabros`. M005 reconciles it with the current
README/intake documentation and reviews actual theme behavior, packaging and
accessibility. The native distribution/default, engine and seven-library lock
remain separate. Authentic captures show the optional theme; the native capture
remains available for comparison. Green technical checks do not grant visual
acceptance or permission to change the default.

- Reconcile branches, merged PR ancestry, worktrees and dated settings evidence;
  preserve historical refs, frozen candidates and existing local previews.
- Close reproduced CabrOS regressions with focused tests, then rerun checks on
  the reconciled candidate. Record the exact source and artifact hashes.
- Keep README product-focused, the manual instructional and technical documents
  responsible for evidence. Update this backlog instead of opening another.
- Prepare new native/manual/optional-theme archives and isolated local previews
  in fresh paths. A manual GKS installation belongs to the owner; no server action
  is authorized.
- Frozen native/manual candidates at `62a465b` pass the recovery workflows and
  match Windows/Linux byte-for-byte. Native remains 379 files / 1,642,469 bytes;
  the 29-page manual is 410 files / 1,808,033 bytes and passes 115 HTTP requests.
  Their [source-bound manifests](docs/revival/metrics/mission005/candidates.json)
  are separate from the still-unmerged optional theme and older frozen artifacts.
- The optional CabrOS proposal is integrated. Selecting it as the native default,
  choosing a release identity and publishing remain separate owner decisions.

## Evidence records

- Spanish manual: [scope, separate ZIP and validation](docs/revival/MANUAL.md).
  The expanded demo preserves the minimal native package and seven-library
  engine. Instructions and scripted checks do not close R11/R16; the user's
  future manual session records their technical experience honestly. Other
  acceptance, reporting and owner-decision gates remain as ordered above.
- [Current evidence and its limits](docs/revival/STATUS.md).
- M001: [audit](docs/revival/AUDIT.md), [core review](docs/revival/CORE-REVIEW.md)
  and [dependencies](docs/revival/DEPENDENCIES.md).
- M002: [stabilization/profile](docs/revival/STABILIZATION.md),
  [dates](docs/revival/DATES.md), [migration](docs/revival/MIGRATION.md)
  and [theme/publishing](docs/revival/PUBLISHING.md).
- M003: [validation and beta preparation](docs/revival/MISSION003.md),
  [independent review](docs/revival/M003-REVIEW.md) and [beta gates](docs/revival/BETA.md).
