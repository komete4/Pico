# Pico Local: PHP WebAssembly spike

Internal, time-boxed experiment for [#21](https://github.com/komete4/Pico/issues/21),
2026-12-02. **Preserved as a frozen experimental option, with no planned
maintenance.** The spike's conclusion remains: do not replace PR #41 with this
profile. It runs
Pico without a core rewrite or a custom PHP build, but this tested profile is
substantially larger, adds a Node/npm runtime and SAPI maintenance, and has not
demonstrated a performance or clean-machine prerequisite advantage. Keep the
assembled ZIP private and issue #21 open.

## Frozen reference and local use

The owner asked to retain this working option for later inspection. No runtime
updates, ongoing testing or maintenance are scheduled. This documentation update
does not change the prototype, reopen its development or select it as the normal
Pico Local distribution.

| Frozen item | Identity |
| --- | --- |
| Recipe/code | [`ad46905dcc5413ceb8245039d0ef136df99ad1f9`](https://github.com/komete4/Pico/commit/ad46905dcc5413ceb8245039d0ef136df99ad1f9) |
| Recorded measurements | [`e483cbca35c084337a08e9a97cbd68145c8bb2e9`](https://github.com/komete4/Pico/commit/e483cbca35c084337a08e9a97cbd68145c8bb2e9) |
| Private ZIP | `pico-local-wasm-INTERNAL-windows-x64.zip`, 206,203,180 bytes |
| ZIP SHA-256 | `07dfa3c9af3c05c0ee25471f570174de81d6deadcf61ec1f7d8542230399af84` |
| `SHA256SUMS` file SHA-256 | `e24023df9401c80ebd92cbf87c86c92be17eea2eb4b5d383a4233afeb98faf35` |

On 2026-12-02, the private ZIP, checksums file and all 1,013 payload hashes were
rechecked against the frozen manifest. They are unchanged. The source branch
and evidence can be linked publicly; the assembled ZIP is not uploaded.

For an owner's existing private copy: extract into a new writable folder,
double-click **Iniciar Pico.cmd** / **Start Pico.cmd**, and open
**http://127.0.0.1:8151/**. Edit **`web/content/index.md`** with a normal editor,
save and refresh; press Enter in the console to stop. The frozen
[recipe](https://github.com/komete4/Pico/blob/ad46905dcc5413ceb8245039d0ef136df99ad1f9/experiments/pico-local-wasm/README.md)
and [evidence](https://github.com/komete4/Pico/tree/e483cbca35c084337a08e9a97cbd68145c8bb2e9/docs/revival/metrics/pico-local-wasm)
remain available. Eighteen HTTP checks passed on the prepared Windows machine;
clean Windows, CRT independence, literal Explorer/GUI and fully disconnected
operation remain unverified.

## What was tested

Both variants use the published native **0.1.0-beta.1** package from `1c9f353`
(SHA-256 `d7b859648a19dc108c164652e0559ae23f7468f5bb223bb1d54b7a75d726f811`),
the same fixture content and configuration, and the same loopback URL in
sequential runs. The core, native theme, plugins and seven libraries are kept.
Only the fixture content and initial local `base_url` are prepared for testing.

The WebAssembly profile pins `@php-wasm/node` / `@php-wasm/universal` **3.1.67**,
Node **24.19.0 x64 ABI137** and npm **11.17.0**. Its observed PHP is **8.4.28**,
with DOM and mbstring available. The supported loader option
`emscriptenOptions.processId = process.pid` was needed; no runtime binary was
changed. `NODEFS` mounts the normal Windows web folder at `/site`; there is no
content import, browser filesystem or synchronization layer.

The minimal Node HTTP adapter binds **127.0.0.1**. It serializes requests through
one PHP instance, protects private paths/extensions, checks canonical asset
paths and disables OPcache in the preview runtime. The CMD launcher uses the
bundled Node, clears inherited Node injection options and requests browser
opening only after HTTP 200. Enter/Ctrl+C stops its own process; shutdown closes
browser keep-alive connections. It is a development preview, not a production
server or a certified sandbox.

Evidence: [capabilities](metrics/pico-local-wasm/probe.json),
[same-fixture comparison](metrics/pico-local-wasm/comparison.json),
[exact assembled-kit checks](metrics/pico-local-wasm/kit.json),
[executor provenance/imports](metrics/pico-local-wasm/executor.json), and
[final private candidate identity, sizes and hashes](metrics/pico-local-wasm/candidate.json).
The recipe and commands live in the experiment directory; these records identify
which ZIP was actually exercised. Earlier frozen packages remain unchanged.

## Comparison with PR #41

These are current-host observations on prepared Windows 11 x64, not a beginner
session or clean-machine acceptance. Timing is process launch to first HTTP 200;
one initial/restart pair per variant, with uncontrolled caches. Human time until
the browser visibly renders and comparable first-download/install time are
**pending**.

| Criterion | WebAssembly profile tested | Official PHP download profile, PR #41 |
| --- | --- | --- |
| First use | Proposed: extract, double-click Start Pico. Exact CMD invocation tested with pipes; Explorer/SmartScreen workflow pending. | Extract, Get PHP, then Start Pico. Requires compatible x64 Microsoft CRT already installed; official prerequisite installation may need administrator help. |
| Subsequent use | Start Pico; edit/save Markdown and refresh. No npm or PHP preparation for the user. | Start Pico; edit/save Markdown and refresh. No repeated PHP download required. |
| Downloads | Private ZIP **206,203,180 B**, containing Node and the locked npm tree. The maintainer downloads official Node and npm inputs before assembly. | Candidate ZIP **569,843 B**, then official PHP **35,384,096 B** on first setup; a missing CRT is a separate official download/installation. |
| Disk footprint | Assembled kit: **582,881,391 B / 1,014 files**. Installed npm inputs: **29 packages, 624 files, 488,061,891 B**; Node executable adds **92,825,416 B**. | Reference after the same fixtures: **51,230,387 B** with the PHP download cache; **15,846,291 B** without it. Existing system CRT is outside this count. |
| Initial / restart HTTP 200 | **0.5579 / 0.5539 s**, one observation each. | **0.5746 / 0.5510 s**, one observation each. |
| External editing and persistence | Passed: Markdown changes appear on refresh, including creation/nesting, accents and an image; edits survive restart. | Same checks passed against the same web fixture. |
| Routes and private files | **18 HTTP checks passed**: home/nested content, query/direct 404, private-file protection and loopback. | Same 18 checks passed; response hashes match **18/18**. |
| No Internet after preparation | No download is needed by the tested start path; proxy-trap run passed. Full network-disconnected-machine test **pending**. | Reuse without the cached download passed previously. Full network-disconnected-machine test **pending**. |
| PHP compatibility | PHP **8.4.28**, DOM/mbstring, 64-bit integers; SAPI `wasm`, OS family `Unknown`. The tested Pico paths pass; arbitrary PHP extensions/plugins are not certified. | PHP **8.4.28** native Windows CLI, DOM/mbstring, 64-bit integers. Existing PHP behavior and platform support remain the closer reference. |
| Maintenance | Node security updates, ABI-specific optional addon, npm lock/provenance, WASM loader/SAPI/extension behavior and PHP updates. No custom compilation was required. | Pinned official PHP, launcher and system CRT prerequisite; existing Microsoft/LGPL publication questions remain in the runtime review. |

The full npm installation was deliberately retained. An official single-version
`node-8-4` route exists, but its different integration tradeoffs and a smaller
assembled kit were **not tested**. Node alone is **92,825,416 B**; the three
selected native PHP executable/DLL files total **13,335,040 B**, before notices.
No size advantage is established by this spike. The kit omits npm's generated
installation metadata file, while retaining every runtime package and notice.

Two builds from clean recipe `ad46905` produced identical ZIP, manifest and
checksums. The exact ZIP then passed the CMD/edit/restart/occupied-port checks;
the following receipt commit changes only this report and measured evidence.
The kit checks also verify that the launcher discards inherited `NODE_OPTIONS`
and `NODE_PATH`. Normal Enter shutdown and error exits
were tested; no claim is made for every console-close or crash scenario.

## Executor, licensing and limits

### Final bounded redistribution follow-up

The [external notice companion](pico-local-wasm-notices/README.md) now preserves
the eight PHP core license texts, PHP acknowledgement, the missing entities MIT
notice and two PHP 8.4.28 LGPL license texts, with primary URLs and hashes.
Its read-only inventory identifies **16 core WASM binaries plus 42 extension
side modules** in the unchanged ZIP. These additions close some notice-recovery
work, but do not establish the complete corresponding-source/build/relink and
notice route for the shipped matrix. One concrete gap is the exact Xdebug
checkouts: upstream's pinned recipe selects moving branches before patching.
No SDK or runtime build was added to resolve it. **The frozen ZIP remains
private; the external companion is partial and is not publication approval.**

The official Node ZIP was checked against its exact release `SHASUMS256.txt`
over HTTPS **before extraction**. Direct and delayed PE import inspection of
that `node.exe` and the selected Windows x64 ABI137 `fs-ext-extra-prebuilt` addon
found no external VCRUNTIME/MSVCP import. This does not resolve arbitrary
dynamic loads or transitive OS dependencies. **No clean Windows VM without the
Visual C++ redistributable was available; independence remains unverified.**

A direct inspection of the exact frozen ZIP found the following. This is a
bounded redistribution review, not a legal approval or a finding that official
PHP-WASM cannot be redistributed.

| Component | Included evidence and remaining requirement |
| --- | --- |
| Pico and seven native libraries | Their original MIT/BSD notices are retained. The wrapper does not change Pico's license or authorship. |
| Node 24.19.0 | The official aggregate `runtime/LICENSE` is retained; the Node executable matches the official archive. Its notices do not license the separate PHP-WASM components. |
| Playground 3.1.67 | GPL license texts and package identities are present. A complete corresponding-source/build delivery route for the shipped binary matrix has not been established. A package version or repository URL alone is not that evidence; choose and document a compliant source-delivery route under the applicable GPL terms before distribution. |
| PHP-WASM and incorporated libraries | The ZIP has eight PHP-version packages, not just the tested 8.4.28. No PHP-3.01 license/required acknowledgement or LGPL license text was found among the ZIP's non-binary files. Corresponding sources, notices and a usable modified-library relink route have not been assembled/checked for the exact shipped builds. |
| `@nodable/entities` 3.1.0 | Its files say MIT but omit the full notice. The matching upstream commit has an MIT license with copyright; that notice is absent from the frozen ZIP. |

Concrete prerequisites for a future distribution are to map **all shipped
versions and extension artifacts**, retain the applicable PHP and third-party
copyright/license notices, and establish the corresponding-source/build and
LGPL relink route where required. For the tested PHP 8.4.28, libmbfl and
libbcmath carry LGPL 2.1; the pinned upstream WASM recipe builds libiconv **1.17**
statically. Do not substitute the Windows PHP distribution's source/SBOM as
proof for these different WASM binaries. LGPL 2.1 permits an adequate source
and/or object route; this review does not infer a universal object-file or
byte-identical rebuild requirement.

The maintainer or license holder must establish that specific source/notices
route; unresolved scope or combination questions need qualified advice. No
terms were accepted and no rights were inferred from npm metadata or a
successful launch. These gaps are sufficient to keep the ZIP **private**.
Adding missing material would require a separately identified distribution;
the frozen archive is not silently repaired or republished.

Primary terms checked against the exact upstream identities:
[Playground GPL, including source delivery](https://github.com/WordPress/wordpress-playground/blob/c9ea18c3a1dc55bff58190cd885e61589fb76fcd/LICENSE),
[PHP 8.4.28 license](https://github.com/php/php-src/blob/php-8.4.28/LICENSE),
[libmbfl license](https://github.com/php/php-src/blob/php-8.4.28/ext/mbstring/libmbfl/LICENSE),
[libbcmath license](https://github.com/php/php-src/blob/php-8.4.28/ext/bcmath/libbcmath/LICENSE),
[WASM libiconv recipe](https://github.com/WordPress/wordpress-playground/blob/c9ea18c3a1dc55bff58190cd885e61589fb76fcd/packages/php-wasm/compile/libiconv/Dockerfile),
[matching entities notice](https://github.com/nodable/val-parsers/blob/ac48e7ea591da372be023a481875c747535812b3/LICENSE).

Primary references: [Node loader and host mounts](https://developer.wordpress.org/playground/developers/local-development/php-wasm-node/),
[package layers and single-version tradeoffs](https://developer.wordpress.org/playground/developers/architecture/php-wasm-packages/),
[exact Playground source/license](https://github.com/WordPress/wordpress-playground/tree/c9ea18c3a1dc55bff58190cd885e61589fb76fcd),
[PHP build recipe](https://github.com/WordPress/wordpress-playground/blob/c9ea18c3a1dc55bff58190cd885e61589fb76fcd/packages/php-wasm/compile/php/Dockerfile),
[Node 24.19 build settings](https://github.com/nodejs/node/blob/v24.19.0/common.gypi),
[Node notices](https://github.com/nodejs/node/blob/v24.19.0/LICENSE).

The exact kit test invokes its CMD through `cmd.exe`, verifies readiness before
the browser-launch request, checks edit/restart and port-conflict behavior, and
records its own process identity. It does not establish literal double-click,
browser rendering, a novice's editing experience, security prompts or a fully
disconnected machine. No public-site, release or upstream change is part of
this experiment. A future revisit would need a specific clean-Windows test and
a demonstrated benefit that justifies the additional runtime; neither is an
automatic continuation of this spike.
