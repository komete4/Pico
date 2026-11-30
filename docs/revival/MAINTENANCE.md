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

Read-only GitHub inspection on **2026-11-30**, at recovery head
[`b506788cc6d7e8e7bf55c2b93829b0ba00b623eb`](https://github.com/komete4/Pico/commit/b506788cc6d7e8e7bf55c2b93829b0ba00b623eb),
confirmed a public fork with historical `master` as the default branch, Issues
disabled, no GitHub Pages site reported and `revival` unprotected. These are
dated observations from before the owner's changes. Later on 2026-11-30 the
owner selected `revival` as default and enabled Issues. GitHub read-back confirms
both settings and that `revival` remains unprotected. Historical `master` remains
at its original commit. The new default contains the fork's policy and two issue
forms; the live chooser and private reporting route still need verification.

| Source and scope | Risk or protection |
| --- | --- |
| Historical default [`master` stale workflow](https://github.com/komete4/Pico/blob/5e8e0a03f4a14d4f70a109e8f5d905fbbad897f6/.github/workflows/stale.yml#L3-L14) | Contains a daily schedule, unpinned `actions/stale@v3`, no repository guard and no explicit permission block. If active and sufficiently privileged, it can label and close this fork's issues. Source presence alone does not establish that it currently runs. |
| Historical default [security policy](https://github.com/komete4/Pico/blob/5e8e0a03f4a14d4f70a109e8f5d905fbbad897f6/SECURITY.md#L9-L15) | Still names the upstream maintainer and an old response promise. It is not this fork's current policy. With `revival` now default, its fork-owned policy is the relevant source; preserve the historical file unchanged. |
| Recovery [branch publisher](https://github.com/komete4/Pico/blob/b506788cc6d7e8e7bf55c2b93829b0ba00b623eb/.github/workflows/deploy-branch.yml#L9-L31), [release publisher](https://github.com/komete4/Pico/blob/b506788cc6d7e8e7bf55c2b93829b0ba00b623eb/.github/workflows/deploy-release.yml#L7-L30) and [stale workflow](https://github.com/komete4/Pico/blob/b506788cc6d7e8e7bf55c2b93829b0ba00b623eb/.github/workflows/stale.yml#L6-L11) | Guarded to `picocms/Pico`, so their jobs skip in this fork. Publisher source retains upstream destinations, mutable remote setup scripts, write permissions and unpinned actions. It is inherited tooling, outside the recovery procedure. The recovery guard does not alter the historical default-branch copy. |
| Inherited [release build](https://github.com/komete4/Pico/blob/b506788cc6d7e8e7bf55c2b93829b0ba00b623eb/.github/workflows/build.yml#L31-L42) | PAT/publication preparation is guarded to upstream tag events. The old builder still contains a publication option; use the [native build procedure](BUILD.md) for recovery work. |
| Historical [build initializer](https://github.com/komete4/Pico/blob/5e8e0a03f4a14d4f70a109e8f5d905fbbad897f6/.build/init.sh.inc#L9-L18) | Defaults the release source to `picocms/pico-composer`, but chooses the fork's own `gh-pages` deployment destination when its slug differs from upstream. Do not describe this as an observed live upstream publisher. |

The three recovery workflows use explicit `contents: read`, actions pinned by
full commit SHA and checkout credentials that are not persisted:
[functional/theme](https://github.com/komete4/Pico/blob/b506788cc6d7e8e7bf55c2b93829b0ba00b623eb/.github/workflows/revival-ci.yml),
[deployment checks](https://github.com/komete4/Pico/blob/b506788cc6d7e8e7bf55c2b93829b0ba00b623eb/.github/workflows/deployment.yml)
and [beta preparation](https://github.com/komete4/Pico/blob/b506788cc6d7e8e7bf55c2b93829b0ba00b623eb/.github/workflows/beta-preparation.yml).
Their checks exercise disposable test environments; they do not deploy a site.
Successful runs for that head are
[functional/theme](https://github.com/komete4/Pico/actions/runs/46323049106),
[Apache/Nginx/proxy](https://github.com/komete4/Pico/actions/runs/46323049123)
and [beta preparation](https://github.com/komete4/Pico/actions/runs/46323049117).
Those source protections do not establish repository-wide action restrictions,
secret settings or enforced review rules.

Issues and the recovery default branch are now enabled. Complete the live chooser,
private route and enforcement verification in [BETA.md](BETA.md). No workflow,
permission, visibility or production setting is changed by this page.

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
