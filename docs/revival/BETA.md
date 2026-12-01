# Independent revival: beta readiness and contributor intake

This is a preparation and decision record for **komete4/Pico**, not a beta
announcement, public tag, stable release or claim of official Pico succession.
The current consolidation baseline is accepted `revival`
`bad311bcf73d342f2733b90733d90fd2253c3e85`, including the optional CabrOS
[PR #12](https://github.com/komete4/Pico/pull/12) and the M005 documentation.
[STATUS.md](STATUS.md) owns exact-head CI and artifact evidence;
[CHANGES.md](CHANGES.md) distinguishes integrated work from prepared PRs.

## Current acceptance

The three recovery workflows pass on that accepted baseline. Measured M003 and
frozen manual artifacts retain their original commit/hash identities; a new
candidate needs its own checksums and checks. Green automation does not replace
a human beginner session, actual zoom/editor/assistive-technology observations,
a real-site pilot or owner approval of an artifact/communication.

Default `revival`, Issues, the live chooser and fork-owned private reporting are
now verified. They are completed intake work, not remaining requests to enable
those settings. Governance/enforcement proposals below are still unexecuted.
The optional CabrOS theme is integrated; the native starter remains the default.
M006 [#17](https://github.com/komete4/Pico/issues/17) prepares the complete EN/ES
site while [#18](https://github.com/komete4/Pico/issues/18) reuses the established
artifact/build path for simpler installation. These candidates require review;
this work does not authorize merging, publishing or changing the live server.

The owner reports a manual installation and publication of `?hola`. A public
read-only crawl observes the working Spanish site and that extra page. Its
deployed commit, archive hash and PHP version are **not independently verified**.
This is real use evidence, not the R16 observation record: technical experience,
elapsed time, errors, assistance and backup/restoration have not been recorded.
Actual zoom, GUI/assistive-technology observation and a real-site upgrade/rollback
remain separate from synthetic fixtures.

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
authorization; the observed public site's exact deployed identity is unknown.
Production deployment is not an automatic prerequisite for a limited experimental
beta, and beta approval does not authorize deployment.

## Minimum evidence before an external beta invitation

An experimental beta can have documented limits. It still needs all of these
reviewed against the chosen commit/artifact:

- **No unresolved blocking regression.** Confirmed defects that prevent basic
  installation, publishing, safe file protection or recovery are fixed and
  covered by real tests. Record remaining nonblocking limitations honestly.
- **Green source and artifact checks.** PHP 8.3/8.4/8.5, native-theme/browser and
  deployment checks pass on the exact candidate. ZIP and tar install from empty
  directories, render real Markdown, publish/restore a file, and reproduce with
  the recorded toolchain. Include lock, SBOM, licenses, manifest and checksums.
- **Security and attribution are reviewable.** Preserve MIT/original author and
  third-party notices, keep advisory audit/platform checks current, exercise
  private-file/read-only protections, and provide the fork-owned private report
  route. Document the trusted-author/theme/plugin boundary and known limits.
- **At least one observed human installation/publishing session.** Record the
  participant's relevant experience, prepared hosting/tooling, actual steps,
  elapsed time, failures, assistance and the resulting page/backup restoration.
  A scripted install is separate evidence. Five minutes is a usability target,
  not a claim to advertise without observations. The real session remains
  pending until its evidence is recorded; do not invent a successful trial.
- **Migration and rollback are explicit.** Retain the tested old/new/old
  directory-switch evidence, explain date-format decisions with the practical
  [exercise](DATE-MIGRATION-EXERCISE.md), and state which legacy profile was tested.
  A localized site must choose an acceptable display policy; English DateTime
  names are not a transparent replacement for every old locale.
- **Contributor/reporting intake actually works.** The fork's current policy,
  contribution guide, PR template and issue forms are visible through GitHub's
  default branch, issues are enabled, and private vulnerability reporting stays
  enabled. Prepared files alone do not satisfy this gate.
- **The owner approves the concrete beta artifact and communication.** Identify
  its independent/experimental name, source commit, hashes, support scope and
  unresolved limits. A later tag/release, public announcement or deployment
  requires its own authorization. This document grants none of those actions.

Stable positioning needs a separate decision and broader adoption/hosting
evidence. Meeting a limited beta gate does not establish universal security,
plugin compatibility, accessibility certification or an upstream handover.

## Verified repository state

The current [maintenance snapshot](MAINTENANCE.md#repository-and-inherited-automation)
and [machine-readable record](metrics/mission005/community.json) centralize the
2026-11-30 read-back. Default `revival` and Issues are enabled; the actual chooser
shows both recovery forms and the private/security-scope links. Private reporting
is API-enabled and the public Security page shows the fork policy/report button.
No issue or vulnerability report was submitted during verification.

`revival` remains unprotected with no rulesets. All actions are allowed without
repository-wide SHA enforcement, although recovery sources themselves pin them.
Nine workflows are registered active: three recovery and six inherited; guarded
publisher/stale jobs are not the same thing as disabled registrations. Dependency
alerts and automated security fixes remain off. Read-token/no-autoapproval and
secret-scanning/push-protection settings are already correct and should remain.

## Remaining repository proposal

These repository-only changes require a separate owner authorization. Do not
repeat the completed default-branch or Issues actions:

1. Add a rule targeting **only `revival`**: require a PR, successful checks and
   resolved conversations; block force pushes/deletion. Verify the final check
   names before enforcing `functional (8.3)`, `functional (8.4)`,
   `functional (8.5)`, `theme`, `apache-nginx` and `beta-local`. Initially require
   **0 approving reviews** because a sole maintainer cannot approve their own
   PR; retain the project's written review/owner decision. Add independent
   approval when another reviewer is available. No automation bypass is proposed.
2. Retain read token defaults and **Actions may approve PRs = false**. Restrict
   actions to the three currently pinned action references and require full
   SHAs where available:
   `actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803`,
   `actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02`, and
   `shivammathur/setup-php@d52fc211a0436f8839a587b3b5b8efddab4744ea`.
   Retain the **Revival functional checks**, **Revival deployment checks** and
   **Beta preparation checks** workflows. Disable the six registered inherited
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
as evidence of succession. No version/tag has been assigned by this preparation.
