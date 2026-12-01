# Community presentation · draft, not sent

Owner review is required before posting or announcing anything. This file does
not authorize a message to upstream or a release. Reviewed on 2026-11-30.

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

Since my previous comments, I have continued experimenting in the independent
[komete4/Pico fork](https://github.com/komete4/Pico/tree/revival), starting from
the existing `pico-3.0` work and preserving Pico's authorship, history and MIT
license. My aim remains deliberately small: publish Markdown files, keep the
engine understandable and avoid a mandatory database, administration panel or
external service. External agents can edit the same files as people; there is
no AI runtime in the CMS.

The recovery line now has real-dependency checks on PHP 8.3, 8.4 and 8.5,
regression reproductions, reproducible prepared archives and a separate tested
historical theme/adapter profile. We have documented compatibility decisions,
including the explicit migration from historical date formats. The seven runtime
libraries remain deliberate. The optional Twig/CSS theme is integrated; a complete bilingual handbook and
its language controls are proposed as reviewable candidates, separately from
the native minimum.

This remains experimental. Scripted installation and rollback do not establish
beginner usability, compatibility with arbitrary third-party plugins or a stable
support promise. There is a public Spanish installation, but its exact deployed
artifact has not been independently identified by these checks. No independent
beta release or official succession is claimed.

I have read the gradual-transition discussion in #722 and the website migration
work already shared there. I would be happy to coordinate rather than duplicate
that work, share focused regression or installation improvements, and understand
where they would be useful to the existing community. For now the recovery work
is clearly identified as an independent fork while ownership and long-term
maintainership remain matters for the people involved to agree.

Would comparing the test/migration coverage and agreeing a small first area of
collaboration be useful?

Best regards,
Manu

## Before any actual posting

Confirm the owner's wording, target thread, scope of commitment and the exact
reviewable source/CI links. Keep the existing authors and other contributors in
the conversation. An approved code PR does not approve this announcement,
repository governance changes, a release, a registry image or deployment.
