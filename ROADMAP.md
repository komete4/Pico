# Pico revival roadmap

Experimental independent continuation in `komete4/Pico`. Reviewed 2026-11-30
against `revival` base `91f7b30e8a895fd3457710d3e52ad12a6444f91a` for M004.
This is the **single ordered backlog**; mission records retain completed evidence,
not parallel plans. No official succession or stable release is implied.

## Current position

M001 established the tested core and installable package. M002 stabilized dates,
paths, sorting and the native theme. M003 fixed the reproduced date-metadata
regression and prepared a real demo, human observation kit and isolated container
context. All three recovery workflows pass on the accepted merge head.
[Current status and exact metrics](docs/revival/STATUS.md) separate source
acceptance from older measured artifacts; [changes](docs/revival/CHANGES.md)
link the merged PRs.

Technical archive installation and synthetic migration/rollback are verified.
Human usability and real-site adoption are still unobserved. On 2026-11-30 the
owner changed the default branch to `revival` and enabled Issues; both settings
were read back, with historical refs preserved. The two issue forms and PR/security
policy are present on the default branch. Actual chooser/private-route verification
and enforced branch checks remain open; see [beta gates](docs/revival/BETA.md).

## Next decisions, in order

1. **R11 / R16 — observe use.** Run the existing
   [fresh-archive beginner protocol](docs/revival/user-test/OBSERVER.md); record
   experience, language, host setup, time, failures, help and restore result.
   Complete actual browser zoom/GUI editing and assistive-technology observations.
   Do not replace these with scripted HTTP or reduced-viewport results.
2. **R11 / R18 / R20 — finish intake verification.** The owner has enabled Issues
   and selected `revival` as default. Verify the actual issue chooser and private
   reporting route, then enforce the reviewed branch checks and read back the
   remaining settings in [BETA.md](docs/revival/BETA.md).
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
| R11 | Open | User/support/install/migration guidance prepared; intake verification and one real-site pilot remain (Issues enabled and default branch corrected). |
| R12 | Done | Remove quadratic membership lookup with nested/conflicting/hidden-page regression evidence. |
| R13 | Done for measured hotspot | Profile discovery/metadata/sorting/Twig; tied-author position map improves measured fixture with identical HTML/order hashes. No new cache/parser rewrite without evidence. |
| R14 | Done for measured scope | Minimal distribution and generated-launcher trimming; seven libraries and license notices retained. Record net package growth honestly. |
| R15 | Done for starter profile | Semantic keyboard/mobile/light/dark theme; 40 native automated cases plus manual narrow-view/skip checks. Actual zoom and assistive-technology observation remain open acceptance work. |
| R16 | Open | Observe a beginner extracting, configuring, editing/publishing, backing up/restoring. Under five minutes on a prepared host is a target, not a measured claim. |
| R17 | Done for file contract | Human/external-agent Markdown/YAML examples, preview and restore; no AI runtime, writable HTTP API or MCP in core. |
| R18 | Open | Decide independent compatibility/governance commitments with community evidence. No official handover is agreed. |
| R19 | Open | Owner-approved independent prerelease only after artifact, migration, licenses, reporting, maintenance scope and beta evidence are reviewed. Stable needs a separate decision and broader evidence. |
| R20 | Open | Sustainable report/security/dependency/runtime review and contributor participation; no SLA without capacity. |
| R21 | Implemented; owner review pending | Optional CabrOS API 4 theme, separate installable ZIP, real manual/personal/minimal previews, CSS design system and browser/PHP evidence. Review the identity and README screenshot proposal before selecting a default. See [M004](docs/revival/CABROS.md). |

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

## Visual direction — optional M004 candidate

M004 implements an optional FOCO/FOCUS/CabrOS-inspired API 4 theme: monochrome
editorial typography, a restrained grid, hierarchical navigation, system fonts
and automatic light/dark appearance. Its separate ZIP adds no runtime library,
remote font or product JavaScript. The existing native starter remains unchanged.
[Delivery and evidence](docs/revival/CABROS.md), the
[design rationale](docs/revival/CABROS-DESIGN.md) and
[installation guide](themes/cabros/README.md) support owner evaluation.

The identity, a future default change and replacing the historical README image
remain separate owner decisions. A real screenshot and labelled composition are
prepared as a proposal. Browser reflow is tested; actual browser zoom and
assistive-technology observation remain distinct manual acceptance work. A
persistent appearance selector is documented as a separate possible enhancement.
This presentation work does not replace or postpone the existing beta gates.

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
