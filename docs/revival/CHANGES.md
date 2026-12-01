# Independent revival change record

This records integrated recovery work, not releases. Historical upstream version
entries remain unchanged in [CHANGELOG.md](../../CHANGELOG.md). No recovery
version/tag or stable support promise is assigned here. The [current evidence](STATUS.md)
and [single roadmap](../../ROADMAP.md) own status and remaining work.

## Optional CabrOS · integrated `bad311bc` · 2026-11-30

[PR #12](https://github.com/komete4/Pico/pull/12) is now integrated. CabrOS remains
optional; the native starter and its seven-library lock are unchanged. Earlier
frozen candidates retain their original commits and measurements.

The proposed [bilingual handbook (#17)](https://github.com/komete4/Pico/issues/17)
and [simpler ZIP/Compose installation (#18)](https://github.com/komete4/Pico/issues/18)
are M006 review work, not integrated releases. The publicly observed site exists,
but its exact deployed source/runtime identity has not been verified. This work
neither deploys it nor completes the recorded beginner-session gate.

## M005 consolidation · integrated `62a465b` · 2026-11-30

[PR #15](https://github.com/komete4/Pico/pull/15) reconciles integrated work,
current documentation, verified live intake and remaining governance proposals.
All three recovery workflows pass on the merge. Source-bound native/manual
candidates and [their earlier frozen versions](metrics/mission005/candidates.json)
are preserved. Packaged security-policy wording was corrected; engine, native
theme and seven-library lock remain unchanged. The optional CabrOS PR #12 was
technically checked at this point; its later integration is recorded above.

## Documentation and manual · accepted `29818df` · 2026-11-30

| PR | Integrated change | Merge |
| --- | --- | --- |
| [#7](https://github.com/komete4/Pico/pull/7) | Consolidate current evidence, maintenance boundaries and documentation navigation. | `3f64044` |
| [#8](https://github.com/komete4/Pico/pull/8) | Product-oriented README and clearer handbook/install entry points. | `9c68be0` |
| [#9](https://github.com/komete4/Pico/pull/9) | Expand the existing Spanish demo into a 29-page manual with a separate reproducible package. | `ffe9048` |
| [#10](https://github.com/komete4/Pico/pull/10) | Record the frozen manual artifact, hashes, archive/HTTP and browser acceptance. | `91f7b30` |
| [#11](https://github.com/komete4/Pico/pull/11) | Visual product README and the proposed optional theme direction. | `3f8fc31` |
| [#13](https://github.com/komete4/Pico/pull/13) | Authentic native-theme screenshots and clearer README metrics/layout. | `f4918f5` |
| [#14](https://github.com/komete4/Pico/pull/14) | Align intake guidance with verified `revival` default branch and enabled Issues. | `29818df` |

The manual's [recorded artifact](MANUAL.md#frozen-local-candidate-and-measured-acceptance)
remains bound to `f6c261f`, not the later merge commits. The engine, seven-package
runtime lock and native starter remain separate from that manual overlay.

At that historical point, PR #12 was prepared but not integrated. Its subsequent
integration is recorded above; it does not replace the native default or establish
a release.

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
