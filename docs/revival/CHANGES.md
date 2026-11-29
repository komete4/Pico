# Independent revival change record

This records integrated recovery work, not releases. Historical upstream version
entries remain unchanged in [CHANGELOG.md](../../CHANGELOG.md). No recovery
version/tag or stable support promise is assigned here. The [current evidence](STATUS.md)
and [single roadmap](../../ROADMAP.md) own status and remaining work.

## M003 · accepted `b506788` · 2026-11-30

- [PR #5](https://github.com/komete4/Pico/pull/5), merge `32f1c24`: restore
  historical automatic date formatting for empty false/integer-zero/array
  `Formatted Date`, retaining explicit string `'0'`. The [review](M003-REVIEW.md)
  reproduces the M002 regression before verifying the fix.
- [PR #6](https://github.com/komete4/Pico/pull/6), merge `b506788`: add the
  Spanish project demo, blank human observation kit, practical date exercises,
  fork-owned intake guidance and explicit beta gates. Prepare a hashed isolated
  Coolify context and test it on disposable local Docker only.
- [Mission evidence](MISSION003.md) separates the accepted source, measured
  `0393634` artifacts and unperformed human/reporting/deployment steps.

## M002 · accepted `b920cec` · 2026-11-29

- [PR #3](https://github.com/komete4/Pico/pull/3): replace deprecated `strftime()`
  with explicit `php:` DateTime formats, preserve default output, fix path/cycle/
  configuration behavior and measured tied-author sorting.
- [PR #4](https://github.com/komete4/Pico/pull/4): native light/dark API 4 theme,
  welcome/publication examples, bounded human/agent file contract, optional local
  preview and portable launcher trimming. Verify synthetic historical rollback,
  archive publication and 40 native browser cases.
- Compatibility: old custom date formats need [explicit migration](DATES.md).
  Localized wording may require per-page overrides. The later M003 correction
  closes the empty-metadata regression; arbitrary plugins are not certified.

## M001 · accepted `e21d750` · 2026-11-29

- [PR #1](https://github.com/komete4/Pico/pull/1) and
  [PR #2](https://github.com/komete4/Pico/pull/2): establish the bounded
  [audit](AUDIT.md) and [core regression fixes](CORE-REVIEW.md), modern
  [dependency profile](DEPENDENCIES.md), real HTTP/server checks and native
  installation package with a locked build, SBOM, hashes and repeatability.
- Compatibility: PHP minimum becomes 8.3; only 8.3–8.5 are tested. Parsedown/Extra
  update together; ambiguous Markdown may render differently. The historical
  theme/adapter/installer remain separate tested components, outside the native
  package. Preserve original history, MIT and dependency notices.
