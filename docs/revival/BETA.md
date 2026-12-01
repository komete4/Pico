# Independent revival: beta readiness and contributor intake

This is a preparation and decision record for **komete4/Pico**, not a beta
announcement, public tag, stable release or claim of official Pico succession.
Integrated `revival` now includes #19 at `8a31348` and #20 at
`f04cb61c62dc2bd95a77894436607ccb671e74ed`, following the owner's accepted
order. #19's three merge workflows passed, followed by all four workflows/seven
jobs on #20's exact merge, including beta preparation 46611680244. The earlier `bad311bc` remains a historical baseline.
[STATUS.md](STATUS.md) owns exact-head CI and artifact evidence;
[CHANGES.md](CHANGES.md) distinguishes integrated work from prepared PRs.

## Current acceptance

Review snapshot: **2026-12-01**. The owner selected **B: “Your website is a
folder”**, English first with complete Spanish, and authorized #19 → CI → #20 →
CI. #19 merged as `8a313487af67f65b82af8439424f2836976d211b` and its functional,
server and beta workflows passed before #20 merged as `f04cb61`. All four
workflows/seven jobs on #20 now pass, completing the ordered integration checks. The previously green composition `e855e4a` and frozen
`f54234a` packages keep their original evidence identities.

Measured M003 and frozen manual artifacts retain their original commit/hash
identities; the selected new beta package needs its own checksums and checks.
Green automation does not replace
a human beginner session, actual zoom/editor/assistive-technology observations,
a real-site pilot or owner approval of an artifact/communication.

Default `revival`, Issues, the live chooser and fork-owned private reporting are
now verified. They are completed intake work, not remaining requests to enable
those settings. Governance/enforcement proposals below are still unexecuted.
The optional CabrOS theme is integrated; the native starter remains the default.
M006 [#17](https://github.com/komete4/Pico/issues/17) and
[#18](https://github.com/komete4/Pico/issues/18) are integrated through #19/#20.
The remaining beta work is final verification, packaging and explicit publication
acceptance; the integration decision does not authorize changing the live server.

The [30 November assisted K4 LAB session](user-test/ASSISTED-2026-11-30.md)
is now documented: verified packages, reported 15.5-second Docker build,
healthy unprivileged container, 10 internal HTTP and seven public HTTPS checks,
CabrOS installation and manual publication of `content/hola.md`. SSH/transfers,
manual build/Coolify setup and PowerShell/Linux confusion caused real friction.
The 15.5 seconds measures the build, not installation ease or total elapsed time.

This is genuine assisted functional use, **not independent beginner acceptance**.
R16 remains open. Initial `bad311bc`/archive/demo provenance is reconstructed;
the edited live tree, current mounts and full image identity need an actual
snapshot. Earlier audit snapshots are not silently rewritten as new evidence.
Actual zoom, assistive technology and real-site upgrade/restore remain distinct.

## Intended experimental beta scope

The prepared native API 4 package publishes trusted Markdown files on PHP
8.3–8.5 with native DOM/mbstring. It contains seven deliberate locked runtime
libraries, one theme and no mandatory administration interface, database,
external service or AI. Preserve original MIT authorship and dependency notices.
The historical API 3 theme/PicoDeprecated integration is a separate tested
profile, not a promise that arbitrary old plugins/themes work unchanged.

The current server acceptance profiles are documented in [DEPLOYMENT.md](DEPLOYMENT.md).
Unsupported/unobserved hosting combinations remain explicit limits, not implied
compatibility. The real project demo is `demo-site`; it is not another CMS layer.
K4 LAB uses Coolify. Any implementation-led server change needs separate
authorization; its initial build origin is reconstructed, while the subsequently
edited live inventory, current mounts and full image identity remain unverified.
Production deployment is not an automatic prerequisite for a limited experimental
beta, and beta approval does not authorize deployment.

<a id="minimum-evidence-before-an-external-beta-invitation"></a>

## Single definitive beta checklist

This is the release acceptance checklist for the [existing roadmap](../../ROADMAP.md),
not another product backlog. A missing required item blocks **its stated action**;
site deployment and an upstream post each require their own authorization.

| Existing work | Scope | Already checked | Required before the next action |
| --- | --- | --- | --- |
| R11/R15: presentation | M006 integration / public beta | Owner accepted editorial B, English first and complete Spanish; existing 48 captures and automated keyboard/mobile/contrast evidence retained. | Preserve that decision. Record any still-unchecked selected-page keyboard/zoom observations and issues; do not turn homepage acceptance into an accessibility certification. |
| R03/R10: integration | Complete for the merged inputs | #19 merged `8a31348` and passed all three merge workflows before #20 merged `f04cb61`; all four #20 workflows/seven jobs now pass, including beta 46611680244. | Retain exact-merge evidence. The new final beta package must still carry its own source/manifest and matching validation; integration success is not a release action. |
| R04/R09/R14: security and licenses | Public beta | Seven locked libraries, real advisory/platform checks, MIT/third-party notices, private-file denial and read-only server profiles. | Confirm no unresolved blocking finding; use the integration checks for the selected commit and retain the evidence. Recheck advisories only if the release is delayed or inputs change. Do not promise universal security. |
| R10/R19: downloadable distribution | Public beta | Seven historical frozen native/manual/theme/Compose archives retain hashes and checks. B is selected; durable public wording and a new 69-Markdown editorial ZIP are being prepared. | With merge verification complete, package the selected beta once from its final clean source; record its new versioned manifest, hashes, sizes and matching checks. Approve the actual public asset catalog/download names. Preserve every f54234a original; its 59-page manual hash is not the B69 identity. |
| R11/R16: human use and accessibility | Public beta | Assisted owner installation/publication is documented separately from automation. | Publish the limits: assistance was needed, total install time is unmeasured, independent beginner validation is pending. Actual selected-page keyboard/zoom review must have a result; no accessibility certification claim. |
| R11: site update | Server update only | Bounded copy/rollback fixtures and the [Coolify preservation procedure](BILINGUAL-ROLLOUT.md). | Capture the actual resource/mount/image definition and live owner snapshot; verify backup and restoration in a copy, preserve hola/config/other owner files, review the exact diff, then obtain explicit deployment authorization. Verify post-update EN root/ES, content/private/404 behavior and rollback triggers. |
| R18/R20: maintenance | Public beta | Fork-owned issue/security intake works; PHP 8.3–8.5 are the tested range. | Owner confirms `komete4` as the best-effort contact/maintainer and accepts the initial support limits. Decide the concrete enforcement/alerts proposal below without pretending it is already applied. No SLA or untested plugin/architecture promise. |
| R18/R19: version and communication | Publication | Independent distribution `0.1.0-beta.1`, final asset catalog and [English community draft](COMMUNITY-DRAFT.md) are in preparation. | Owner approves the exact versioned manifest/commit/limits and concrete release action. Keep distribution numbering separate from core/API. Separately approve registry, site or upstream actions; verify real links before announcing downloads. |

A limited experimental beta can invite independent testing with R16 still open,
provided that limitation is explicit and the owner accepts the scope. Independent
beginner success remains necessary evidence before claiming easy unassisted use
or a measured five-minute install. This decision does not convert the assisted
trial into an independent one or relax an actual installation/security defect.

This preparation reconciles phase-specific copy in the native/manual entry
points without inventing published assets: release links are conditional on
availability and CI artifacts remain tied to an identified source/manifest.
The accepted B homepage and that small wording/version change justify **one**
final packaging/validation now that integration verification is complete. They do not justify
rebuilding the old frozen artifacts, reattributing their hashes or adding product
features. M007/Pico Local and #21 remain deferred.

## Owner acceptance

The owner accepted **B: editorial homepage, “Your website is a folder”** (8111),
English first with complete Spanish, and the ordered integrations. **A: complete
manual homepage** (8110) remains a comparison reference, not a pending selection.
Both use optional CabrOS; the native package keeps its native default theme.

**Accepted presentation: B.** Its short headline, Markdown/files message
and three entry points explain Pico before presenting the reference material.
The complete manual remains one link away. A is useful for documentation-first
reading but starts with more prose. This is a presentation choice, not a feature
or performance change. B has 69 Markdown files including translated hubs/specimens;
the frozen base manual has 59. The new B ZIP needs its own final source/hash;
it must not borrow a 59-page manual hash.

| View on WIN11-WORK | English | Spanish |
| --- | --- | --- |
| A: manual homepage | [8110](http://127.0.0.1:8110/) | [8110/es](http://127.0.0.1:8110/es) |
| B: editorial homepage | [8111](http://127.0.0.1:8111/) | [8111/es](http://127.0.0.1:8111/es) |

The local comparison is `artifacts/beta-review-2026-12-01/index.html`; it reuses
frozen `f54234a` captures in EN/ES at 1440/390 CSS px. These local files/previews
are not public URLs or evidence of actual zoom.

The B selection is recorded above. Retain the owner's pages/device/assistance
notes and any reported issues. For still-unchecked observations, check the EN/ES switch
for `/aprender/markdown`, the mobile Menu/Índice jump and independent skip link,
visible keyboard focus, and actual browser zoom at 200% (reset afterwards).
Retain the observed result before public beta; do not mark unchecked items passed.
A 200% EN/ES spot check on historical `f54234a` B recorded no horizontal overflow
and working skip navigation. The ES Índice action and reset to 100% were limited
by the CUA helper block; those observations are not marked passed. Evidence is
retained under `artifacts/beta-final-qa/`. This result belongs to that historical
input, not automatically to the new final B69 ZIP.
Homepage acceptance permitted the ordered PR integration, now performed; it
does not authorize server/release changes.

## Future improvements, outside this beta closure

- R16: independent beginner trial and measured unassisted installation; retain the
  existing observer kit instead of creating another protocol.
- R15: broader assistive-technology/device/hosting evaluation; disclose the current
  narrow scope and treat a reported blocking regression as a blocker.
- R11: additional real-site migrations and third-party theme/plugin combinations.
- R20: broader architecture support, prebuilt registry delivery or stronger
  maintenance commitments only after capacity and evidence exist.
- Pico Local stays deferred in [#21](https://github.com/komete4/Pico/issues/21).
  Trilium migration and new core features are outside this scope.

## Verified repository state

The recorded 2026-11-30 [maintenance snapshot](MAINTENANCE.md#repository-and-inherited-automation)
and [machine-readable record](metrics/mission005/community.json) centralize the
2026-11-30 read-back. Default `revival` and Issues are enabled; the actual chooser
shows both recovery forms and the private/security-scope links. Private reporting
is API-enabled and the public Security page shows the fork policy/report button.
No issue or vulnerability report was submitted during verification.

`revival` remains unprotected with no rulesets. All actions are allowed without
repository-wide SHA enforcement, although recovery sources themselves pin them.
The historical snapshot had nine active registrations: three recovery and six inherited; guarded
publisher/stale jobs are not the same thing as disabled registrations. Dependency
alerts and automated security fixes remain off. Read-token/no-autoapproval and
secret-scanning/push-protection settings are already correct and should remain.

## Remaining repository proposal

These repository-only changes require a separate owner authorization. Do not
repeat the completed default-branch or Issues actions:

1. Add a rule targeting **only `revival`**: require a PR, successful checks and
   resolved conversations; block force pushes/deletion. Verify the final check
   names before enforcing `functional (8.3)`, `functional (8.4)`,
   `functional (8.5)`, `theme`, `apache-nginx`, `beta-local` and `local-compose`. Initially require
   **0 approving reviews** because a sole maintainer cannot approve their own
   PR; retain the project's written review/owner decision. Add independent
   approval when another reviewer is available. No automation bypass is proposed.
2. Retain read token defaults and **Actions may approve PRs = false**. Restrict
   actions to the three currently pinned action references and require full
   SHAs where available:
   `actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803`,
   `actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02`, and
   `shivammathur/setup-php@d52fc211a0436f8839a587b3b5b8efddab4744ea`.
   Retain the **Revival functional checks**, **Revival deployment checks**,
   **Beta preparation checks** and **Container installation checks** workflows
   after integration. Disable the six registered inherited
   workflows (`build.yml`, `test.yml`, `test-pr.yml`, `deploy-branch.yml`,
   `deploy-release.yml`, `stale.yml`) through repository workflow settings,
   preserving their historical source refs. Confirm the recovery workflows still
   pass after any authorized restriction.
3. Enable **Dependabot vulnerability alerts**. Keep automatic security-fix PRs
   disabled initially: the seven-package prepared lock is updated through focused
   tested maintenance. Keep private vulnerability reporting, secret scanning and
   push protection enabled. Read back each authorized change and its outcome.

This proposal does not authorize tags/releases, public announcements, Packagist,
upstream edits, extra secrets or production deployment. Intake is verified;
enforcement/alert proposals and the human/pilot/artifact decision remain distinct
work. The [roadmap](../../ROADMAP.md) is the single ordered backlog.

## Maintenance and version naming

Use small reviewed PRs into `revival`, keep the lock/acceptance evidence attached
to the chosen source, triage reproducible reports and security updates as
capacity permits. There is no promised review cadence or response SLA, no
automatic inactivity closure in the recovery process, and no obligation for the
original authors to support this fork.

Keep historical core/API numbering intact until a separately reviewed version
decision. A future experimental artifact must identify itself as the
**independent revival**, give its exact source/hash, and distinguish a prerelease
from stable. Semantic Versioning remains the reference for API/configuration
compatibility; do not claim the official Pico 3 release or reuse upstream assets
as evidence of succession. Independent distribution **`0.1.0-beta.1` is being
prepared**, separate from the inherited core version and API4. Its versioned
distribution manifest must record the actual final source and asset hashes;
no public tag/release is established here. Keep the #19/#20 integration commits
and installer origin distinct from the final package source. Frozen `f54234a`
archives stay historical inputs, not the new B69 release identity. The
[earlier asset catalog](metrics/mission006/beta-assets.json) and local
`artifacts/beta-review-2026-12-01/downloads/` preserve those review copies; final
beta filenames and hashes will be recorded after packaging, before any upload
or announcement.

The intended final catalog has **six** assets: native ZIP and tar, the selected
B69 website ZIP, optional theme ZIP, and native/website Compose ZIPs. The older
seven-file review catalog remains historical; it does not add an unselected A
manual to the new beta release. Final filenames and hashes are not assigned by
that older catalog.
