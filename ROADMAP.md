# Pico revival roadmap

Status: experimental independent development in komete4/Pico, 2026-11-29.
Baseline: upstream pico-3.0 @ da78ecc3177e9435191ff100a63aa298ad27c22d. Original master and pico-3.0 remain mirrors.
This document is the single ordered backlog. No official succession or public release is implied.

## Progress — 2026-11-29

- R00/R01: complete; revival branch and audit created.
- R02: upstream publication and stale-bot jobs guarded in revival; active revival workflows use read-only permissions and actions pinned by SHA. Original branches/default branch remain untouched; their settings need review before a public release.
- [PR #1](https://github.com/komete4/Pico/pull/1): reviewed, repeated on WIN11-WORK PHP 8.4.28 (13 core checks + 8 HTTP requests and four original defects), then merged as `6f7f1dd`. Its [PHP 8.3/8.4/8.5 CI](https://github.com/komete4/Pico/actions/runs/46307404417) was verified against the exact head.
- Mission 001: complete source review of all four core files; fixes for numeric IDs, Windows paths, plugin state/compatibility and conflict lookup. Real new regressions pass locally. Parsedown/Extra updated together; Twig/YAML patched floors retained without major replacement. See [core review](docs/revival/CORE-REVIEW.md) and [dependency evidence](docs/revival/DEPENDENCIES.md).
- A native API 4 installation package, separate committed dependency lock, ZIP/tar builder, hashes/SBOM, real archive installation/publishing/restore tests and double-build repeatability are implemented and locally checked. Pinned historical theme/API 3 + PicoDeprecated + Composer installer profile also passes locally.
- [PR #2](https://github.com/komete4/Pico/pull/2), tested head `e7bf6fb`: [functional CI](https://github.com/komete4/Pico/actions/runs/46312170858) and [PR matrix](https://github.com/komete4/Pico/actions/runs/46312198349) passed PHP 8.3/8.4/8.5: 13 original regressions, 14 portable edge-case groups, 20 discovery checks, 11 descriptor cases, 14 Markdown checks, date compatibility, 8 HTTP routes, 3 historical-profile renders and 9 install/publish/restore requests per archive. Two clean builds matched per runtime. WIN11-WORK adds two Windows-specific path groups.
- [Apache/Nginx/proxy CI](https://github.com/komete4/Pico/actions/runs/46312171197) passed 109 actual requests against a read-only install, including private-file denial, spoofed forwarding headers and exceptions without public details. Source-only reproducibility received an additional final regression before acceptance.
- R05 evidence is committed in [metrics/](docs/revival/metrics): historical composition 2,649,128 bytes / 466 files; initial native candidate about 1.63 MB / 379 Linux or 380 Windows files (the extra generated Composer `.bat` wrapper is platform-specific), seven dependencies. Exact accepted archive hashes are in each build's `SHA256SUMS` and manifest. Timing samples retain all runs/output hashes; no universal speed claim.
- No official succession, stable/public release, tag or production deployment. Remaining decisions include historic strftime format migration, broader plugin/site migration, hosting portability and a real beginner/pilot trial.

## Mission 002 — stabilization and publication experience

Accepted starting point: `e21d750e858aa005acfcf89ab14427bf45ada4b7`.
The ordered backlog below continues; Mission 001's initial audit was not repeated.

- [PR #3](https://github.com/komete4/Pico/pull/3) merged as `9adba74` after the
  [PHP 8.3/8.4/8.5 matrix](https://github.com/komete4/Pico/actions/runs/46317549347)
  and [Apache/Nginx/proxy checks](https://github.com/komete4/Pico/actions/runs/46317549314)
  passed. Forty-five date assertions pass with E_ALL and no deprecation suppression.
  `date_format` now requires explicit `php:` DateTime syntax; the default output
  is preserved. Custom historic/locale formats have a documented migration,
  including `Formatted Date` overrides. See [DATES.md](docs/revival/DATES.md).
- Thirteen path/configuration groups cover real Windows junction or Unix
  symlink cycles, legitimate aliases, traversal, zero-named directories,
  malformed YAML and explicit configuration diagnostics. The existing error
  handling contract is preserved; date errors identify their page/file.
- The [representative migration](docs/revival/MIGRATION.md) passes 37 HTTP
  requests through one server and `old -> new -> old` directory switches.
  Real API 3 theme/adapter, an API 4 plugin, Unicode/nested content, metadata,
  navigation and assets survive; original release files and HTML match after
  rollback (477 Windows / 476 Linux files, including platform launchers).
  This is a synthetic representative site, not a real-user adoption trial.
- [Profiling](docs/revival/STABILIZATION.md) against fixed `e21d750` fixtures
  found repeated stable-sort position searches. A three-line position map
  improves the 5000-page tied-author profile from 1095 to 576 ms warm median
  on WIN11-WORK; the isolated filter goes from 504 to 24 ms. HTML/order hashes
  match at 10/100/1000/5000 pages; largest complete-render peak stays 22 MiB.
  Plain rendering remains dominated by discovery and timing noise, so no
  further unproven cache/parser rewrite was added.
- [PR #4](https://github.com/komete4/Pico/pull/4) adds native welcome/theme,
  optional loopback preview, human/agent examples and launcher-only trimming.
  [CI at `7a0620e`](https://github.com/komete4/Pico/actions/runs/46318200940)
  passed all 40 light/dark/viewport scenarios, no-JavaScript navigation and the
  PHP matrix. Axe has zero violations and incomplete checks on the starter
  pages; computed text samples have minimum contrast 5.865:1. Manual Chrome
  checks passed at 360/320 CSS px with keyboard skip navigation. Reflow profiles
  model 200%/400% CSS space; actual browser zoom and assistive-technology user
  testing are not claimed. [Compact evidence](docs/revival/metrics/mission002/theme-summary.json).
- Two independent local builds match, and the Windows/Linux ZIP and tar.gz are
  byte-identical for that code commit. [Size comparison](docs/revival/metrics/mission002/distribution-comparison.json):
  379 files / 1,640,551 bytes extracted / 520,186-byte ZIP, versus 380 /
  1,632,792 / 517,342 at `e21d750`. The net increase is 7,759 bytes (+0.475%)
  for stabilization, welcome copy and native CSS. Removing only two generated
  CLI launchers saves 3,506 bytes in isolation; all seven dependencies and nine
  license/notice hashes are unchanged. No claim that the whole package shrank.
- Clean native archives pass publication of the actual hello and nested dated
  examples, restoration and private-path checks. The preview also passes seven
  real alias/junction HTTP checks, denying private/outside targets while
  preserving public aliases. Human first-publication time remains unmeasured.
- No upstream write, public release/tag or K4 LAB deployment. A genuine beginner
  trial and production-site adoption remain separate human acceptance gates.

## Mission 003 — validation and beta preparation (2026-11-30)

Accepted starting point: `b920cec`. See the bounded
[Mission 003 evidence record](docs/revival/MISSION003.md).

- [PR #5](https://github.com/komete4/Pico/pull/5), merged as `32f1c24`, closes
  the independently reproduced M002 empty `Formatted Date` regression. The
  historical core passes 10 checks, M002 reproduces six failures and the fix
  passes 12. PHP 8.3/8.4/8.5, native-theme and server CI passed on `a2d1e3c`.
- A real Spanish project demo now uses only Pico, Markdown, YAML and Twig,
  sharing native CSS. Five pages/404, navigation, metadata date, local resources,
  no-JavaScript publishing instructions and 50 light/dark/reflow browser cases
  pass locally. No new runtime dependency or product feature is added.
- R16 has a fresh-archive [participant kit and observation protocol](docs/revival/user-test/OBSERVER.md).
  Six real HTTP checks rehearse extract/configure/edit/publish/restore; the human
  result is deliberately blank. **R16 remains open** until an actual person is
  observed. The English starter welcome is an explicit language variable.
- [Date migration examples](docs/revival/DATE-MIGRATION-EXERCISE.md) now have
  52 real assertions: numeric/ISO migration is a one-setting path, while exact
  localized wording can require per-page overrides. No human completion time
  or automatic locale conversion is claimed.
- Actual Chrome zoom and GUI editing remain unobserved: Windows control stopped
  before input because it could not confidently identify the browser URL. The
  passing reduced-viewport tests are reflow evidence only. Assistive-technology
  user acceptance also remains open.
- [Coolify preparation](docs/revival/K4-LAB.md) targets a new isolated service
  under proposed `pico.gks.es`, with a pinned official PHP/Apache base, UID 33,
  read-only code/content, no host ports/persistence and the existing TLS proxy.
  Git-bound clean inputs and ignored-file regressions protect the context.
  [Docker runtime acceptance](https://github.com/komete4/Pico/actions/runs/46322393478)
  passed 29 HTTP checks on a disposable linux/amd64 CI host, never K4 LAB.
  The 514,543,307-byte image includes PHP/Apache/Debian; one post-smoke memory
  snapshot is 23.39 MiB, not a peak/load measurement. Native M003 has 379 files /
  1,640,706 extracted bytes (+155 versus M002); seven libraries and all nine
  license/notice hashes remain unchanged. Windows/Linux native archives and
  the deployment context tar.gz match byte-for-byte at `0393634`.
  Deployment still requires explicit authorization after the artifact is frozen.
- Fork-owned contribution/PR/issue guidance and [minimum beta gates](docs/revival/BETA.md)
  are prepared. Read-only inspection found historical `master` still default,
  Issues disabled and `revival` unprotected. The concrete settings proposal is
  unexecuted; reporting/default-branch intake remains a beta blocker. Original
  refs, MIT/DCO text and the seven-library runtime lock are preserved.
- No beta/release/tag, upstream write or K4 deployment has been performed.

## Product contract

Manual expansion: the existing Spanish demo is becoming a real reference site
with a separate manual ZIP, preserving the minimal native installation and
seven-library engine. See [manual scope, packaging and evidence](docs/revival/MANUAL.md).
The concurrent maintainer-docs [PR #7](https://github.com/komete4/Pico/pull/7)
remains separate. Installation instructions, examples and automated checks do
not close R11/R16: the user's manual installation is a future observed session,
with technical experience recorded honestly. R18/R19/R20 and reporting/zoom/pilot
decisions stay open; no deployment, release or repository setting is implied.

Publish files, not a platform. A beginner should be able to install a prepared package, add a Markdown file, and open the resulting page without learning PHP, Composer, a database or an admin interface. The engine renders human- or agent-written files; no AI vendor, model, API keys, agent runtime or network calls required. Git is optional for a beginner; recommended for automation and review. Preserve readable Markdown, YAML metadata, paths and Twig compatibility where practical. No mandatory database, build step, admin UI, accounts, background workers, analytics, JS framework or external service. Keep attribution and MIT notices. New features must demonstrably improve the basic publishing experience or be optional external integrations.

Do not chase Grav feature parity. Compare against Grav Core and simple static publishing only when a real usability or footprint difference can be measured. A smaller core is not a win if it creates more deployment, security or maintenance complexity. No custom parser or framework rewrite merely to reduce bytes.

## M0 — establish a trustworthy baseline (P0; start here)

- [x] R00 — pin upstream baseline and preserve original branch history; verify fork and upstream heads.
- [x] R01 — document product contract, audit evidence, release gates and prioritized backlog.
- [x] R02 — isolate inherited upstream publishing automation; never publish to upstream website, Packagist or organization from fork workflows. Review CI permissions and action pinning. Completed for revival; original/default-branch publication settings stay a public-release gate.
- [x] R03 — get real HTTP smoke checks and core regression checks running on PHP 8.3/8.4/8.5. Install the real dependencies; no stubs for acceptance. Verify fixtures on a clean runner.
- [x] R04 — record installed dependency versions, Composer validate/check-platform-reqs/audit, CI results and hashes; no ignored platform requirements or advisory bypass. Pin release distribution lock separately from library requirements.
- [x] R05 — capture baseline with measured package bytes (compressed and extracted including vendor/theme), file count, dependency count, render latency and peak memory for 10/100/1000/5000 pages. Record machine/runtime, cold and warm runs and scripts; no unmeasured speed claims.

## M1 — usable compatibility release candidate (P0/P1)

- [x] R06 — fix known regressions in theme API parsing, sort_by remove, zero keys and direct 404 routing using tests against original core. Validate missing, invalid and numeric theme API versions, array keys, sort ties, root and nested 404, hidden navigation.
- [x] R07 — align declared PHP/extensions/build policy. Provisional matrix: PHP 8.3–8.5, with newer supported releases reviewed periodically. Do not silently claim support for PHP 7.x or rewrite historical branches. Document transition before raising minimum. Update Parsedown and Extra together only after rendering compatibility tests; resolve supported Twig/YAML patches; consider major changes only for measurable benefit. DateTime migration is explicit and regression-tested; no formatter dependency or global deprecation suppression remains.
- [x] R08 — package a minimal native API 4 theme with one ready-to-run distribution; keep upstream theme + PicoDeprecated integration as a separate compatibility test profile, not necessarily part of the minimal package. Test installation, old content, links, plugins and migration; explicitly document unsupported cases. Complete for the native and pinned historical profiles; arbitrary legacy sites require their own preview.
- [x] R09 — test actual deployment protection on Apache and Nginx/reverse proxy; explicit public URL, trusted proxy handling, protected private files, read-only code, no public debug. Content/themes/plugins have different trust boundaries. Do not expose secrets to rendering or add write endpoints to the engine. Complete for tested root-domain configurations; TLS/IIS/subdirectory/hosting-panel acceptance remains outside this profile.
- [x] R10 — clean ZIP/tar build, reproducible dependencies, checksums, release manifest/SBOM, clean install and upgrade/rollback. Test real packaged artifact, not only source checkout. Release process must be fork-owned, with explicit approval before tags/public release. Keep upstream EOL notice until accurately superseded for our own line. Complete for the native package and representative historical directory-switch migration; public release remains R19 and is not authorized.
- [ ] R11 — concise install and upgrade guide, known limitations, support scope and reporting/security procedure owned by the fork. Pilot one real site and invite interested existing users to test only when gates are green.

## M2 — measurable simplicity and speed (P2; only after M1)

- [x] R12 — remove quadratic membership lookup in readPages; benchmark and compare output on nested/conflicting/hidden pages.
- [x] R13 — profile file enumeration, metadata parsing, sorting, and Twig cache; optimize the highest-cost operation without changing visible behavior. Avoid extra infrastructure by default. Initial profile and measured tied-sort optimization complete; ordinary discovery remains the largest cost and requires new evidence before further changes.
- [x] R14 — reduce release bytes, dependencies and files based on measured data. Preserve security and compatibility; optionalize legacy adapter and dev artifacts where valid. Evaluate alternative Markdown/Twig/YAML choices only with compatibility, size and maintenance evidence. Generated CLI launchers removed; seven maintained libraries, their metadata/docs/licenses retained. Net package growth for measured UX/stabilization is recorded above.
- [x] R15 — improve default theme: accessibility, mobile, zoom, semantic navigation, automatic metadata. Start with one theme; up to two more later if justified. No theme platform or JS framework. Complete for the documented starter-page manual/axe/reflow profile; no general accessibility certification or actual browser-zoom/user study is inferred.
- [ ] R16 — beginner test: fresh prepared install, edit or copy one Markdown file, open page, back up and restore site. Target under five minutes on a preconfigured supported host; record steps, time, failed attempts and required expertise. Not a marketing claim until demonstrated.
- [x] R17 — human/agent publishing contract: short Markdown/YAML examples, documented path conventions, content validation, preview and rollback via optional external CLI/Git workflow; no writable HTTP API or MCP needed in core. Separate private drafts and public content. Actual example files are rendered by archive acceptance; publishing/preview/restore are documented without an AI runtime or write endpoint.

## M3 — public continuation and sustainable maintenance (decision gate)

- [ ] R18 — decide compatibility commitments with upstream/community based on tests, no-response status and feedback. If official handover is not agreed, name/describe independent fork unambiguously; do not claim upstream assets.
- [ ] R19 — publish release only after M0/M1 evidence and approval: correct ownership, licenses, version naming, docs, supported runtime, tested artifact, dependency audit, upgrade/rollback, security reporting and maintenance scope. No stable label before acceptance.
- [ ] R20 — establish small sustainable cadence: review security updates, regressions, reports, contributions and supported runtimes. No promised response SLA without capacity. Assess real adoption through user feedback, not stars.

## Remaining acceptance work after Mission 002 stabilization

- R07: runtime policy, DOM declaration, paired parser update and explicit date-format migration are implemented and matrix-tested. Old custom date formats must be converted before site migration; automatic locale translation is not promised.
- R10: local archive and representative historical upgrade/rollback acceptance is complete. Broader existing-site adoption, zero-downtime operations and third-party ecosystem coverage are not inferred; no tag/release is authorized.
- R11/R16: the prepared welcome, install/upgrade/security guidance and tested native theme are ready for personal evaluation at the local demo. A genuine beginner/pilot trial, actual assistive-technology/text-zoom review and real-site adoption are still open. K4 LAB deployment is a later phase.
- R14: retain the maintained parser/Twig/YAML libraries. Further pruning or performance work needs new evidence. Do not infer arbitrary third-party compatibility or general security/accessibility certification from the tested profiles.

## Operating rules

Small branches and reviewable PRs into revival. First reproduce the bug, then minimal fix, then rerun. Preserve upstream branch refs and history; avoid force pushes, upstream writes, releases or deployment without approval. Keep security-sensitive findings private until responsibly handled. Prefer test/CI artifacts and simple Markdown docs over tooling overhead. Each task is done only with evidence (commit, command, result, fixture/benchmark). Mark tests pending when execution unavailable; green lint is not green functional tests. Discuss compatibility breaks and product additions before merging them. Publish in English for the upstream community; Spanish discussion is welcome.
