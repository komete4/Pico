# Maintaining the independent revival

This work belongs to [komete4/Pico](https://github.com/komete4/Pico), a public
fork of Pico. Development targets `revival`. It is an experimental independent
continuation: no official succession, transfer of upstream ownership or stable
release has been agreed. The original maintainers have no obligation to support
this fork. Historical branches and notices remain part of the project record.

The [roadmap](../../ROADMAP.md) is the single ordered backlog. The
[beta record](BETA.md) defines acceptance gates and the partially completed
repository-settings checklist. This page explains maintenance boundaries; it
does not create another release plan.

## Decisions and review

The fork owner, `komete4`, is responsible for repository decisions and integration.
Contributors propose small PRs against `revival`, following
[CONTRIBUTING.md](../../CONTRIBUTING.md). There is no announced committee,
official upstream role, promised review cadence or response SLA. English is the
primary public documentation language; Spanish working discussion is welcome.

Keep changes reviewable: reproduce a defect, make a focused correction, run the
relevant real-dependency and packaged-artifact checks, and record the exact
commit, commands, results and limits. Document incompatible behavior and a
practical migration or rollback before integration. Documentation changes need
link, example and consistency checks; a green syntax check alone does not prove
runtime behavior.

Review dependency advisories and supported PHP patch levels as capacity permits.
The seven runtime libraries are deliberate and locked; updates need a focused
maintenance PR and acceptance evidence. Keep source, installed package and
historical compatibility profiles distinct when reporting results. There is no
general compatibility, accessibility or security certification.

Version naming, an external beta invitation, tags/releases, publishing and
deployment are separate owner decisions. A successful CI run or merged PR does
not authorize them. Preserve historical refs and avoid force pushes. Any future
handover needs an explicit agreement about ownership, permissions and support;
until then, keep the independent identity visible.

## Repository and inherited automation

The Mission 005 read-only snapshot on **2026-11-30**, against accepted
`revival` head `29818dfccac3a87573af56da62b1af3340bba1e8`, is recorded in
[community.json](metrics/mission005/community.json). The owner's earlier default
branch/Issues changes are complete; no settings were changed by this review.

| Current control | Verified state |
| --- | --- |
| Public project and intake | Public fork; default `revival`; Issues enabled. The actual chooser displays the two recovery forms and private-security/scope links. No issue was submitted. |
| Private vulnerability reporting | API `enabled: true`; public Security page shows the fork policy and report button. No vulnerability report was submitted. |
| Branch enforcement | `revival` is unprotected; no repository rulesets. Required checks/review are not enforced server-side. |
| Actions and token | All actions allowed; repository SHA requirement off. Default token permissions are read; Actions cannot approve PR reviews. |
| Registered workflows | Nine active registrations: three recovery workflows and six inherited workflows. Active registration is distinct from a runnable publisher job. |
| Alerts and scanning | Dependency alerts disabled; automated security fixes disabled. Secret scanning and push protection enabled. |

The owner can see a **Blank issue (Maintainers only)** choice while
`blank_issues_enabled: false` remains the versioned source policy; this does not
establish that public blank issues are enabled. Historical `master` stays at
`5e8e0a03f4a14d4f70a109e8f5d905fbbad897f6`. Its old contact/response promise is
historical material, not the default fork policy.

| Source and scope | Risk or protection |
| --- | --- |
| Historical default [`master` stale workflow](https://github.com/komete4/Pico/blob/5e8e0a03f4a14d4f70a109e8f5d905fbbad897f6/.github/workflows/stale.yml#L3-L14) | Contains a daily schedule, unpinned `actions/stale@v3`, no repository guard and no explicit permission block. If active and sufficiently privileged, it can label and close this fork's issues. Source presence alone does not establish that it currently runs. |
| Historical default [security policy](https://github.com/komete4/Pico/blob/5e8e0a03f4a14d4f70a109e8f5d905fbbad897f6/SECURITY.md#L9-L15) | Still names the upstream maintainer and an old response promise. It is not this fork's current policy. With `revival` now default, its fork-owned policy is the relevant source; preserve the historical file unchanged. |
| Recovery [branch publisher](https://github.com/komete4/Pico/blob/29818dfccac3a87573af56da62b1af3340bba1e8/.github/workflows/deploy-branch.yml#L9-L31), [release publisher](https://github.com/komete4/Pico/blob/29818dfccac3a87573af56da62b1af3340bba1e8/.github/workflows/deploy-release.yml#L7-L30) and [stale workflow](https://github.com/komete4/Pico/blob/29818dfccac3a87573af56da62b1af3340bba1e8/.github/workflows/stale.yml#L6-L11) | Guarded to `picocms/Pico`, so their jobs skip in this fork. Publisher source retains upstream destinations, mutable remote setup scripts, write permissions and unpinned actions. It is inherited tooling, outside the recovery procedure. The recovery guard does not alter the historical default-branch copy. |
| Inherited [release build](https://github.com/komete4/Pico/blob/29818dfccac3a87573af56da62b1af3340bba1e8/.github/workflows/build.yml#L31-L42) | PAT/publication preparation is guarded to upstream tag events. The old builder still contains a publication option; use the [native build procedure](BUILD.md) for recovery work. |
| Historical [build initializer](https://github.com/komete4/Pico/blob/5e8e0a03f4a14d4f70a109e8f5d905fbbad897f6/.build/init.sh.inc#L9-L18) | Defaults the release source to `picocms/pico-composer`, but chooses the fork's own `gh-pages` deployment destination when its slug differs from upstream. Do not describe this as an observed live upstream publisher. |

The three recovery workflows use explicit `contents: read`, actions pinned by
full commit SHA and checkout credentials that are not persisted:
[functional/theme](https://github.com/komete4/Pico/blob/29818dfccac3a87573af56da62b1af3340bba1e8/.github/workflows/revival-ci.yml),
[deployment checks](https://github.com/komete4/Pico/blob/29818dfccac3a87573af56da62b1af3340bba1e8/.github/workflows/deployment.yml)
and [beta preparation](https://github.com/komete4/Pico/blob/29818dfccac3a87573af56da62b1af3340bba1e8/.github/workflows/beta-preparation.yml).
Their checks exercise disposable test environments; they do not deploy a site.
The [current status](STATUS.md#accepted-source) binds successful runs to that
head. Those source protections do not establish repository-wide restrictions or
enforced review. The inherited registrations have not been disabled: their
upstream-only publisher/stale guards prevent those jobs from running here, while
legacy test/build triggers still exist. Do not call them disabled or infer an
upstream deployment from their registration.

Default branch, Issues, the live chooser and fork-owned private reporting are
verified. Branch enforcement, action restrictions, legacy-workflow disabling and
alert settings remain proposals in [BETA.md](BETA.md#remaining-repository-proposal).
No permission, visibility or production setting is changed by this page.

## Support, security and attribution

Use the fork's [security policy](../../SECURITY.md) and
[private reporting route](https://github.com/komete4/Pico/security/advisories/new)
for suspected vulnerabilities. Do not publish unresolved exploits in issues or
send fork-specific support requests to the original authors. Ordinary reports
follow [CONTRIBUTING.md](../../CONTRIBUTING.md) when intake is available. Support
and review depend on available capacity.

Pico's original authors and contributors retain their credit. Preserve the
[MIT license](../../LICENSE.md), copyright headers and historical
[changelog](../../CHANGELOG.md); do not recast historical entries as fork
releases. The contribution guide retains the historical DCO and license terms.
Third-party packages, optional themes and fonts have their own notices; retain
them when redistributing. [Dependency evidence](DEPENDENCIES.md) records the
composition, and [BUILD.md](BUILD.md) describes the generated SBOM, file manifest
and archive checksums. Package size work must preserve those notices.
