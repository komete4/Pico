# Pico Lab demonstration site

This is a real, self-contained project website written in Markdown and rendered
by Pico. It is not an additional product or a static-site generator. The small
API 4 lab theme translates the native navigation/skip/footer labels, displays
the page's existing date metadata and reuses the candidate's native CSS.
No client script, remote font or visual service is required.

`config/config.yml` records the proposed public URL `https://pico.gks.es/`.
That is a deployment target, not a statement that the site is live. Local copies
must override the URL to their actual loopback address. Use the prepared candidate
as the engine, replace its starter content/config with this site's files, and
add `themes/lab` while retaining `themes/default` for the shared stylesheet.

Site text and the lab theme are MIT-licensed with this repository. Original Pico
and third-party notices remain in the installation. Work on a copy when editing;
do not overwrite the source site or a candidate archive to prepare a preview.
