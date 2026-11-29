# Pico revival roadmap

Status: experimental independent development in komete4/Pico, 2026-11-29.
Baseline: upstream pico-3.0 @ da78ecc3177e9435191ff100a63aa298ad27c22d. Original master and pico-3.0 remain mirrors.
This document is the single ordered backlog. No official succession or public release is implied.

## Progress — 2026-11-29

- R00/R01: complete; revival branch and audit created.
- R02: upstream publication and stale-bot jobs guarded in revival; original branches/default branch intentionally untouched, repository-wide/default-branch settings still need review before public release.
- [PR #1](https://github.com/komete4/Pico/pull/1): reviewed, repeated on WIN11-WORK PHP 8.4.28 (13 core checks + 8 HTTP requests and four original defects), then merged as `6f7f1dd`. Its [PHP 8.3/8.4/8.5 CI](https://github.com/komete4/Pico/actions/runs/46307404417) was verified against the exact head.
- Mission 001: complete source review of all four core files; fixes for numeric IDs, Windows paths, plugin state/compatibility and conflict lookup. Real new regressions pass locally. Parsedown/Extra updated together; Twig/YAML patched floors retained without major replacement. See [core review](docs/revival/CORE-REVIEW.md) and [dependency evidence](docs/revival/DEPENDENCIES.md).
- A native API 4 installation package, separate committed dependency lock, ZIP/tar builder, hashes/SBOM, real archive installation/publishing/restore tests and double-build repeatability are implemented and locally checked. Pinned historical theme/API 3 + PicoDeprecated + Composer installer profile also passes locally.
- Apache/Nginx/proxy acceptance and the expanded supported PHP matrix are awaiting this mission's CI. Do not mark their gates complete from local syntax checks. Package size and 10/100/1000/5000-page baseline/R12 samples have been measured; final evidence will be linked after acceptance.
- No official succession, stable/public release, tag or production deployment. Remaining decisions include historic strftime format migration, broader plugin/site migration, hosting portability and a real beginner/pilot trial.

## Product contract

Publish files, not a platform. A beginner should be able to install a prepared package, add a Markdown file, and open the resulting page without learning PHP, Composer, a database or an admin interface. The engine renders human- or agent-written files; no AI vendor, model, API keys, agent runtime or network calls required. Git is optional for a beginner; recommended for automation and review. Preserve readable Markdown, YAML metadata, paths and Twig compatibility where practical. No mandatory database, build step, admin UI, accounts, background workers, analytics, JS framework or external service. Keep attribution and MIT notices. New features must demonstrably improve the basic publishing experience or be optional external integrations.

Do not chase Grav feature parity. Compare against Grav Core and simple static publishing only when a real usability or footprint difference can be measured. A smaller core is not a win if it creates more deployment, security or maintenance complexity. No custom parser or framework rewrite merely to reduce bytes.

## M0 — establish a trustworthy baseline (P0; start here)

- [x] R00 — pin upstream baseline and preserve original branch history; verify fork and upstream heads.
- [x] R01 — document product contract, audit evidence, release gates and prioritized backlog.
- [ ] R02 — isolate inherited upstream publishing automation; never publish to upstream website, Packagist or organization from fork workflows. Review CI permissions and action pinning.
- [ ] R03 — get real HTTP smoke checks and core regression checks running on PHP 8.3/8.4/8.5. Install the real dependencies; no stubs for acceptance. Verify fixtures on a clean runner.
- [ ] R04 — record installed dependency versions, Composer validate/check-platform-reqs/audit, CI results and hashes; no ignored platform requirements or advisory bypass. Pin release distribution lock separately from library requirements.
- [ ] R05 — capture baseline with measured package bytes (compressed and extracted including vendor/theme), file count, dependency count, render latency and peak memory for 10/100/1000/5000 pages. Record machine/runtime, cold and warm runs and scripts; no unmeasured speed claims.

## M1 — usable compatibility release candidate (P0/P1)

- [ ] R06 — fix known regressions in theme API parsing, sort_by remove, zero keys and direct 404 routing using tests against original core. Validate missing, invalid and numeric theme API versions, array keys, sort ties, root and nested 404, hidden navigation.
- [ ] R07 — align declared PHP/extensions/build policy. Provisional matrix: PHP 8.3–8.5, with newer supported releases reviewed periodically. Do not silently claim support for PHP 7.x or rewrite historical branches. Document transition before raising minimum. Update Parsedown and Extra together only after rendering compatibility tests; resolve supported Twig/YAML patches; consider major changes only for measurable benefit.
- [ ] R08 — package a minimal native API 4 theme with one ready-to-run distribution; keep upstream theme + PicoDeprecated integration as a separate compatibility test profile, not necessarily part of the minimal package. Test installation, old content, links, plugins and migration; explicitly document unsupported cases.
- [ ] R09 — test actual deployment protection on Apache and Nginx/reverse proxy; explicit public URL, trusted proxy handling, protected private files, read-only code, no public debug. Content/themes/plugins have different trust boundaries. Do not expose secrets to rendering or add write endpoints to the engine.
- [ ] R10 — clean ZIP/tar build, reproducible dependencies, checksums, release manifest/SBOM, clean install and upgrade/rollback. Test real packaged artifact, not only source checkout. Release process must be fork-owned, with explicit approval before tags/public release. Keep upstream EOL notice until accurately superseded for our own line.
- [ ] R11 — concise install and upgrade guide, known limitations, support scope and reporting/security procedure owned by the fork. Pilot one real site and invite interested existing users to test only when gates are green.

## M2 — measurable simplicity and speed (P2; only after M1)

- [ ] R12 — remove quadratic membership lookup in readPages; benchmark and compare output on nested/conflicting/hidden pages.
- [ ] R13 — profile file enumeration, metadata parsing, sorting, and Twig cache; optimize the highest-cost operation without changing visible behavior. Avoid extra infrastructure by default.
- [ ] R14 — reduce release bytes, dependencies and files based on measured data. Preserve security and compatibility; optionalize legacy adapter and dev artifacts where valid. Evaluate alternative Markdown/Twig/YAML choices only with compatibility, size and maintenance evidence.
- [ ] R15 — improve default theme: accessibility, mobile, zoom, semantic navigation, automatic metadata. Start with one theme; up to two more later if justified. No theme platform or JS framework.
- [ ] R16 — beginner test: fresh prepared install, edit or copy one Markdown file, open page, back up and restore site. Target under five minutes on a preconfigured supported host; record steps, time, failed attempts and required expertise. Not a marketing claim until demonstrated.
- [ ] R17 — human/agent publishing contract: short Markdown/YAML examples, documented path conventions, content validation, preview and rollback via optional external CLI/Git workflow; no writable HTTP API or MCP needed in core. Separate private drafts and public content.

## M3 — public continuation and sustainable maintenance (decision gate)

- [ ] R18 — decide compatibility commitments with upstream/community based on tests, no-response status and feedback. If official handover is not agreed, name/describe independent fork unambiguously; do not claim upstream assets.
- [ ] R19 — publish release only after M0/M1 evidence and approval: correct ownership, licenses, version naming, docs, supported runtime, tested artifact, dependency audit, upgrade/rollback, security reporting and maintenance scope. No stable label before acceptance.
- [ ] R20 — establish small sustainable cadence: review security updates, regressions, reports, contributions and supported runtimes. No promised response SLA without capacity. Assess real adoption through user feedback, not stars.

## Operating rules

Small branches and reviewable PRs into revival. First reproduce the bug, then minimal fix, then rerun. Preserve upstream branch refs and history; avoid force pushes, upstream writes, releases or deployment without approval. Keep security-sensitive findings private until responsibly handled. Prefer test/CI artifacts and simple Markdown docs over tooling overhead. Each task is done only with evidence (commit, command, result, fixture/benchmark). Mark tests pending when execution unavailable; green lint is not green functional tests. Discuss compatibility breaks and product additions before merging them. Publish in English for the upstream community; Spanish discussion is welcome.
