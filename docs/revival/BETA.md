# Independent revival: beta readiness and contributor intake

This is a preparation and decision record for **komete4/Pico**, not a beta
announcement, public tag, stable release or claim of official Pico succession.
M002 `b920cece01459c446daf36ff6ff97dd7d41d903d` was the input to this work.
The accepted M003 integration is now `b506788cc6d7e8e7bf55c2b93829b0ba00b623eb`
via [PR #6](https://github.com/komete4/Pico/pull/6), including the
[PR #5 correction](https://github.com/komete4/Pico/pull/5).

## Current acceptance

GitHub verification on 2026-11-30 confirms all six jobs passed on `b506788`:
[PHP 8.3/8.4/8.5 and native theme](https://github.com/komete4/Pico/actions/runs/46323049106),
[Apache/Nginx/proxy](https://github.com/komete4/Pico/actions/runs/46323049123)
and [beta preparation](https://github.com/komete4/Pico/actions/runs/46323049117).
The measured package and cross-platform comparison remain tied to `0393634`;
see the [M003 evidence record](MISSION003.md). A later candidate needs evidence
for its own exact final commit and artifact.

The observed beginner session, actual zoom/editor observations, verified
fork-owned reporting intake and owner selection of the concrete beta artifact
and communication remain open. Green automation does not close these gates.
See [current status](STATUS.md) and the single [roadmap](../../ROADMAP.md).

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
K4 LAB uses Coolify, but its deployment is a later separately authorized action.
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

## Repository settings observed, without changing them

Read-only `gh api` inspection for Mission 003 on **2026-11-30** returned the
historical settings snapshot below, before M003 integration. Its branch head is
the inspected M002 head, not the current accepted head recorded above. Settings
must be read back before changing them or calling the reporting gate complete.

| Area | Observed state | Consequence |
| --- | --- | --- |
| Repository | Public fork of `picocms/Pico`; default **master** at `5e8e0a03f4a14d4f70a109e8f5d905fbbad897f6` | New visitors/PR defaults still start on the historical line. |
| Recovery branch | `revival` at inspected `b920cec`; unprotected | No server-enforced review/check gate was present at inspection. |
| Issues | `has_issues: false`; Discussions also disabled | **External reporting/intake is blocked.** No public issue was created for this inspection. |
| Community files on default | Historical contribution/PR/security guidance | The visible default security policy still directs reports to the original maintainer and contains an old response promise. It is not this fork's policy. |
| Private vulnerability reporting | `enabled: true` | The fork's private route is enabled; retain it and surface the correct policy. |
| Branch/rules controls | `master` and `revival` report `protected: false`; repository rulesets `[]` | Review discipline is procedural rather than enforced. |
| Actions | Enabled; all actions allowed; `sha_pinning_required: false` | Current recovery workflows pin actions themselves; repository-wide restriction is absent. |
| Token/reviews | Default workflow permissions **read**; Actions cannot approve PR reviews | Retain these restricted defaults. |
| Registered workflows | Only **Revival functional checks** and **Revival deployment checks**, both active | No active GitHub release publisher was observed. |
| Preserved default-branch automation | `master` contains unguarded historical `stale.yml` and old `.build` scripts | Source files remain; this is not evidence that a stale/publishing job is currently running. |
| Dependency alerts/updates | Vulnerability alerts disabled (explicit API 404 message); automated security fixes `enabled: false`, `paused: false` | Composer audit is exercised, but repository alert intake is not enabled. |
| Secret scanning | Enabled; push protection enabled | Retain these settings; no secret values were inspected. |

The historical master initializer chooses the fork's own `gh-pages` destination
when its repository slug differs from `picocms/Pico`; do not describe it as an
observed live upstream publisher. Recovery deploy/stale files on `revival` are
guarded by the upstream repository identity. The native builder is the supported
recovery path; inherited publishers remain outside beta operation.

## Repository settings — partially executed

On 2026-11-30 the owner executed `gh repo edit komete4/Pico --default-branch revival`
and `gh repo edit komete4/Pico --enable-issues`. GitHub read-back confirms
`default_branch: revival`, `has_issues: true`, historical `master` unchanged and
`revival` still unprotected. The two issue forms and their config, PR template
and fork-owned policy were read directly on the new default branch. This is
source/configuration evidence, not an authenticated rendering or a submitted
issue. The following checklist separates verified changes from pending checks:

1. **Done, verified:** default branch changed from `master` to `revival`. Do not
   rename, delete, merge into or move any historical branch. Verify master still
   points to `5e8e0a03f4a14d4f70a109e8f5d905fbbad897f6` afterward. GitHub uses the
   default branch as the normal PR base; see its [default-branch guidance](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-branches-in-your-repository/changing-the-default-branch).
2. **Done, verified:** Issues enabled; the two forms and their configuration
   are present on the default branch. Keep Discussions unchanged. **Pending:** verify the new-issue
   chooser offers **Recovery-line bug** and **Candidate testing or migration**
   plus the private-security link. Do not create a test issue or send a public
   announcement as part of this verification. GitHub's [template guidance](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/configuring-issue-templates-for-your-repository)
   explains default-branch availability.
3. **Pending:** add a rule targeting **only `revival`**: require a PR and successful required
   checks, require conversation resolution, block force pushes and deletion.
   Require the five GitHub Actions checks observed on the accepted baseline:
   `functional (8.3)`, `functional (8.4)`, `functional (8.5)`, `theme`,
   `apache-nginx`, plus **`beta-local`** from the new **Beta preparation checks**
   workflow. Recheck all six names and their successful runs on the final
   candidate before applying; the new workflow is not part of the historical
   settings observation above.
   Initially set required approving reviews to **0**: a sole maintainer cannot
   approve their own PR; a written review/owner decision remains required by the
   project workflow. Add an independent approval requirement when a second
   reviewer is available. No bypass actor is proposed for automation.
4. **Pending read-back and restrictions:** keep token defaults **read** and **Actions may approve PRs = false**. Restrict
   allowed actions to the current three actions at their full recorded SHAs:
   `actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803`,
   `actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02`, and
   `shivammathur/setup-php@d52fc211a0436f8839a587b3b5b8efddab4744ea`.
   Enable the repository's full-SHA requirement where available. Confirm all
   three recovery workflows still run successfully; any newly needed action gets a
   separate reviewed addition. Retain these three recovery-only workflows:
   **Revival functional checks**, **Revival deployment checks**, and **Beta
   preparation checks**. If the historical stale workflow becomes registered,
   disable it rather than editing the preserved historical branch.
5. **Pending read-back:** keep **private vulnerability reporting**, **secret scanning** and **push
   protection enabled**. Enable **Dependabot vulnerability alerts**. Leave
   **automated security-fix PRs disabled** initially: the prepared lock's seven
   runtime packages are updated through a deliberate tested maintenance PR.
   Verify the default-branch Security tab now shows the fork-owned policy with
   no inherited upstream contact or promised response time.

Read back each setting and record its result before calling the intake gate
complete. These changes do not authorize public content, tags/releases,
Packagist, upstream edits, additional secrets or any production deployment.
The default-branch and Issues settings themselves are now complete. Live form
and private reporting verification, branch enforcement and remaining settings
read-back are still concrete beta gates. Do not repeat the completed changes.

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
