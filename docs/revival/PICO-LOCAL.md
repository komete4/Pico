# Pico Local for Windows x64 — review prototype

[Español](PICO-LOCAL-ES.md) · [Issue #21](https://github.com/komete4/Pico/issues/21)

## Clean Windows VM result · 2026-12-02

The exact **private complete ZIP** from recipe `37cf249`, SHA-256
`04d16f84f939aa8918c91e0b77d463239b070e9ece345ad7f3030141f468f457`,
passed its first launch **with the VM network disconnected before launch** on
a new Windows 11 Enterprise Evaluation x64 26H2 VM, build **26300.9457**.
The [winver capture](metrics/pico-local-clean-win11-20261202/windows-version.png)
independently confirms the displayed edition/version/build; older registry and
desktop base-build labels are retained in the evidence. Evaluation activation
was not performed: the desktop says "Windows License is expired". No activation
bypass was used; this is a temporary evaluation-image test, not retail-image or
long-running evaluation coverage.
The standard `pico` account had no administrator token, no PHP in PATH and no
system `vcruntime140.dll`. Explorer extraction, double-click, automatic Edge
opening, Notepad editing/saving, browser refresh and persistence after closing
and reopening Pico were observed. No UAC, runtime installer or firewall prompt
appeared. Edge's first-use welcome and Notepad's autosave tip did appear.

The listener was `127.0.0.1:8139`, PHP loaded the kit's app-local CRT, private
content/config/vendor routes returned 403, and missing query/direct routes
returned 404. The edited Markdown hash remained identical after reopening.
See the [machine-readable evidence](metrics/pico-local-clean-win11-20261202/result.json)
and [saved Notepad edit](metrics/pico-local-clean-win11-20261202/complete-notepad-saved.png)
/ [reopened offline site](metrics/pico-local-clean-win11-20261202/complete-reopened-offline.png).

For maintainers, the [exact optional observer](metrics/pico-local-clean-win11-20261202/observe-windows.ps1)
uses Windows PowerShell/.NET and virtual COM1 at 115200 baud. Run it as the
standard account before Pico; it records JSONL under `Desktop/Pico-validation`
and the serial console. Its only serial commands are `inventory`, `archives`,
`checks` and `close-observer`. It cannot launch Pico or edit content; those GUI
steps were observed separately. It is test tooling, not part of either ZIP.
The adjacent `SHA256SUMS` freezes the evidence bytes across Git checkouts.

After restoring the pre-Pico snapshot, the **published lightweight ZIP**
`70fa3ebc…cedd` correctly refused to start because that image lacks its documented
system-CRT prerequisite. It displayed Microsoft's official installer link;
Pico did not install it or ask for elevation. This is a prerequisite failure,
not a successful lightweight offline/editing test. No CRT was manually installed.

Both ZIPs were transferred as unchanged files on read-only virtual media and
hashed inside Windows. They were extracted with Explorer into user-owned paths
with spaces. This did **not** test a browser download/Mark-of-the-Web warning,
an accented path on this VM, a beginner session or every Windows edition/policy.
The earlier prepared-host tests remain separate. The VM and its clean and
successful-complete snapshots are retained, powered off, for repetition.

**Publication: still pending for the complete ZIP.** The clean offline condition
is now evidenced for this image; [CRT entitlement and the LGPL source/relink
route](PICO-LOCAL-RUNTIME.md#complete-format-checked-materials-and-publication-conditions)
remain unresolved. Functional success does not establish redistribution rights.

## Authorized experimental lightweight publication

The owner authorized publishing **Pico Local 0.1.0-alpha.1 for Windows x64**
without a clean VM, with that limitation explicit. This is the lightweight
profile only: native Pico from the same beta, MIT launcher and permissive
library notices, without PHP or Microsoft binaries in the original ZIP.
Internet and compatible installed x64 CRT remain first-use requirements.
At publication time there was no clean-VM test; the later result above records
the missing-CRT outcome. A successful lightweight disconnected restart remains
unverified on a clean image with its prerequisite satisfied.

Build the public ZIP from the clean **integrated commit**, using the existing
input hash and a fresh output directory:

```powershell
python scripts/build-local-alternative.py --experimental `
  --native C:\pico-inputs\pico-revival-0.1.0-beta.1.zip `
  --output artifacts\pico-local-public
```

This mode names the asset `pico-local-0.1.0-alpha.1-windows-x64-light.zip`,
includes root licenses/notices and experimental EN/ES instructions, and refuses
dirty builds. The private builder mode and all frozen candidates remain
available for historical reproduction. Complete PHP/CRT and WASM downloads
remain private until their separate redistribution/test conditions are met.

## Earlier two-candidate review · 2026-12-02

**Native PHP is the Windows direction; publication is reserved for owner review.**
The current [two-candidate record](metrics/pico-local-native-candidates/decision.json)
identifies the exact private ZIPs, download/disk sizes and checks. Earlier
`2923215` and `0327e6f` packages and receipts remain frozen under their original
names/hashes; they are not silently replaced by the new candidates.

| Candidate | First use | Prerequisite/limit |
| --- | --- | --- |
| Lightweight | Extract, double-click Start Pico; official PHP is downloaded and verified automatically once. | Existing compatible system CRT, Internet for initial PHP download. No automatic Microsoft installation. |
| Complete | Extract, double-click Start Pico; PHP and a pinned app-local CRT are included. | Intended first use offline on Windows 11; clean-machine/offline acceptance and CRT/LGPL distribution gates remain pending. |

Both preserve the same native beta, theme, seven libraries and initial local
configuration. The launcher leaves `web` intact. The lightweight profile checks
the port before downloading, recovers its marked partial download after an
interrupted attempt and checks the full archive SHA-256 before extraction.
Foreign/unmarked work directories are refused instead of deleted. An abrupt
exit in the narrow directory-created/before-marker interval consequently needs
a fresh kit folder with the owner's `web` copied safely; recovery is not claimed
for every conceivable interruption.

**Recommendation:** review the lightweight format for first experimental
publication once its system-CRT prerequisite and clean-Windows result are
accepted. It avoids redistributing PHP/CRT binaries from Pico. Do not market it
as universally prerequisite/admin free. Keep the complete format private until
the redistribution gates are resolved; it is closer to the desired offline-first
experience, but a successful prepared-host run cannot establish that experience
on a factory image. Neither native ZIP has been published by this follow-up.

The current host is Windows 11 Pro x64 `10.0.26300`, account `WIN11-WORK\komet`,
non-elevated and without the Administrators SID in its token. Its system CRT
`14.44.35211.0` was already present, and is not described as factory-installed.
No clean Windows VM/snapshot or factory-runtime inventory was available. See
the [host and acceptance record](metrics/pico-local-native-candidates/host.json).

## Earlier publication review

**Publication pending.** The self-contained ZIP remains private. The revised
[runtime review](PICO-LOCAL-RUNTIME.md) distinguishes the applicable license
conditions from evidence not yet established: the publisher's Microsoft CRT
entitlement/recipient terms and a complete usable LGPL source/relink route.
LGPL does not invariably require object files or a byte-identical rebuild.
The license holder/adviser must resolve those precise questions; this is not
a blanket finding that PHP cannot be redistributed or that Visual Studio must
be purchased.

Manu also [reported a successful first launch on another Windows laptop](metrics/pico-local-publication/owner-laptop.json):
unzip and double-click, without installing anything else. He did **not** edit
Markdown there. Its Windows build, measured ZIP hash and pre-existing runtime
state are unknown. This is owner-confirmed startup evidence, separate from the
development machine's 25 checks and from a clean-machine test.

The **official-download profile** ships only
Pico and the launcher/setup sources. It obtains the pinned PHP archive directly
from PHP's official HTTPS origin onto the user's machine and uses an existing
compatible x64 Microsoft runtime from Windows' System32. It does not redistribute
those PHP/CRT binaries, copy a system DLL or run/accept Microsoft's installer.
If the prerequisite is missing, the user must obtain the official installer,
review its terms and possibly get administrator approval. It is consequently
a narrower prepared-computer profile, not the original unconditional
unzip-and-run/no-administrator promise.

See the alternative's [English](../../distribution/local/ALTERNATIVE-START.md) /
[Spanish](../../distribution/local/ALTERNATIVE-LEEME.md) instructions and
[earlier decision/evidence record](metrics/pico-local-publication/decision.json).
Its ZIP also remains private: prepared-host success is not validation of the
missing-prerequisite installer or a clean Windows/HTTPS-download/Explorer/
Notepad workflow. This follow-up does not label the alternative publicable.

### Reproduce the separate official-download candidate

From its clean recipe commit, use Python 3.12+ and Git on the maintainer's
computer. The only builder input is the published native beta ZIP with SHA-256
`d7b859648a19dc108c164652e0559ae23f7468f5bb223bb1d54b7a75d726f811`:

```powershell
python scripts/build-local-alternative.py --internal-prototype `
  --native C:\pico-inputs\pico-revival-0.1.0-beta.1.zip `
  --output artifacts\local-official-review
python tests/local-windows.py --profile official-download `
  --archive artifacts\local-official-review\pico-local-official-inputs-candidate-0.1.0-beta.1-windows-x64.zip `
  --sha256 <ZIP-hash-from-SHA256SUMS> `
  --output artifacts\local-official-review\windows-test.json
```

Use a fresh output directory for each build/test. The Windows test needs an
unelevated x64 session, a compatible **already installed** CRT and free port
8139. First setup performs a real PHP HTTPS download; subsequent setup verifies
existing files without needing the cached archive. It tests a corrupt download,
modified destination, invalid/missing profile, 25 HTTP responses, content/config
edits, restart and safe shutdown. CLI automation does not establish Explorer,
Notepad, SmartScreen or missing-CRT acceptance. The tracked decision record
identifies the exact tested ZIP, clean recipe commit, repeated-build result and
the remaining manual steps; the ZIP is not attached to the PR or CI.

For the lightweight automatic first start, failed/interrupted initial download
and retry, also run:

```powershell
python tests/local-download-failures.py `
  --archive artifacts\local-official-review\pico-local-official-inputs-candidate-0.1.0-beta.1-windows-x64.zip `
  --sha256 <ZIP-hash-from-SHA256SUMS> `
  --output 'artifacts\download failures á'
```

Its local CONNECT proxy either denies setup or forwards official HTTPS/TLS
unchanged slowly enough to terminate the launcher during a partial download.
It changes no system proxy, URL/hash pin, certificate check or network adapter.
The next actual **Start** recovers and serves Pico; a subsequent prepared start
under the denying process-local proxy needs no setup request. This establishes
those failure/retry cases, not a fully disconnected Windows machine.

The complete format is assembled with the existing
`scripts/build-local.py --internal-prototype` command below and tested by the
same `tests/local-windows.py --profile self-contained` checks. It contains the
matching sources/notices and app-local CRT, has no downloader/installer path,
and remains explicitly private.

### Clean-Windows protocol and remaining coverage

The earlier [host inventory](metrics/pico-local-publication/host.json) found no
clean local/cloud VM. The later authorized Proxmox test is recorded above.
For further images and the untested coverage, the reviewer should:

1. Record Windows edition/build/x64, normal-user token and any existing CRT.
   Obtain the **exact candidate** over authenticated private HTTPS, measure its
   SHA-256, and record any download/SmartScreen warnings without bypassing them.
2. Save a snapshot **before either candidate runs** and record the CRT already
   present in that image, not merely the one detected later. Extract with
   Explorer into a writable path containing spaces and accents.
3. Lightweight: with Internet available, double-click **Start Pico** (no manual
   Get PHP step); record download, hash verification, warnings and browser
   readiness. If CRT is missing, verify the message and official Microsoft
   installer/terms/UAC path; record any administrator assistance separately.
4. With Notepad edit `web/content/index.md`, save UTF-8 and refresh. Create
   `web/content/notes/day.md` (not `.md.txt`) and visit `/?notes/day`.
5. Press Enter to stop, **disconnect the VM's network**, then reopen and verify
   edit/save/refresh, content and configuration persist without a new download.
   For the complete candidate restore the original snapshot, make the verified
   ZIP available without installing runtimes, and disconnect the network
   **before its first launch**. Repeat the same editing and route checks.
6. Confirm a missing query/direct page is 404, private content/config are 403,
   and an occupied port reports an error without stopping the unrelated app.
7. Preserve hashes, screenshots, actual actions/time, help and errors. A pass
   needs the observed GUI workflow and unchanged edited files, not just HTTP
   success. Keep issue #21 and the ZIP private until that evidence is reviewed.

Use the **same standard account and factory image** for both runs; restore the
snapshot between them. Record OS edition/build, account/group/elevation,
factory CRT absence/version, candidate hash, manual actions, actual download
and disk bytes, any UAC/SmartScreen/policy prompt, adapter-disconnected state,
and every pass/fail. Current-host tests establish standard-token operation;
the result above now establishes standard-account permissions and the complete
first offline boot on one clean image. The other coverage must not be inferred.

For the self-contained profile, this workflow cannot replace its separate
Microsoft/LGPL redistribution gates. Choosing a prerequisite-based public
profile would also be an explicit change from the original portable goal.

## Original self-contained internal prototype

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
PATH isolation **is not a clean Windows x64 test**. The later result above adds
one clean image. Browser ZIP download/SmartScreen, organisation policies, an
independent beginner session and complete-format redistribution clearance remain
separate pending checks.

No website, general README, roadmap, release or issue closure is changed by
this PR. The owner reviews the source/evidence before any later ZIP publication.
