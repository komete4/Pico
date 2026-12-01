# Community presentation · draft, not sent

Owner review is required before posting or announcing anything. This file does
not authorize a message to upstream or a release. Reviewed on 2026-12-01.

## Context checked before drafting

- The [official download page](https://picocms.org/download/) still carries the
  upstream end-of-life notice. This fork does not supersede that announcement.
- [Issue #716](https://github.com/picocms/Pico/issues/716) is open with 17
  comments. The latest is [Manu's 2026-11-29 follow-up](https://github.com/picocms/Pico/issues/716#issuecomment-7260810853);
  no later response was returned by this read.
- [Issue #722](https://github.com/picocms/Pico/issues/722) includes interest and
  website-migration work from Project OSS Revival. Daniel describes a gradual
  transition based on working together and real usage in
  [his response](https://github.com/picocms/Pico/issues/722#issuecomment-4838252743).
  It would be inaccurate to say nobody else is working on Pico's future.

## Proposed English message

Hi Daniel and everyone,

Following my earlier comments, I have been preparing a small experimental
continuation in the [komete4/Pico fork](https://github.com/komete4/Pico/tree/revival).
It starts from the existing `pico-3.0` work and preserves Pico's history,
Gilbert Pellegrom's and Daniel Rudolf's authorship, the community's contributions
and the MIT license. I am not claiming an official succession.

The idea is still simple: **your website is a folder**. Write Markdown, keep
your files and publish on a PHP host. There is no mandatory database,
administration panel or external service. People and external agents can edit
the same files; the CMS itself does not call an AI service.

The current candidates provide checks against real dependencies on PHP 8.3,
8.4 and 8.5, focused regression fixes, reproducible prepared ZIP/tar archives,
a complete English/Spanish handbook and an optional Twig/CSS theme. The native
installation keeps seven runtime libraries and needs no Composer on the host.
The review history for [the bilingual work](https://github.com/komete4/Pico/pull/19)
and [installation work](https://github.com/komete4/Pico/pull/20) includes their
tests and compatibility limits. Prepared build artifacts are identified by their
source commit, manifests and checksums. Use the repository's
[build workflow](https://github.com/komete4/Pico/actions/workflows/beta-preparation.yml),
or [release assets when available](https://github.com/komete4/Pico/releases);
GitHub's source ZIP is different from the prepared installation.

The candidate prepared for final review is **0.1.0-beta.1**, an independent
distribution label that leaves the inherited core/API numbering intact.
[The beta preparation PR](https://github.com/komete4/Pico/pull/22) identifies the
chosen bilingual homepage, exact source, artifact checks and remaining limits.

An owner-assisted installation and Markdown publication worked on a real site.
It also exposed installation friction, which we have recorded rather than
calling it an easy independent beginner trial. Backup/rollback fixtures,
automated accessibility checks and mobile views are useful evidence, but do
not establish universal plugin compatibility, accessibility certification or
a stable support promise. This remains an independent experimental beta
candidate, intended for careful testing and feedback.

I have read the gradual-transition discussion in #722 and the site-migration
work shared by Project OSS Revival. I would like to coordinate with the people
already involved, avoid duplicating that work and share focused tests or fixes
where they are useful. Feedback on the candidate and its compatibility scope
would be very welcome.

Thank you for Pico and for keeping the discussion open.

komete4

## Before any actual posting

Confirm the owner's wording, target thread, scope of commitment and the exact
reviewable source/CI links. Keep the existing authors and other contributors in
the conversation. An approved code PR does not approve this announcement,
repository governance changes, a release, a registry image or deployment.

Any distribution version belongs to this independent fork, not an assigned
upstream Pico version. Before a release announcement, identify the accepted
commit, manifest and actual published download links; update candidate wording
only when those facts exist. Do not invent a release URL or imply a post has
been sent.
