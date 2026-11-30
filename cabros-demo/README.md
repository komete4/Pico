# CabrOS evaluation content

These are optional, public demonstration profiles. They do not change the
native distribution, the existing `demo-site/`, a running preview, or another
project. They contain no real personal or operational data.

- `manual/` overlays the complete Spanish `demo-site/` in a fresh local copy.
  All 29 original Markdown pages are retained; the original home becomes
  `manual.md`, while the new home exercises the optional editorial template.
  Its original title and body are retained; only `Nav: Manual completo` is
  added in the copy to distinguish the handbook link from the new home.
  The copied 404 adds a directory cue; the original `demo-site/` stays unchanged.
  `specimen` adds an image, code and a wide table. `specimens/notes/nested`
  exercises navigation at three levels.
- `personal/` is a fictional small notebook with ordinary pages and articles,
  with and without author/date metadata.
- `minimal/` has no front matter on its pages and no optional theme settings.
- The `native` preparation profile uses the same manual plus specimen pages
  with the unchanged current native theme. Its welcome is the original manual
  home because that theme has no `home.twig` editorial template.

The theme itself lives in `themes/cabros/`. The default theme remains in
`distribution/site/themes/default/`, without modifications. This demonstration
is not included in either the optional theme ZIP or the minimum engine ZIP.

## Prepare an isolated local copy

Build a reviewed native candidate first with `scripts/build-dist.py` from a
clean checkout. Use its actual SHA-256, not a hash from another commit:

```sh
python scripts/build-dist.py --output artifacts/native-candidate
python scripts/prepare-cabros-demo.py \
  --archive artifacts/native-candidate/pico-revival-candidate.zip \
  --artifact-sha256 NATIVE_ZIP_SHA256 \
  --profile manual --port 8086 --output artifacts/cabros-preview-manual
php -S 127.0.0.1:8086 -t artifacts/cabros-preview-manual/pico \
  artifacts/cabros-preview-manual/preview.php
```

Use `--php /absolute/path/to/php` when PHP is not on the PATH. The preparation
script writes the exact server argument list to `start-command.json`; it does
not start or stop any process. Use an available port and a fresh output path.
The server binds only to loopback. It is for local evaluation, not hosting.

For the other profiles, change `--profile`, `--port`, and `--output` together.
Do not reuse a running copy. A development checkout needs `--allow-dirty`;
that state is recorded honestly in `preview-manifest.json`. A frozen delivery
must use committed inputs without that flag.

The builder validates the native ZIP's caller-supplied SHA-256, complete
inventory, and every native file hash. It preserves engine, dependencies,
licenses, and the default theme byte-for-byte. Only a newly allocated temporary
copy has its starter content/config replaced. The native provenance is kept
outside the document root; `preview-manifest.json` records the final file hashes.
Only versioned or non-ignored development content in the named source folders
is selected. Symlinks, junctions, submodules, hidden files and unsupported file
types are rejected by the existing source reader.

The profile config uses `https://example.com/` in source. Preparation overrides
only the isolated copy with its actual loopback URL. No hosted address is
declared live, and no server is contacted.

## Evaluate

- Home: `/`; complete original handbook hub: `/manual`.
- Manual navigation: `/instalar`, `/aprender/markdown`, `/referencia/temas-twig`.
- Image/code/wide table: `/specimen`.
- Deep navigation: `/specimens/notes/nested`.
- Missing page: `/not-a-real-page` (HTTP 404).
- Personal article: `/journal/notebook` on the personal profile.
- Minimal Markdown: `/` and `/note` on the minimal profile.

Change the operating system or browser colour preference to evaluate light
and dark. Native details/summary navigation and focus styles work with the
keyboard. Use the browser's zoom control for a genuine zoom observation;
automated narrow viewports alone are reflow evidence. No selector, font
download, runtime package or product JavaScript is needed.

## Build the optional theme package

```sh
python scripts/build-cabros.py --output artifacts/cabros-theme
```

The ZIP contains `themes/cabros/` and a top-level manifest. Copy only the theme
directory into an existing Pico installation and set `theme: cabros` in its
normal configuration. The same procedure works after extracting a fresh Pico
candidate. Existing content and configuration remain yours. The theme README
documents its variables and optional metadata; no core changes are necessary.

The package builder uses sorted paths, LF-normalized text, fixed file modes
and committed timestamps. It records file hashes, commit and dirty state,
compressed/extracted bytes, CSS/Twig bytes, and SHA-256. Repeating a clean build
from the same commit produces the same ZIP. Screenshots, demonstration content,
the engine, and dependencies are excluded.

Validate the actual ZIP in both a fresh native site and a representative
existing site, preserving all content, assets, configuration and engine bytes
until the explicit theme-selection change:

```sh
python tests/cabros-package.py \
  --archive artifacts/cabros-theme/pico-theme-cabros.zip \
  --native-archive artifacts/native-candidate/pico-revival-candidate.zip \
  --php /absolute/path/to/php --output artifacts/cabros-package.json
```

The check verifies the archive inventory and every theme hash, original license,
absence from the minimum engine ZIP, installation into both profiles, and PHP
rendering from the actual installed archive. Build twice into fresh output
directories and compare their ZIP SHA-256 values to verify reproducibility.
