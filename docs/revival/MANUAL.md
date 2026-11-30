# Pico Lab manual: scope and separate installation artifact

This change expands the existing Spanish Markdown demonstration into a working
reference site. It changes content and the lab presentation, not the engine,
the native starter distribution or its seven locked runtime libraries.
The [roadmap](../../ROADMAP.md) remains the ordered backlog and source of truth
for acceptance gates. Technical checks below do not close the human/pilot gates.

## Source and review boundaries

- `demo-site/content/`: real YAML-front-matter Markdown pages; root pages and
  sections for learning, reference, maintenance and editable examples.
- `demo-site/themes/lab/`: API 4 lab theme, using the native default stylesheet.
- `demo-site/assets/`: local demonstration media; no remote runtime resources.
- [Installation instructions](../../demo-site/INSTALAR.md): manual installation
  into a fresh hosting directory, URL configuration, hash verification and
  directory-level rollback. No GKS or other server is contacted by this work.
- [PR #7](https://github.com/komete4/Pico/pull/7) was inspected before writing,
  then merged independently into `revival` as `3f64044` while this manual was
  being prepared. That base is integrated here; its maintainer/security/status
  corrections and single roadmap are preserved in the expanded demo.
  [PR #8](https://github.com/komete4/Pico/pull/8) changes four other Markdown
  files and explicitly leaves the parallel handbook alone. No maintainer-docs
  worktree, runtime, native theme, settings, release or server was modified.

## Reproducible lab package

Build the native candidate with the existing clean-checkout builder first:

```sh
python3 scripts/build-dist.py
native_sha=$(sha256sum dist/pico-revival-candidate.zip | cut -d' ' -f1)
python3 scripts/build-lab.py \
  --archive dist/pico-revival-candidate.zip \
  --artifact-sha256 "$native_sha" \
  --output artifacts/manual-lab
```

`--php` accepts an explicit executable path. `--output` must be a fresh path;
the builder never deletes an existing output directory. `--allow-dirty` is
available only for local development, with dirty inputs recorded in the
manifest and metrics. A frozen candidate must omit it and use committed inputs.
Clean mode checks the entire worktree, including the builder and documentation,
not only the demo folder, and records the builder commit and dirty state.

The independent `pico-lab-manual.zip` contains:

```text
pico/                         # native engine plus the manual demonstration
LEEME.md                      # the versioned manual installation instructions
candidate-build-manifest.json # original native candidate inventory
lab-manifest.json             # final file hashes and source/archive provenance
```

Keep the three root documents outside the hosting document root, which is
`pico/`. The native archive is unchanged and remains a separate minimal option.
The lab overlay replaces only its starter `content/` and `config/`, adds the
versioned lab theme/assets, and preserves every other native file byte, including
the entire default theme and all engine/dependency/license files. The original
native manifest is moved outside the altered webroot so it is not mistaken for
the new site's inventory.

The lab builder verifies the caller-supplied native archive hash, complete
native inventory and each native file hash before overlaying the versioned demo.
It uses the existing safe archive and Git-input readers; ignored local files,
symlinks/junctions, submodules and unsupported publication file types are not
accepted. Files are normalized to LF, entries sorted by repository-relative
name, modes fixed and archive timestamps derived from committed inputs. The
output includes `SHA256SUMS`, `metrics.json` and an `unpacked/` review copy.

The versioned demo configuration still belongs to the separate proposed K4 LAB
profile. **Only the lab package copy** changes `base_url` to the visible
placeholder `https://example.com/` and `rewrite_url` to `false`. The manifest
records both config hashes and those two explicit overrides. The installer
must set the actual public URL including its trailing slash. A false rewrite
setting does not remove the server's obligation to deny private files.

`lab-manifest.json` binds the native archive's SHA-256 and source commit, the
builder Git commit/dirty state, demo Git commit/dirty state, normalized demo file hashes and tree hash, config
overrides, and every final package file except the manifest itself. No build
time, local absolute path, private key, server connection or deployment command
is embedded. The top-level `SHA256SUMS` verifies the ZIP as a whole; the manifest
verifies the extracted file inventory.

## Actual archive acceptance

```sh
python3 tests/manual-site.py \
  --archive artifacts/manual-lab/pico-lab-manual.zip \
  --output artifacts/manual-site.json
```

The test extracts the actual ZIP into a disposable directory and checks its
complete inventory, hashes and native-engine preservation. Symfony YAML from
the packaged runtime parses each page's front matter and every valid fenced
`yaml`/`yml` example, plus front matter in complete fenced Markdown examples.
Intentionally invalid teaching examples must use a text fence. Every real page
must have a non-empty title and description.

A loopback development server then renders every actual page in both query
and rewrite URL modes. Checks cover title/description/robots, exactly one
canonical on valid pages and none on 404, one H1, internal links and fragments, local image/CSS
resources, image alternatives, no product JavaScript or remote resources,
absence of private/reserved addresses in external links, the 404 response and
`noindex`, and seven private-path denials. A disposable publication exercises
creation, edit, withdrawal, HTML escaping of metadata, a directly accessible
`Hidden: true` page excluded from navigation, and an underscore-prefixed page
that returns 404. Theme probes cover Unix `Time: 0`, the explicit formatted
string `'0'`, and formatted-only text with no fabricated machine timestamp.
Cleanup restores every extracted site file hash.

The JSON records the input archive hash and source commits, the real page/YAML
counts, HTTP requests and link/resource/fragment occurrences for both modes.
Any PHP warning, deprecation or fatal error in responses or server logs fails.

## Limits and human evidence

- The test uses the repository's optional loopback preview router. Its private
  path checks do not certify a hosting provider's Apache/Nginx configuration;
  the existing real-server deployment profile remains separate.
- Root-domain URL modes are covered. Subdirectory hosting and actual GKS
  configuration must be verified on the manual installation; no hosting result
  is inferred from a configured `base_url`.
- External links are screened for private addresses but are not fetched. The
  content's historical and technical citations require source review.
- Browser layout/keyboard/automated accessibility checks are separate from
  HTTP/link validation. Reduced viewports are not actual browser zoom.
- The user's first Pico installation is still a future human session. Their
  technical experience must be recorded honestly; it is not automatically
  equivalent to a non-technical beginner trial. No elapsed time, usability
  success, public beta, release, tag or deployment is claimed here.
