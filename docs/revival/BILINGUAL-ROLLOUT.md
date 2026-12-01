# Offline bilingual upgrade proposal · issue #17

Status, 1 December 2026: conditional procedure for review; no live upgrade has
been performed by this work. The [owner-assisted installation on 30 November](user-test/ASSISTED-2026-11-30.md)
now documents the initial `bad311bc` build origin retrospectively, with hashes
matching retained CI provenance. It does not identify every file or the current
runtime after the owner changed configuration, installed CabrOS and published
`content/hola.md`. A fresh live snapshot and actual mount/resource definition
are still required. No GKS connection, SSH session, panel login, server write or
deployment is part of this preparation.

The owner has accepted **B: “Your website is a folder”**, English first with
complete Spanish. #19 merged as `8a313487af67f65b82af8439424f2836976d211b` after
that decision; its three recovery workflows passed before #20 merged as
`f04cb61c62dc2bd95a77894436607ccb671e74ed`. All four #20 workflows/seven jobs
passed, including beta preparation 46611680244; [STATUS.md](STATUS.md) retains
these exact-source results.
The homepage selection is settled. Neither code integration nor that selection
authorizes a change to the live owner data, resource settings or domain.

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

Use only disposable copies for a restoration rehearsal. Existing M006 evidence
already covers mapped EN/ES pairs, preserved Spanish routes/fragments,
query/rewrite modes, localized 404s, metadata, assets, switch labels and the
synthetic unpaired owner fixture. Do not repeat that full battery unless inputs
change or a new failure requires it. For the actual owner snapshot, rehearse the
remaining owner-specific differences: complete restore, unchanged extra-file
bytes, reviewed config/branding/theme changes and old→new→old selection. Capture
the old copy's rendered HTML and inventory before switching. Keep any loopback
URL override confined to copies, separately from the owner's public URL.

Switch back to the untouched old directory. Require the complete old inventory,
every owner-file hash and the captured old HTML to match their original values.
Also verify that the source archives and backup have not changed. A switch test
between idle requests does not establish atomic replacement, cache invalidation,
zero downtime or compatibility with a production host.

The existing archive rehearsal can be reproduced with the command below when
relevant. These illustrative paths must identify reviewed files; the test does
not retrieve the owner's site or replace a restore test of its actual backup:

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
test. This is technical rehearsal evidence, separate from the recorded assisted
installation, independent beginner acceptance and the still-missing snapshot of
the modified live site.

Exact frozen native/manual ZIPs were also exercised on Apache in disposable
Docker in [run 46532242868](https://github.com/komete4/Pico/actions/runs/46532242868).
Encoded query separators work, including `/?aprender%2Fmarkdown` and
`/?en%2Flearn%2Fmarkdown`; normal rewritten chapter paths work. A slash encoded
inside the rewritten path, `/en%2Flearn%2Fmarkdown`, returns 404 under Apache's
default policy. Keep that distinction; the PHP preview's encoded-path behavior
is not permission to relax Apache's `AllowEncodedSlashes` policy.

The prepared 69-Markdown target from package source `179e449` also passes the
synthetic old CabrOS (`bad311bc`) → new website (`179e449`) → old rehearsal.
Its 46 HTTP checks/four safe stops preserve all owner-fixture bytes, configuration,
branding and rollback. See [final package evidence](metrics/mission006/beta-final.json).
This does not replace the required snapshot/restore test of the actual live
owner data. Final CI is linked in [PR22](https://github.com/komete4/Pico/pull/22)
and must be green before publication; it will not be merged without final
owner acceptance. No host action is authorized by those package checks.

## Existing Coolify resource: required live inputs

The target is the owner's **existing editable installation**, not the original
first-install immutable demo. The [older K4 proposal](K4-LAB.md) retains its
historical scope and must not be used as today's mount inventory. A rebuild or
image-only rollback cannot by itself preserve or restore external owner data.

The following input record is incomplete. An authorized operator must capture
it before any change, retaining sensitive values privately. No server path,
network name, resource ID or private file URL is supplied by guesswork here.

| Required input | Current evidence / required completion |
| --- | --- |
| Existing target | Public domain `https://pico.gks.es/` is known. Record the actual Coolify destination/project/environment/resource, its Service/Application kind and installed versions. |
| Current image/runtime | Initial source/tag and short image ID are recorded in the assisted-session report. Obtain the actual full current image ID/digest, architecture, PHP version and retained rollback image; do not substitute the CI image ID or infer a full digest from its short prefix. |
| Rendered resource definition | Preserve current Compose/runtime settings, domain/internal port, health check, mounts and relevant environment. Keep secrets in the private operator backup. Record a redacted review diff. |
| Actual data locations | Inventory every host source → container destination for content, config, assets and themes, plus custom external paths/plugins. Identify which files exist only in the image or current container. Missing mounts must not be guessed from the new kit's defaults. |
| Complete backup | Capture engine, dependencies and all owner data/settings while publication is paused. Record backup archive SHA256 and a relative-path/SHA256 inventory, including actual `content/hola.md`; retain a protected copy outside the served tree and another failure domain. |
| Restore evidence | Restore that exact backup into a fresh disposable copy and match the full inventory, owner-file bytes, parsed config values and critical old HTML. The synthetic CRLF hola fixture does not satisfy this input. |
| New input | Prepared beta package source `179e449f6da62f0446c43cdd50e135f0bf42eb72` has six actual assets in [beta-final.json](metrics/mission006/beta-final.json); B69 website SHA=`e5d86c1313eaeb9966e4c6a6c22323f902c99c0b009240796b98d4c21edc5d3a`. Record that manifest and the reviewed owner-specific config/theme diff. Distribution 0.1.0-beta.1 is separate from core/API. Historical f542 archives keep [their original identities](metrics/mission006/candidates.json). A later documentation-only receipt neither rebuilds that package source nor changes its hashes. |

## Conditional update and rollback sequence

These are ordered operator steps for a later explicitly authorized change. They
are not executable server commands: actual paths and resource settings remain
unset until the input record above is complete. The [single beta checklist](BETA.md)
owns owner acceptance; this procedure does not create another readiness list.

1. **Capture before changing.** With publication paused, preserve the current
   rendered definition, full image identity, data/mount inventory, source
   snapshot and complete backup. Keep the existing image and old data directory
   unchanged. If the owner cannot establish where `hola.md`, main config or
   another file lives, stop before a deploy could remove a container-only copy.
2. **Prove restoration in a copy.** Verify the backup's SHA256, restore to a fresh
   directory and compare every file hash with the snapshot. Confirm the actual
   owner hola bytes, extra files and old HTML. Record failures or required help.
   No destructive restore into the live directory is part of this proof.
3. **Classify and prepare separately.** Apply the classification table above to
   the real snapshot and chosen candidate. Stage a fresh sibling engine/data
   copy. Preserve `content/hola.md` and extra owner files exactly. Stop on changed
   shipped files, unknown ownership, case collisions or conflicts with new paths;
   resolve each explicitly instead of overlaying the ZIP on the live tree.
4. **Review the owner's config and theme.** Apply only the bounded YAML proposal
   described above, preserving URL, title, timezone, custom values, path settings,
   ES fallback and selected theme/branding. Keep original config bytes in the
   backup; inspect the serialized diff as well as parsed values. The fresh
   Compose kit sets `rewrite_url: true` for its tested Apache profile: that is
   not authorization to overwrite the owner's existing preference. Reconcile
   any mismatch against the actual server/routing contract and record the
   approved change. Stop on unsafe or incompatible settings rather than silently
   dropping the tested restrictions.
5. **Review the snapshot-specific differences.** B is already accepted. Reuse
   the frozen technical evidence and the owner's comparison recorded in BETA;
   review the actual owner-copy differences instead of reopening A/B. Check
   same-chapter switching, canonical/reciprocal alternates, preserved ES routes,
   404 metadata, owner hola and branding. Rehearse selection of new and untouched
   old directories with this actual snapshot. If publication resumed since the
   backup, pause and reconcile those new edits before proposing a switch.
6. **Make the Coolify diff concrete.** Use the actual existing resource and
   approved absolute host paths. Identify the selected new build/image plus
   four data-directory sources; preserve the current domain and internal 8080
   only after confirming that is the resource's real contract. Retain one
   service, UID/GID33:33, read-only root/data binds, dropped capabilities,
   no-new-privileges and required tmpfs/health settings. Review the rendered
   definition against that policy. Retain the current image workflow or
   explicitly approve adopting the new build-context profile; a bilingual
   content update must not silently change the hosting method, theme or proxy.
7. **Approve one named host action.** The review record must now contain actual
   target identifiers, old/new full image IDs, old/new data/mount sources,
   backup SHA256, snapshot inventory and proposed config/resource diff. Obtain
   authorization for that concrete switch before transfer, build/load, panel
   save or deploy. A local image must be built/loaded on the selected daemon and
   architecture; no registry push, DNS change or shared-proxy restart is implied.
8. **Switch and check the integration.** Only after that authorization, apply
   the reviewed resource definition and fresh data sources. Check health/logs,
   EN root and ES home, one preserved ES chapter and EN counterpart, owner hola,
   local assets, unknown404 and previously known private-path denials without
   retrieving private bodies. Confirm correct canonical/language/switch behavior
   for those pages and compare preserved owner hashes. This is a bounded host
   integration check, not another full browser/dependency battery.
9. **Return image and data together on failure.** Triggers include changed owner
   bytes, lost content/branding, bad routes or metadata, failed health/private
   protection, wrong paths or discarded runtime restrictions. Return the same
   resource to its recorded old image **and** old content/config/assets/themes
   sources, Compose/settings and any custom mounts. Verify old owner hashes,
   critical HTML/routes and health. Do not rely on an image-only UI action.
   Keep the backup and both directories; reconcile post-snapshot edits before
   accepting any rollback that could otherwise lose writing. No zero-downtime
   or atomic-switch claim is made.

Coolify distinguishes [Compose Applications and Empty Services](https://coolify.io/docs/applications/builds/docker-compose).
Its [rollback documentation](https://coolify.io/docs/applications/deployments/rollbacks)
describes restoring retained application images with current runtime settings,
not restoring persistent files. Do not assume that UI also covers the existing
Compose Service. [Storage persistence is not backup](https://coolify.io/docs/core/persistent-storage/storage-mounts/overview).
The four-directory restoration contract above is therefore separate from image
retention. **Inference:** the locally tested build/mount profile can be used by
a compatible Coolify version once its actual rendered definition is reviewed;
the container CI does not establish panel, proxy/TLS or architecture acceptance.

## Present limit

Initial build origin has been reconstructed; the edited live snapshot, current
mount definition and full image/runtime identity have not been captured here.
That missing inventory currently prevents an exact executable host diff and
real-site restoration proof. No private source is invented to remove the block,
and no access or deployment is assumed. The operator can review the preservation
rules and frozen candidates now; actual-host approval waits for those inputs.

The operator retains the complete backup and unchanged old directory throughout.
Any unresolved collision, changed owner hash, missing route/fragment, failed
metadata check or different rollback HTML blocks acceptance of the new copy.
If publication resumed after the snapshot, preserve and reconcile those new
edits before considering any later switch or rollback.

This proposal adds no installer, administration panel, writable web endpoint or
automatic deployment. Applying a reviewed copy to an actual host is a separate
operator action and requires its own authorization and hosting checks.
