# Pico Local PHP-WASM spike — frozen experimental reference

For [Pico #21](https://github.com/komete4/Pico/issues/21). This is an experiment,
not an approved public kit. Keep all generated ZIPs private. The native beta,
PR #41 artifacts, public site, core, themes, plugins and roadmap are preserved.
Read the [comparison and decision](../../docs/revival/PICO-LOCAL-WASM.md).

## Frozen experimental option

Preserved at the owner's request, with **no maintenance or runtime updates
planned**. Recipe/code commit:
[`ad46905`](https://github.com/komete4/Pico/commit/ad46905dcc5413ceb8245039d0ef136df99ad1f9).
Measurements/receipts:
[`e483cbc`](https://github.com/komete4/Pico/commit/e483cbca35c084337a08e9a97cbd68145c8bb2e9).
Use the recipe commit to reproduce the frozen manifest; running the builder
from this documentation follow-up would record a different source commit.
The original ZIP/checksums are unchanged and remain private: missing
PHP/LGPL/npm notices and an unestablished corresponding-source/build/relink
route prevent redistribution clearance. See the report for the exact gaps and
primary terms. Do not treat this frozen option as an actively supported kit.

For the owner's private copy, double-click **Iniciar Pico.cmd** / **Start
Pico.cmd**, visit **http://127.0.0.1:8151/**, edit **`web/content/index.md`**, save
and refresh. Press Enter to stop. Eighteen HTTP checks passed on prepared
Windows; fully offline operation and a clean Windows image remain pending.

## Reproduce on Windows 11 x64

Maintainer requirements: Python 3.12+, Node **24.19.0**, npm **11.17.0**, Git.
Those are preparation tools; the assembled review kit includes its own Node.
Use a normal, unelevated account and new output directories.

1. In this directory run `npm ci --ignore-scripts --no-audit --fund=false`.
   `package-lock.json` pins the 29 installed packages and registry integrity.
   No install script or custom PHP compilation is required. The experiment
   deliberately retains the full `@php-wasm/node` dependency tree.
2. Obtain the exact public native beta ZIP and official Node ZIP. Verify hashes
   before extraction or execution:

| Input | URL | SHA-256 |
| --- | --- | --- |
| Native beta | [published ZIP](https://github.com/komete4/Pico/releases/download/revival-v0.1.0-beta.1/pico-revival-0.1.0-beta.1.zip) | `d7b859648a19dc108c164652e0559ae23f7468f5bb223bb1d54b7a75d726f811` |
| Official Node | [v24.19.0 Windows x64](https://nodejs.org/dist/v24.19.0/node-v24.19.0-win-x64.zip) | `57f71ab3652e797d84acddc79c81cc9ff1c6ddb2a1974cdb83f00fee9bff4c73` |
| PR #41 private reference | Owner's frozen `artifacts/local-official-0327e6f-a/pico-local-official-inputs-candidate-0.1.0-beta.1-windows-x64.zip` | `b90293aa97d7f5ba99f05e53b2adf4478d717bd514e800f5612be268842abfc4` |

The Node archive was checked against its official
[SHASUMS256.txt](https://nodejs.org/dist/v24.19.0/SHASUMS256.txt) before extraction.
The private PR #41 reference is not uploaded or reconstructed by this recipe.

3. Check DOM/mbstring, then compare identical web/config copies:

```powershell
node probe.mjs
python compare.py --reference C:\pico-inputs\pico-local-official-inputs-candidate-0.1.0-beta.1-windows-x64.zip --node C:\node-v24.19.0-win-x64\node.exe --output ..\..\artifacts\wasm-comparison
```

The comparison uses port **8147**, copies the web from the verified reference,
adds identical test Markdown, and downloads PHP from its official source into
the **new reference copy**. It never writes the original ZIP. It tests WASM
first: home/nested, live external edit, accents/image, restart, 404/private files
and loopback; then repeats against native PHP. Expect 18 HTTP checks per adapter.
Times are process-to-HTTP measurements, not human or cold-cache benchmarks.

4. From a committed clean checkout, assemble and test the review ZIP:

```powershell
python build.py --native C:\pico-inputs\pico-revival-0.1.0-beta.1.zip --node-zip C:\pico-inputs\node-v24.19.0-win-x64.zip --output ..\..\artifacts\wasm-internal --internal-only
python kit-test.py --archive ..\..\artifacts\wasm-internal\pico-local-wasm-INTERNAL-windows-x64.zip --sha256 HASH_FROM_SHA256SUMS --output '..\..\artifacts\kit con espacios á'
```

`--allow-dirty` is only for labelled development previews. The builder requires
the existing pinned native package, retains its licenses/author credits and
changes only initial `base_url` to **http://127.0.0.1:8151/**. It includes Node's
complete LICENSE and the npm package notices as received; this is **not** a
finding that every redistribution/source obligation is satisfied.

The kit test verifies all packaged hashes, runs the exact `.cmd` via Windows
`cmd.exe` without Node/PHP/Git/Composer/Docker on PATH, edits Markdown, restarts,
stops on Enter and retains the unrelated listener on port conflict. It clears
hostile inherited Node options. It requests the default browser after HTTP 200;
it does not certify literal Explorer double-click or browser rendering.

For a manual preview, extract the private ZIP into a new writable directory,
double-click **Iniciar Pico.cmd** / **Start Pico.cmd**, and follow **LEEME.txt**.
Press Enter or Ctrl+C in that console to stop only this Node server. No PHP
child process is started. Do not expose the development server to the network.

## Remaining acceptance and redistribution work

No clean Windows VM without Visual C++ was available. Static PE imports are
recorded by `inspect-pe.py`; they do not prove complete CRT independence.
The machine's adapters were not disabled: full offline and clean-Windows
HTTPS/Explorer/SmartScreen acceptance remain unverified. No prerequisite,
compiler, Microsoft installer or EULA was installed/accepted for this spike.

Node/third-party notices, GPL Playground JS/WASM source/build obligations,
PHP-3.01 and incorporated libraries including LGPL still need review before
redistribution. The experiment does not remove PR #41's publication gates.
The source and evidence are retained publicly. The assembled ZIP remains
private because its redistribution requirements are not yet established.
No release, production change or issue closure is part of this preservation.
