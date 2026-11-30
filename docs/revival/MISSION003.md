# Mission 003 — validation and beta preparation

Accepted input: `b920cece01459c446daf36ff6ff97dd7d41d903d` (M002).
This continues the existing roadmap; it is not another general audit.
No beta, release, public tag or K4 deployment is declared by this work.

## Accepted integration

[PR #6](https://github.com/komete4/Pico/pull/6) integrated this preparation into
`revival` as `b506788cc6d7e8e7bf55c2b93829b0ba00b623eb`, after the PR #5 date
correction. GitHub verification on 2026-11-30 confirms successful
[functional/native-theme checks](https://github.com/komete4/Pico/actions/runs/46323049106),
[Apache/Nginx/proxy checks](https://github.com/komete4/Pico/actions/runs/46323049123)
and [beta preparation checks](https://github.com/komete4/Pico/actions/runs/46323049117)
on that exact merge commit. All six jobs passed: PHP 8.3/8.4/8.5, `theme`,
`apache-nginx` and `beta-local`.

The compact measurements below remain anchored to clean `0393634`; they are
not measurements of a newly built merge or documentation archive. Use each
run's matching source, manifest and checksums when selecting an artifact.
The [current status](STATUS.md) and [roadmap](../../ROADMAP.md) distinguish
accepted technical evidence from the human and owner decision gates.

## Independent regression review

[PR #5](https://github.com/komete4/Pico/pull/5), merged as `32f1c24`, restores
historical automatic date formatting for empty false/integer-zero/array metadata
while preserving the explicit display string `'0'`. The exact M001 core passes
10 historical assertions, accepted M002 reproduces six expected failures, and
the fix passes 12. The [review](M003-REVIEW.md) records its bounded scope.
PHP 8.3/8.4/8.5, native-theme and Apache/Nginx checks passed on the PR head
`a2d1e3c`: [functional](https://github.com/komete4/Pico/actions/runs/46321046470),
[servers](https://github.com/komete4/Pico/actions/runs/46321046452).

## Evaluation materials

- `demo-site/` is a real Spanish project site: home, publication instructions,
  project/history and a dated work journal, plus a real 404. It contains only
  Markdown, YAML, Twig and a small local stylesheet sharing the native CSS.
  Its source public URL is the proposed `https://pico.gks.es/`; the local copy
  overrides that URL to `http://127.0.0.1:8080/`.
- The [beginner observation protocol](user-test/OBSERVER.md) supplies a fresh
  archive, participant instructions, example and a blank result record.
  `scripts/prepare-user-test.py` prepares it; `tests/user-test-kit.py` rehearses
  installation, URL setup, editing, publication and restoration through real HTTP.
  **No human session has been performed.** Its timings and assistance fields
  remain blank. The English starter welcome is recorded as a language variable.
- The [date exercise](DATE-MIGRATION-EXERCISE.md) distinguishes one-setting
  numeric/ISO migrations from per-page localized display overrides. Seven more
  examples bring the real date suite to 52 assertions. English literals and ISO
  offset punctuation need deliberate choices; no automatic converter is implied.
- The lab browser profile adds 50 light/dark/viewport scenarios to the existing
  40 native cases. It checks semantics, keyboard skip, navigation without product
  JavaScript, local resources, contrast and overflow. Reduced viewports test
  reflow; they do **not** establish actual browser zoom or text-only resizing.

## Windows interaction limit

On 2026-11-30, the Windows control tool stopped before any application input:
it could not determine Chrome's current URL confidently enough to enforce its
policy. No zoom percentage or GUI editor result was observed. Actual 200%/400%
browser zoom, GUI editing and assistive-technology observations remain pending;
the automated rehearsal and viewport results must not substitute for them.

## Deployment and contribution preparation

[K4-LAB.md](K4-LAB.md) prepares one isolated Coolify Compose service, immutable
site, UID 33, read-only runtime, internal port 8080 and the existing TLS proxy.
The generator checks the candidate archive, Git-bound demo inputs, file hashes
and seven dependencies. Ignored files cannot enter the demo overlay; dirty
inputs are rejected by default. Runtime smoke tests use only a local disposable
CI Docker daemon. There is no K4 connection, registry push or deployment step.

[BETA.md](BETA.md) defines the minimum experimental-beta evidence and records
the repository settings actually observed. Contribution/security guidance,
two issue forms and a fork-owned PR template are prepared. The historical
default branch, disabled Issues and missing branch rules were remote intake
blockers at M003; that mission changed no settings. On 2026-11-30 the owner
selected `revival` as default and enabled Issues, both read back afterward.
See [BETA.md](BETA.md) for remaining verification. Original branch refs and
no-response-SLA policy are preserved.

## Evidence and remaining gates

The complete checks passed on clean `0393634`:
[PHP/native theme](https://github.com/komete4/Pico/actions/runs/46322393301),
[Apache/Nginx](https://github.com/komete4/Pico/actions/runs/46322393381), and
[beta preparation](https://github.com/komete4/Pico/actions/runs/46322393478).
The PR runs also passed. Later documentation-only/merge commits get their own
CI artifacts; select the matching source/hash, not an archive from another run.

The [package comparison](metrics/mission003/distribution-comparison.json) records
379 files / 1,640,706 extracted bytes / 520,237 ZIP bytes at `0393634`, versus
379 / 1,640,551 / 520,185 at accepted M002. The increase is 155 extracted bytes
for the date correction and explicit recovery-branch footer link. Seven runtime
libraries, their lock and nine license/notice hashes are unchanged. No M003
performance optimization or speed claim is made.

The [lab summary](metrics/mission003/lab-summary.json) records 50/50 passed,
zero axe violations/incomplete checks, no external resources, keyboard/no-product-JS
navigation and minimum sampled text contrast 5.865:1. Windows/Linux native ZIP,
tar.gz and the entire deployment context tar.gz are byte-identical for `0393634`.
The [kit rehearsal](metrics/mission003/user-test-rehearsal.json) passes six HTTP
checks while preserving the blank human result.

The [local Docker evidence](metrics/mission003/k4-container.json) passes 29 HTTP
checks, denied private paths and forged-host protection, health and read-only
UID 33 with all seven libraries on linux/amd64. The image is **514,543,307 bytes**,
including PHP, Apache and Debian, distinct from the 1.64 MB Pico package. One
post-smoke memory snapshot is 23.39 MiB of the 256 MiB container limit; this is
not a load benchmark or a maximum. The native package stays independent of
Docker. An image built for another architecture requires its own runtime check.

Before an external beta invitation: finish one observed beginner session,
complete the missing zoom/editor observations, finish verification of fork-owned
reporting and branch protection (see [BETA.md](BETA.md)), and select the
exact experimental artifact/communication. K4 deployment and release publication
each remain separate owner decisions.
