# Pico revival roadmap

Experimental independent continuation in `komete4/Pico`. Maintenance decision recorded
2026-12-04. Earlier mission records retain their dated baselines.
[Experimental beta 0.1.0-beta.1](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1)
is published from `1c9f353265ce14dcf42542e1afa43c612c9d66a1` after its seven green
checks. Its frozen packages retain that source and their published checksums.
This is the **single ordered backlog**; mission records retain completed evidence,
not parallel plans. No official succession or stable release is implied.

## Current position

The current development milestone closed on 4 December 2026. The [demo](https://pico.gks.es/)
and published beta remain available. Maintenance is on demand. A reproducible
user issue, a specific need on a site using Revival, or a contributor ready to
maintain a change can reopen the relevant item. There is no support SLA or
target date for a stable release.

M001 established the tested core and installable package. M002 stabilized dates,
paths, sorting and the native theme. M003 fixed the reproduced date-metadata
regression and prepared a real demo, human observation kit and isolated container
context. Later PRs #7–#11 and #13–#14 integrated the product README, complete
Spanish manual, maintainer guidance and verified community-settings changes.
M006 #19/#20 and the subsequent #22/#24/#25/#26 work are integrated. The accepted
baseline and the authorized beta publication gates are in [STATUS.md](docs/revival/STATUS.md).
[Current status and exact metrics](docs/revival/STATUS.md) separate source
acceptance from older measured artifacts; [changes](docs/revival/CHANGES.md)
link the merged PRs.

Technical installation and synthetic migration/rollback are verified. The
[30 November K4 LAB session](docs/revival/user-test/ASSISTED-2026-11-30.md)
records assisted owner installation, 10 internal HTTP/7 public HTTPS checks,
CabrOS and manual `content/hola.md` publication, including installation friction.
It is not independent beginner acceptance; R16 remains open. Initial build origin
is reconstructed, but the edited live snapshot/mounts/full image remain needed.

## Plugin review and Pico Local · 2026-12-04

The [legacy plugin review](docs/revival/PLUGIN-REVIEW.md) records 116 GitHub repositories,
11 optional Composer packages and 13 observations with sources.
Four follow-ups are integrated in `revival` after the published beta:

- [#48](https://github.com/komete4/Pico/pull/48) adds the optional PicoRobots sitemap.
- [#49](https://github.com/komete4/Pico/pull/49) adds a curated `llms.txt` to the editorial site.
- [#51](https://github.com/komete4/Pico/pull/51) adapts optional Search for the bilingual handbook.
- [#53](https://github.com/komete4/Pico/pull/53) adapts optional Tags and Pagination for filtered archives.

The [existing-site report](https://github.com/komete4/Pico/issues/37) and
[compatibility issue](https://github.com/komete4/Pico/issues/45) await the installed
Cutter and TwigGetUrl sources and revisions. The [remaining plugin survey](https://github.com/komete4/Pico/issues/46),
including the RSS cookbook trial, is parked pending a site that needs it.

The [lightweight Windows alpha](https://github.com/komete4/Pico/releases/tag/pico-local-v0.1.0-alpha.1)
is public. The complete private kit passed first launch, browser display, Notepad editing
and close/reopen persistence on clean Windows 11 x64 offline with a standard account.
On that same clean image the lightweight kit stopped with its missing Visual C++ runtime
message. Publication of the complete kit is pending CRT redistribution evidence and LGPL
rebuild/relink materials. The [test receipt](https://github.com/komete4/Pico/pull/41#issuecomment-7361439427)
and [evidence PR](https://github.com/komete4/Pico/pull/42) carry the details.

## Current installation follow-up · #30

[#30](https://github.com/komete4/Pico/issues/30) adds a reviewed one-command Linux
installer for the **existing published native Compose kit**, pinned to
`revival-v0.1.0-beta.1`. It verifies the package before extraction, starts only a
local Docker project and retains owner content/configuration on rerun. The
[English](docs/revival/ONE-COMMAND.md) and [Spanish](docs/revival/UN-COMANDO.md)
guides describe requirements, stop, backup and recovery. PR #34 is integrated;
its disposable-Linux evidence and the #35 guide links retain their own scope.
[PR #35](https://github.com/komete4/Pico/pull/35) placed the command in both installation guides.
The plugin review and Pico Local follow-ups are tracked above.

## Native Coolify panel pilot · #31

[#31](https://github.com/komete4/Pico/issues/31) is verified on Coolify **4.7.10**
in two new K4 LAB resources. Docker Compose Empty accepted the published native
`0.1.0-beta.1` kit with only five absolute-path substitutions. Panel Restart
replaced the container while retaining every edited content/configuration hash.
A stopped-resource backup restored all **405 files** identically in a separate
directory before its own URL/path overlay; that copy also deployed from the panel.
Both resources passed health, UID 33/read-only/write-denial and public HTTPS
checks. [EN](docs/revival/COOLIFY.md) / [ES](docs/revival/COOLIFY-ES.md) contain the
recipe, exact Compose and [dated evidence](docs/revival/metrics/coolify-panel-2026-12-01/evidence.json).
The pilot does not modify `pico.gks.es`, other services or released assets.
R11 gains this hosting profile; R16 independent beginner acceptance remains open.
The [official catalogue](https://github.com/komete4/Pico/issues/32) and
[other hosting panels](https://github.com/komete4/Pico/issues/33) were deferred.

## Historical #23 follow-up · before #24–#26 integration

The following candidate state predates the accepted baseline above.

The bounded [#23](https://github.com/komete4/Pico/issues/23) candidate corrects
root crawler-file fallback: native default-allow robots, and real 404s for absent
optional sitemap/llms files. No sitemap or llms file is published in this scope.
Local native ZIP/tar and preview checks pass; verify exact-head CI in the linked
PR before coordinated two-file deployment approval and post-deployment PSI.
Preserve the live owner's newer
theme/CSS/appearance script, configuration and hola by the reviewed
[delta/rollback procedure](docs/revival/DEPLOYMENT.md#issue-23-root-crawler-documents).
Core, themes and configuration are unchanged; frozen `179e449`, `7ef71c2` and
`f54234a` packages retain their original sources and hashes.

## Earlier beta decision sequence, recorded before #22 integration

1. **R10/R19 — accept the prepared beta and finish its publication checks.**
   The owner retains B's editorial concept and requests smaller headings and
   header navigation before final visual acceptance. The revised CabrOS preview
   is [8141 EN](http://127.0.0.1:8141/) / [ES](http://127.0.0.1:8141/es), with
   desktop document sidebar and native mobile disclosure. Review that bounded
   adjustment in PR #22 before promoting new beta assets; no core/content/route
   change or wider redesign is included.
   Editorial B, English first with complete Spanish, is packaged as distribution
   `0.1.0-beta.1` from frozen **package source `179e449f6da62f0446c43cdd50e135f0bf42eb72`**.
   The [final candidate record](docs/revival/metrics/mission006/beta-final.json)
   owns its six actual assets, hashes, sizes and evidence. M006 #19/#20 integration
   is complete and verified. [PR #22](https://github.com/komete4/Pico/pull/22)
   retains final CI; all required checks must be green before publication and
   PR #22 will not be merged before final owner acceptance. A later documentation-only
   receipt records that package source; the existing files retain their earlier
   presentation and are never overwritten or relabelled by this visual proposal.
   [BETA.md](docs/revival/BETA.md) is the single acceptance checklist. Historical
   `f54234a` files remain separate.
2. **R11 — prepare the actual site switch.** Complete the real owner inventory,
   verified backup and restore-in-copy, then review the concrete Coolify
   image/mount/config diff. Preserve hola and all owner files. The
   [existing procedure](docs/revival/BILINGUAL-ROLLOUT.md) requires separate host
   authorization; no live update has been performed here. This is the server
   update gate, not an automatic prerequisite for a bounded beta publication.
3. **R18/R19/R20 — approve the bounded public beta.** Use BETA.md as the one final
   acceptance checklist: artifact identities/licenses, applicable security and
   accessibility results, maintenance scope, prepared `0.1.0-beta.1` assets and English
   draft under `komete4`. Release/tag, registry, server and upstream actions each
   need explicit approval. No invented download URLs or official succession.
4. **Defer further product work.** Pico Local stays an idea in
   [#21](https://github.com/komete4/Pico/issues/21); Trilium migration and new core
   features are outside this closure. Independent beginner/assistive-technology
   work remains explicit future evidence, not a reason to expand the product.

## Historical M006 — bilingual publication and frozen preparation

- **[#17](https://github.com/komete4/Pico/issues/17), R11/R17:** complete EN/ES
  presentation and handbook. English root, Spanish home `?es`, preserved Spanish
  chapter URLs, explicit same-unit pairs, language-filtered menus and real 404s.
  The [route table](docs/revival/BILINGUAL.md) precedes implementation. Preserve
  owner-authored files such as `?hola`; their source is not in this repository.
  Integrated in [PR #19](https://github.com/komete4/Pico/pull/19), merge `8a31348`:
  59 Markdown files, 28 real pages per language, three localized error documents,
  complete examples/assets/package instructions and a paired editorial overlay.
  The historical `f54234a` native package differs from `bad311bc` only in its
  build manifest; new versioned packages need their own byte inventories.
  Both offline upgrade profiles pass old/new/old checks and four collision stops;
  [the rollout proposal](docs/revival/BILINGUAL-ROLLOUT.md) preserves owner files
  instead of overlaying a ZIP. Full no-JavaScript page/route/browser checks belong
  to the linked candidate CI and reports, not a human-accessibility certification.
- **[#18](https://github.com/komete4/Pico/issues/18), R10/R11:** reuse existing ZIP,
  manual and protected container builders for clear ZIP vs source instructions
  and a local Compose/Coolify build-and-run contract with persistent host data.
  Check edit/recreate/backup/restore without giving the web worker write access.
  Integrated in [PR #20](https://github.com/komete4/Pico/pull/20), merge `f04cb61`;
  its four merge workflows/seven jobs pass. Preparer `1fab3d8` already passes 13
  input/rejection checks and real disposable Docker CI for
  native/manual startup, 45/24 HTTP requests, host edits, recreation, all-data
  restore, the Coolify Compose variant and rollback to the exact previous image.
  Docker is absent on WIN11-WORK. The subsequent #31 pilot verified the native beta in Coolify 4.7.10.
  Registry/architecture/maintenance choices remain a proposal, with no image push.
- [Frozen candidate metrics](docs/revival/metrics/mission006/candidates.json)
  bind the historical archives to clean `f54234a`, separately from the installation
  preparer's commit. That frozen native ZIP has 379 files/520,956 bytes; the lab manual
  is 443 files/662,926 bytes (+33 files/+63,599 ZIP bytes over `bad311bc`).
  CabrOS remains optional, with no new runtime library or product JavaScript.
- **R16:** the assisted session and its installation friction are now recorded;
  total installation time/help counts, independent beginner success and real-site
  restoration remain unverified. Actual zoom/assistive technology are separate.
- The owner accepted B and the ordered integrations. Beta `0.1.0-beta.1` now
  has six prepared assets bound to package source `179e449`, including the 69-Markdown website. The
  distribution version is separate from inherited core/API numbering. The native
  ZIP is 521,039 bytes (+83 from historical f542); only INSTALL and its manifest
  differ, adding 248 extracted bytes. Core/default theme/lock remain identical.
  Final owner acceptance, required PR22 CI, maintenance/limits and the concrete
  release/tag action remain distinct from preparation. Registry, server/settings
  and community actions require separate authorization. A later documentation-only receipt
  neither changes those package hashes nor reattributes historical f542 files.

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
| R09 | Done for tested profiles | Read-only Apache/Nginx/root-domain/proxy HTTP protection; #31 adds actual Coolify 4.7.10 HTTPS/read-only acceptance. IIS, other panels/versions and subdirectories remain outside acceptance. |
| R10 | Done locally/CI | ZIP/tar manifests, SBOM, checksums, clean install, reproducibility and directory-switch rollback. Public release is R19. |
| R11 | Open for remaining profiles | User/support/install/migration guidance and live intake verified; #31 native Coolify panel redeploy/restore passed. Independent real-site migration and other hosting profiles remain. Repository enforcement proposals need specific authorization. |
| R12 | Done | Remove quadratic membership lookup with nested/conflicting/hidden-page regression evidence. |
| R13 | Done for measured hotspot | Profile discovery/metadata/sorting/Twig; tied-author position map improves measured fixture with identical HTML/order hashes. No new cache/parser rewrite without evidence. |
| R14 | Done for measured scope | Minimal distribution and generated-launcher trimming; seven libraries and license notices retained. Record net package growth honestly. |
| R15 | Done for starter profile | Semantic keyboard/mobile/light/dark theme; 40 native automated cases plus manual narrow-view/skip checks. Actual zoom and assistive-technology observation remain open acceptance work. |
| R16 | Open | Assisted owner installation/publication is recorded separately. Observe an independent beginner extracting, editing/publishing and backing up/restoring; five minutes remains an unmeasured target. No such claim is required for a bounded experimental beta. |
| R17 | Done for file contract | Human/external-agent Markdown/YAML examples, preview and restore; no AI runtime, writable HTTP API or MCP in core. |
| R18 | Open | Decide independent compatibility/governance commitments with community evidence. No official handover is agreed. |
| R19 | Experimental beta published | [Release `revival-v0.1.0-beta.1`](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1) was published from `1c9f353`. A stable release needs a separate decision and broader evidence. |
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

## Historical M005 — consolidation and optional CabrOS acceptance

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
