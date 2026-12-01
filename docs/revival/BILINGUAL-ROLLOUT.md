# Offline bilingual upgrade proposal · issue #17

Status: procedure for review and local rehearsal. This document does not record
a live upgrade, a human usability trial or a verified deployed commit, archive
hash or PHP version. No GKS connection, SSH session, server write or deployment
is part of this procedure. The configured public URL alone does not identify
the files or runtime currently served there.

The route contract is [BILINGUAL.md](BILINGUAL.md); exact page IDs are in
[i18n-routes.json](i18n-routes.json). The automated previous-site fixture uses
the 29-page Spanish manual from `bad311bcf73d342f2733b90733d90fd2253c3e85`.
That fixture is not assumed to be a copy of the owner's live installation.

## Expected changes

- The root becomes English. The former Spanish home is available at `?es`
  (`/es` with rewriting).
- Existing Spanish chapter IDs, directory-index aliases and body fragments
  remain, as mapped in the route contract. Their English counterparts are new
  pages under `en/`.
- The root and `en/` error pages are English; `es/` errors are Spanish. Errors
  retain HTTP 404, are noindex and emit no canonical or hreflang.
- The candidate supplies explicit page languages, reciprocal translation
  metadata, required local assets and localized theme labels/templates. Real
  pairs advertise their own canonical and alternates; an unpaired owner page
  keeps its own canonical and links to the other language's home with a visible
  missing-translation/home label, without invented hreflang.

These are reviewed content/theme changes, not permission to replace unrelated
site files or change the owner's selected theme.

## Inventory and backup before preparing a copy

Pause publication for the snapshot and retain a complete backup of the actual
site: content, configuration, assets, themes, plugins, engine and dependencies.
Record an inventory of relative paths and SHA256 hashes, including files absent
from the repository. Keep both that backup and the existing site directory
unchanged. A repository checkout or an old demonstration ZIP is not a substitute
for this owner backup.

Record separately the previous artifact, the proposed new artifact and any
optional theme archives, with their actual hashes and available provenance.
Record the PHP executable/version used for the rehearsal when it runs. Do not
fill missing deployed identities from a local commit or infer them from the
29-page CI fixture.

Compare the owner inventory with the verified previous artifact and the proposed
new file inventory before copying anything. Classify each path:

| Classification | Action on the fresh new copy |
| --- | --- |
| Known previous shipped file, still identical to its recorded hash | Use its reviewed replacement from the new candidate; apply the route map for shipped manual pages. |
| Known previous shipped file modified by the owner | **Stop.** Preserve it and resolve the difference manually; its old name does not authorize replacing it. |
| Extra owner file with no new-path collision | Copy its exact bytes to the new copy and include it in the preservation inventory. |
| Extra owner file colliding with new Markdown, asset, theme or another candidate path | **Stop.** Resolve the collision explicitly before continuing; never overwrite it automatically. |
| File whose previous ownership or identity cannot be established | **Stop.** Classify it with the operator before choosing either version. |

Review case-insensitive filename collisions as well as exact spelling. Keep
private drafts and backups outside the served tree. Custom external directories,
plugins or path settings require their own review; a path into the old directory
can otherwise make the new copy appear to work while reading the old files.

## Prepare the new directory and configuration proposal

Extract the verified new manual archive into a fresh, separate directory. Keep
its reviewed engine/bootstrap, `lib/`, `vendor/` and server-protection files.
Do not overlay the old engine or dependencies. The seven-library runtime is not
changed by adding language metadata or an optional theme.

Apply the completed file classification to this copy only. Preserve owner
Markdown and assets byte-for-byte, including UTF-8 bytes and CRLF line endings.
Preserve extra configuration files byte-for-byte. The synthetic rehearsal uses
an unpaired `hola.md` with CRLF/UTF-8, an owner asset and extra configuration;
these fixtures demonstrate preservation mechanics, not the contents of the
owner's unavailable `hola.md`.

Parse the owner's main configuration and the candidate's configuration with
the real Symfony YAML library on the preparation machine. Produce a reviewed
configuration proposal on the new copy. Preserve the owner's `base_url`,
`site_title`, `timezone`, custom keys, path/rewrite settings and current `theme`.
Keep `language: es` as the fallback for unmarked owner content; every shipped
page declares its own `Language`. A different owner fallback needs an explicit
decision before proceeding.

The bilingual addition is limited to the candidate's `cabros.languages` and
`cabros.locales` mappings, which the lab and CabrOS templates use for languages
and labels. Preserve other existing `cabros` keys. If owner mappings already
overlap those additions, stop for a manual merge instead of silently replacing
them. In the reviewed fixture, copy the owner's `brand`, `footer` and `tagline`
values verbatim into **both proposed locale mappings** as well as retaining
their old keys. Keeping only the old keys is insufficient: locale labels can
override them and change the visible branding. Do not invent translations of
owner text. Customized `top_links` that conflict with the language-specific
candidate links stop the rehearsal for a manual proposal; do not guess new page
IDs or translations for them.

YAML parsing/dumping can alter comments, quoting or formatting: retain the
original configuration bytes in the backup, inspect the proposed diff and
compare preserved values after parsing. This bounded merge is not a universal
configuration or site validator.

CabrOS remains optional. Retain the installed theme selection. If it is CabrOS,
explicitly select and verify the corresponding updated optional templates and
labels in the new copy; an old CabrOS ZIP does not supply bilingual support by
itself. Preserve any customized old theme unchanged for rollback, and resolve
modified-theme collisions manually. Do not switch a lab site to CabrOS as a
side effect of this exercise. Another custom theme needs separate acceptance
of its language navigation and metadata.

## Rehearse old → new → old offline

Use only disposable local copies and a loopback server. Capture the old copy's
rendered HTML and owner-file inventory before the first switch. Select the new
directory between requests, then check all mapped EN/ES pairs, preserved Spanish
routes/fragments, query and rewritten URLs, encoded nested routes, localized
404s, navigation, canonical/hreflang, local assets and language-switch labels.
Exercise the selected theme and the synthetic unpaired owner page with its
Spanish fallback. Keep any loopback URL override confined to the rehearsal
copies; it is not a change to the owner's recorded public URL.

Switch back to the untouched old directory. Require the complete old inventory,
every owner-file hash and the captured old HTML to match their original values.
Also verify that the source archives and backup have not changed. A switch test
between idle requests does not establish atomic replacement, cache invalidation,
zero downtime or compatibility with a production host.

The planned test command uses actual archive inputs. Replace the illustrative
paths below with reviewed files; the test does not retrieve the owner's site:

```sh
python tests/bilingual-upgrade.py --previous-archive artifacts/previous-manual.zip --archive artifacts/bilingual-manual.zip --php /absolute/path/to/php --output artifacts/bilingual-upgrade.json
```

For a previous CabrOS installation, add
`--previous-theme artifacts/previous-cabros.zip`. This identifies the old optional
theme for the previous profile; it does not select or install a new theme. The
new input must contain the explicitly selected, verified new CabrOS profile
before it can demonstrate a CabrOS upgrade. On WIN11-WORK the available portable
executable is `C:/Users/komet/Documents/ChatGPT/PIco/.tools/php84/php.exe`; record
its observed version from the actual run.

## Evidence and operator decision

The [frozen candidate evidence](metrics/mission006/candidates.json) records the
actual `bad311bc` CI manual and clean `f54234a` lab/CabrOS ZIP identities. Both
offline profiles pass on PHP 8.4.28: 46 HTTP checks and four safe-stop cases each,
with owner-file bytes, preserved configuration/branding and exact old HTML/files
after rollback. Source/archive inputs remain unchanged. The detailed local
reports are `artifacts/mission006/frozen-upgrade-lab.json` and
`artifacts/mission006/frozen-upgrade-cabros.json`; candidate CI reruns the same
test. This is technical rehearsal evidence, separate from the still-required
human observation and the unknown live-site inventory.

The operator retains the complete backup and unchanged old directory throughout.
Any unresolved collision, changed owner hash, missing route/fragment, failed
metadata check or different rollback HTML blocks acceptance of the new copy.
If publication resumed after the snapshot, preserve and reconcile those new
edits before considering any later switch or rollback.

This proposal adds no installer, administration panel, writable web endpoint or
automatic deployment. Applying a reviewed copy to an actual host is a separate
operator action and requires its own authorization and hosting checks.
