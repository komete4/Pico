# Pico Local for Windows x64 — review prototype

[Español](PICO-LOCAL-ES.md) · [Issue #21](https://github.com/komete4/Pico/issues/21)

This is a working **internal review prototype**, not a published portable
release. Microsoft CRT redistribution entitlement and LGPL rebuild/relink
evidence remain unresolved. The builder requires `--internal-prototype` and
has no public distribution mode. See the [runtime/license record](PICO-LOCAL-RUNTIME.md).
Do not upload the generated ZIP to Releases, Actions artifacts or another public host.

The kit wraps the existing native **0.1.0-beta.1** package from `1c9f353` and
official PHP **8.4.28 NTS VS17 x64**. It preserves the native theme and all seven
libraries. Only the initial `web/config/config.yml` `base_url` is set to
`http://127.0.0.1:8139/`. The engine is not rewritten. `runtime/preview.php` is
the repository's preview router, including the direct-path 404 correction.

## Use the review copy

Read the bundled [English](../../distribution/local/START.md) or
[Spanish](../../distribution/local/LEEME.md) instructions. Extract the whole
ZIP into a writable folder and double-click **Start Pico.cmd** or **Iniciar
Pico.cmd**. The launcher waits for HTTP 200 from its own PHP listener before
opening the browser. Edit `web/content/index.md`, save and refresh. Press Enter
in the launcher window to stop. A Windows Job Object also closes its own PHP
process if the launcher is terminated. No other PHP process is selected by name.

The normal user needs Windows x64 with Windows PowerShell 5.1/.NET support.
No PHP, Composer, Git, Docker or administrator installation is required by the
kit. It never changes machine execution policy; the `.cmd` uses a per-process
PowerShell option. Organisation policies may still block it. Never weaken a
machine policy or expose this development server to the network.

Port 8139 is fixed in the normal shortcut. An occupied/reserved port produces a
visible error; it is not silently changed and no existing process is stopped.
Keep the launcher window open while editing. Runtime logs live outside the web
root in `runtime/state`. The launcher never overwrites Markdown or configuration.

The documented URLs are `/`, `/?hello`, `/?notes/day`; direct `/hello` and
`/notes/day` also work through the bundled router. Both missing-route forms
return 404. Content/config/PHP/Twig/manifest files remain private. Static assets
are served from the web folder. `web` can be backed up or moved independently
from `runtime`; set its `base_url` and follow `web/INSTALL.md` before PHP hosting.

## Reproduce the internal package

Builder requirements are **Python 3.12+ and Git**, separate from the user's
requirements. Start from the clean recipe commit recorded in the candidate
manifest. Supply these exact original files in a private input directory:

- Published `pico-revival-0.1.0-beta.1.zip` (SHA-256 `d7b859648a19dc108c164652e0559ae23f7468f5bb223bb1d54b7a75d726f811`).
- Official Windows PHP ZIP, matching PHP source ZIP, libiconv source archive
  and SPDX SBOM, all pinned in `scripts/build-local.py` and the runtime record.
- The exact `vcruntime140.dll` and original English `license.rtf` extracted from
  the recorded official Microsoft installer. The builder verifies the extracted
  bytes; it does not download, run or accept that installer. The DLL hash is
  not the parent installer's hash. Provenance and rights remain separate.

For example, from PowerShell in that checkout, with filenames prepared under
`C:\pico-inputs`:

```powershell
python scripts/build-local.py --internal-prototype `
  --native C:\pico-inputs\pico-revival-0.1.0-beta.1.zip `
  --php-runtime C:\pico-inputs\php-8.4.28-nts-Win32-vs17-x64.zip `
  --crt-dll C:\pico-inputs\vcruntime140.dll `
  --crt-license C:\pico-inputs\license.rtf `
  --php-source C:\pico-inputs\php-8.4.28-src.zip `
  --iconv-source C:\pico-inputs\libiconv-8f55a0aa6532f30f947261d90e72b200f350a5df.tar.gz `
  --php-sbom C:\pico-inputs\php-8.4.28-nts-Win32-vs17-x64.zip.spdx.json `
  --output artifacts\local-review
```

The destination must be new. Every input checksum is checked before ZIP
members are read or an output is created. There are no downloads or installs.
The ZIP has a sorted inventory, fixed source timestamp, file permissions and
encoding; two builds with the same recipe, inputs and compression implementation
must match byte for byte. `manifest.json` records its source commit, recipe and
file hashes; `SHA256SUMS` anchors both ZIP and manifest. `--allow-dirty` only
creates an explicitly dirty internal development preview.

PHP and component notices, the complete upstream SBOM and matching PHP/libiconv
source archives accompany the selected binaries. The SBOM describes the whole
upstream ZIP, not just this subset. Including sources does not prove LGPL
relink compliance or grant Microsoft's redistribution entitlement.

## Verification and limits

Use the **same ZIP that is being reviewed**, with its actual SHA-256:

```powershell
python tests/local-windows.py --archive artifacts\local-review\pico-local-internal-0.1.0-beta.1-windows-x64.zip --sha256 ACTUAL_ZIP_SHA256 --output artifacts\local-check\evidence.json
```

This checks the full extracted manifest, unelevated execution, a PATH without
PHP/Composer/Git/Docker, hostile external INI/proxy settings, spaces/accents,
the actual loopback listener and app-local CRT module, Markdown/config edits,
nested/accented pages, images, deletion, private files, query/direct 404s,
occupied port, Enter stop and abrupt launcher termination, then reopening with
all edited web hashes preserved. Browser opening/double-click is observed
separately. The script's timing measures HTTP/launcher readiness, not a human's
time to install or publish.

The [candidate evidence](metrics/pico-local/candidate.json) identifies the frozen
internal ZIP, its checksums and actual observed Windows checks. Current-host
PATH isolation **is not a clean Windows x64 test**. A clean image, downloaded
ZIP/SmartScreen, organisation policies, an independent beginner session and
public redistribution clearance remain separate pending checks.

No website, general README, roadmap, release or issue closure is changed by
this PR. The owner reviews the source/evidence before any later ZIP publication.
