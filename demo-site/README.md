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

## Spanish reference manual

The demo now contains a full Spanish learning/reference site, not only a
welcome page. Start with [manual installation](INSTALAR.md); the editable
sources live in `content/`, grouped into `aprender`, `referencia`, `cuidar`
and `ejemplos`. Root pages explain the product, history, installation and
independent project status. The public maintainer documentation remains English.

The API 4 lab theme groups visible pages by their first directory segment using
native HTML details/summary, without JavaScript. It adds a canonical for valid
pages only and displays explicit formatted dates without inventing timestamps.
No engine or native-theme change is required.

Use [the separate manual build](../docs/revival/MANUAL.md) for
`pico-lab-manual.zip`. It preserves the native engine and default CSS, adds the
demo and records all hashes. Its installed configuration deliberately starts
with `https://example.com/` and query routes; change that URL before use.
The versioned K4 source configuration above is unchanged. Neither artifact nor
this manual authorizes a deployment, release or settings change.

The independent maintainer-docs [PR #7](https://github.com/komete4/Pico/pull/7)
is preserved in its own worktree. Its status corrections are retained in the
expanded demo text; the manual does not introduce a second acceptance backlog.
Real beginner/pilot, browser-zoom and reporting-channel gates remain in the
single [roadmap](../ROADMAP.md). A technically experienced first-time Pico user
does not automatically stand in for a non-technical beginner trial.
