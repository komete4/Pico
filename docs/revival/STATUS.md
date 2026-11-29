# Current status and evidence

Reviewed **2026-11-30**. Source baseline: accepted `revival` merge
[`b506788cc6d7e8e7bf55c2b93829b0ba00b623eb`](https://github.com/komete4/Pico/commit/b506788cc6d7e8e7bf55c2b93829b0ba00b623eb).
This page reports observed state and evidence. The [roadmap](../../ROADMAP.md)
owns future work; [CHANGES.md](CHANGES.md) owns the concise change history.

## Accepted source

GitHub confirms `komete4/Pico` is a **public fork of `picocms/Pico`**.
The historical default remains `master` at `5e8e0a03f4a14d4f70a109e8f5d905fbbad897f6`;
recovery work targets `revival`. Original branches/history are preserved.
PR [#5](https://github.com/komete4/Pico/pull/5) merged as `32f1c24`;
PR [#6](https://github.com/komete4/Pico/pull/6) merged as `b506788`.
No official succession, recovery beta, tag, release or production deployment is
established by these missions.

GitHub reports these three runs **completed successfully on `b506788`**:

| Workflow | Exact-head evidence | Scope |
| --- | --- | --- |
| Revival functional checks | [46323049106](https://github.com/komete4/Pico/actions/runs/46323049106) | PHP 8.3/8.4/8.5, core/dates/paths/parsers, real archives, synthetic migration/rollback, reproducibility and 40 native theme scenarios. |
| Revival deployment checks | [46323049123](https://github.com/komete4/Pico/actions/runs/46323049123) | 109 real HTTP requests in the defined Apache/Nginx/proxy profiles. This job checks local servers; its name does not mean deployment. |
| Beta preparation checks | [46323049117](https://github.com/komete4/Pico/actions/runs/46323049117) | 50 lab theme scenarios, six beginner-kit rehearsal HTTP checks, clean/ignored-input protections and 29 local Docker HTTP checks. No remote deployment. |

The tested runtime is **PHP 8.3–8.5 with DOM and native mbstring**, using the
seven-package [distribution lock](../../distribution/composer.lock).
Composer advisory/platform checks belong to each run, not a permanent security
warranty. New commits need their own checks and matching archive manifests.

## Measured artifacts

These are recorded builds, **not sizes or hashes asserted for `b506788` or a
later documentation commit**. The M003 comparison uses the same Windows toolchain
and retains the actual archive hashes in its [JSON evidence](metrics/mission003/distribution-comparison.json).

| Measurement | Accepted M002 `b920cec` | Measured M003 `0393634` |
| --- | ---: | ---: |
| Files in native installation | 379 | 379 |
| Extracted bytes | 1,640,551 | 1,640,706 |
| ZIP bytes | 520,185 | 520,237 |
| tar.gz bytes | 325,080 | 325,140 |
| Locked runtime libraries | 7 | 7 |

The measured increase is **155 extracted bytes**, 52 ZIP bytes and 60 tar.gz
bytes. The dependency lock and all nine license/notice hashes are unchanged.
M002 code commit `7a0620e` has a separately recorded 520,186-byte ZIP;
that is a different build from accepted `b920cec`, not a rounded substitute.
Commit metadata, toolchain and advisory JSON can change archive bytes. Use the
manifest and `SHA256SUMS` from the archive actually being evaluated.

The [historical composition](metrics/historical-distribution.json) measured
466 files / 2,649,128 extracted bytes / 961,173 ZIP bytes, including historical
theme/adapter components. The native package has a different composition;
this is a footprint comparison, not proof of equivalent third-party support.

## What the tests establish

- **Dates:** the default display survives the explicit DateTime migration.
  M003 restores empty-value `Formatted Date` fallback while preserving string
  `'0'`; the historical core passes 10 checks, M002 reproduces six failures and
  the correction passes 12 targeted checks. The date suite has 52 assertions.
  See [review](M003-REVIEW.md) and [migration exercise](DATE-MIGRATION-EXERCISE.md).
- **Update/rollback:** [37 HTTP requests](MIGRATION.md) verify a synthetic
  representative historical site and old/new/old directory switches; original
  files and HTML survive rollback. No real-user adoption or concurrent editing
  result is inferred.
- **Native and demo themes:** 40 native plus 50 lab page/color/viewport cases.
  The committed lab summary records zero axe violations/incomplete checks and
  minimum sampled text contrast 5.865:1. Keyboard and no-product-JavaScript
  navigation pass. These fixtures do not certify all authored pages or replace
  human assistive-technology and actual zoom tests.
- **Sorting:** the M002 5,000-page tied-author profile improved from 1,095 to
  576 ms warm median on WIN11-WORK/PHP 8.4.28, with matching output/order hashes
  and 22 MiB largest complete-render peak. The [method and all samples](STABILIZATION.md)
  describe one measured workload; M003 makes no new speed claim.
- **Repeatability:** Windows/Linux native ZIP/tar and complete prepared container
  context match byte-for-byte at `0393634` with the recorded toolchains. This is
  not an assertion for every toolchain or future source.
- **Container preparation:** [local linux/amd64 evidence](metrics/mission003/k4-container.json)
  records 29 HTTP checks. Its 514,543,307-byte image includes Debian/PHP/Apache,
  distinct from the native Pico package. 23.39 MiB is one post-smoke snapshot,
  not peak memory or a load benchmark. No K4 service was deployed.

## Open acceptance and repository limits

The [beta gates](BETA.md) remain open: a real beginner observation (the result
record is blank), actual browser zoom/GUI editing, operational contributor
intake and approval of a concrete artifact/communication. Real-site adoption and
assistive-technology observation also remain open; stable needs broader evidence.
Supported server acceptance is limited to the documented root-domain profiles;
TLS termination, IIS, panels, subdirectories and arbitrary plugins need their own
review. Custom date/locale formats and ambiguous Markdown need migration review.

Read-only GitHub checks on 2026-11-30 confirm Issues disabled, `revival`
unprotected, no repository rulesets, **private vulnerability reporting enabled**,
and exactly three registered recovery workflows active. GitHub Pages is not
enabled; the repository homepage still points to upstream. This does not prove
anything about external hosting. No settings were changed.

The historical default security policy and scheduled stale source remain a
[maintenance risk](MAINTENANCE.md). A documentation PR into `revival` cannot
change what GitHub selects from `master`. Use the explicit
[fork security policy](../../SECURITY.md), not inherited upstream contacts or
response promises. The settings proposal in BETA is unexecuted.
