# Pico Lab demonstration site

This is a real, self-contained project website written in Markdown and rendered
by Pico. It is not an additional product or a static-site generator. The small
API 4 lab theme translates the native navigation/skip/footer labels, displays
the page's existing date metadata and reuses the candidate's native CSS.
No client script, remote font or visual service is required.

This is intentionally a **Spanish evaluation demo**. English is the primary
language of the public maintainer documentation in the repository; Spanish
supports the local publishing trial and working discussion. The demo is not a
second roadmap or a separately maintained product. Start with the
[documentation index](../docs/revival/README.md),
[current status and evidence](../docs/revival/STATUS.md), and the single
[roadmap](../ROADMAP.md).

Mission 003 is integrated in `revival` at `b506788` through PRs #5 and #6.
The reproducible package/browser/container measurements are pinned to their
own recorded source commits, principally `0393634`; they are not measurements
of every later documentation or merge commit. No beta, stable release, public
tag or hosted deployment is declared by this site.

`config/config.yml` records the proposed public URL `https://pico.gks.es/`.
That is a deployment target, not a statement that the site is live. Local copies
must override the URL to their actual loopback address. Use the prepared candidate
as the engine, replace its starter content/config with this site's files, and
add `themes/lab` while retaining `themes/default` for the shared stylesheet.

The remaining observations include a real beginner publishing session, actual
browser zoom/editor use and assistive-technology testing. Automated browser
and HTTP checks are separate evidence. Public Issues remain disabled and the
default branch remains historical `master`; follow the current
[contribution guide](../CONTRIBUTING.md) and fork-owned
[security policy](../SECURITY.md), not historical upstream reporting guidance.

Site text and the lab theme are MIT-licensed with this repository. Original Pico
and third-party notices remain in the installation. Work on a copy when editing;
do not overwrite the source site or a candidate archive to prepare a preview.
