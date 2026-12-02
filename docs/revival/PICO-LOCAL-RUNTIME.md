# Pico Local: pinned Windows runtime and redistribution status

Follow-up review **2026-12-02** for [#21](https://github.com/komete4/Pico/issues/21),
after prototype PR #40. This records the frozen internal recipe `2923215` and
the proposed official-download alternative separately. It does not clear the
internal ZIP for publication. Functional Windows tests, source availability,
redistribution entitlement and clean-machine validation are separate checks.

## Runtime inputs

Use the unmodified official **PHP 8.4.28 NTS, VS17, x64** files. NTS is the
CLI profile; there is no Apache module in Pico Local. The PHP download page
and release metadata still identify this exact archive and checksum on the
review date. Do not silently substitute the newest PHP or a third-party build.

| Input | SHA-256 |
| --- | --- |
| [Windows PHP ZIP](https://downloads.php.net/~windows/releases/php-8.4.28-nts-Win32-vs17-x64.zip) | `c1f9280588b7b6ad7b518969022f0b0175f106fab9d0639ad0e4ce7cd47ac1ed` |
| [Official SPDX SBOM](https://downloads.php.net/~windows/releases/php-8.4.28-nts-Win32-vs17-x64.zip.spdx.json) | `45807f23f6fa5f4f6d60d9f689e3dfee62928fb51f783a3f64593641758936b6` |
| [Official CycloneDX SBOM](https://downloads.php.net/~windows/releases/php-8.4.28-nts-Win32-vs17-x64.zip.cdx.json) | `8df62ab68207cd6133ccfaf4ab22924686465e1db71cb2d231bcc4cc9699b58c` |
| [Matching PHP source ZIP](https://downloads.php.net/~windows/releases/php-8.4.28-src.zip) | `e149005f3799e38e2d736fa2e2a87a66610bcbda5b25a29c0bb54ddf4a700b27` |
| [libiconv source at the official SBOM's winlibs commit](https://codeload.github.com/winlibs/libiconv/tar.gz/8f55a0aa6532f30f947261d90e72b200f350a5df) | `3d2aa028550a104ba513aa4b9e23f59994445cf31089de9a43eb2f791fb00230` |

The PHP ZIP/source checksums have an independent anchor in the
[official release metadata](https://downloads.php.net/~windows/releases/releases.json).
The SBOM/source-fork hashes above were measured from their HTTPS downloads;
libiconv's commit `8f55a0aa6532f30f947261d90e72b200f350a5df` is recorded in
the PHP SBOM. The earlier downloaded files were reused and their hashes must
be checked by the builder before use.

The selected binary set from that ZIP is:

| Member | Bytes | SHA-256 |
| --- | ---: | --- |
| `php.exe` | 183,808 | `d6be04fdd19d9c07ae6fbdbb221c78c65dee6e1508cb3bb3572cc48598e2483c` |
| `php8.dll` | 11,528,704 | `55a2383e420109ffb14ba474f0a01d91a1459d749458d2055f630803bcc04cc1` |
| `ext/php_mbstring.dll` | 1,622,528 | `cc9cc6f41eb9f516d0684157fe3883a1ce8b8a16b959ef543b5b49dfe186113f` |

The launcher must verify PHP's version/architecture and DOM/mbstring at
startup. The Windows build has DOM in the core DLL and enables mbstring using
its matching extension. Do not copy debug files, CGI/SAPI executables or
unneeded extension DLLs into the selected runtime. A successful current-host
launch does not prove that the DLL set is sufficient on a clean Windows image.

A read-only check on WIN11-WORK verified the selected `php.exe` hash above
and ran it with `-n` (no INI): PHP 8.4.28/x64 reported DOM, bcmath and iconv
loaded, and mbstring not loaded. This confirms those built-in modules for
this selection, without claiming a clean-host test or a complete link map.

The SBOM describes the **whole upstream archive**, including optional DLLs not
shipped here. It is not a precise SBOM for this three-file selection. Retain the
upstream SBOM with its scope, and use the kit manifest for the actual files.
Disabling a built-in extension does not remove its compiled code or notices.

## PHP and third-party notices

The exact archive's `license.txt` is PHP **3.01**, 3,272 bytes, SHA-256
`098bdc5b9808fc16bef4b7154e876ac08ca249549727cde3b3f3f3b431e27cca`.
Its [matching source license](https://github.com/php/php-src/blob/php-8.4.28/LICENSE) permits binary
redistribution subject to its conditions. Keep the unmodified `license.txt`
and the required acknowledgment:

> This product includes PHP software, freely available from
> <http://www.php.net/software/>.

PHP's [current license policy](https://www.php.net/license/) also permits users
to choose a later PHP license for earlier versions via section 5. This recipe
retains the exact 3.01 bytes rather than silently relicensing them; a newer PHP
license does not relicense its incorporated LGPL libraries. The current website
is not an independent hash of the license member in our frozen runtime ZIP.

Preserve the native Pico package's original MIT license, authorship, seven
library notices and provenance. The local launcher is a separate wrapper;
it does not relicense PHP or Pico's dependencies.

The selected DLLs incorporate code beyond the extensions Pico calls. Relevant
components identified in the matching PHP source/official SBOM include:

| Component | Recorded version/license | Notice or source location |
| --- | --- | --- |
| PHP, Zend Engine, TSRM | PHP-3.01; source notices also apply | `license.txt`, source `LICENSE`, `Zend/LICENSE`, `TSRM/LICENSE` |
| Boost.Context assembly | BSL-1.0 | source `Zend/asm/LICENSE` |
| Lexbor in DOM | Apache-2.0 | source `ext/dom/lexbor/LICENSE` and `NOTICE` |
| libxml2 | 2.11.9-8, MIT | `readme-redist-bins.txt`; exact fork revision in SBOM |
| libmbfl | 1.3.2, LGPL-2.1-only | source `ext/mbstring/libmbfl/LICENSE` and complete source subtree |
| libbcmath | 0.2, LGPL-2.1-only | source `ext/bcmath/libbcmath/LICENSE` and complete source subtree |
| libiconv | 1.19, LGPL-2.1-or-later | SBOM winlibs source above, `COPYING.LIB` and `libcharset/COPYING.LIB` |
| Oniguruma | 6.9.10, BSD-2-Clause | `readme-redist-bins.txt`; exact fork revision in SBOM |
| timelib | 2022.17, MIT | source `ext/date/lib/LICENSE.rst` |
| libavifinfo | BSD-2-Clause | source `ext/standard/libavifinfo/LICENSE` |
| PCRE2, crypt, random, scanf, strings, hash and other core portions | Multiple permissive notices | full `readme-redist-bins.txt`, matching PHP source and SBOM |

The builder must keep the **full** upstream `readme-redist-bins.txt`,
`license.txt`, `README.md` and `snapshot.txt`, not just the short table above.
That notice index refers to source-tree licenses; include those referenced
files too, including the files listed in this table and the notices embedded in
libmbfl's source/data headers. Preserve their bytes and record their hashes.
Retaining additional upstream notices is preferable to incorrectly claiming that the aggregate SBOM
proves which static code is absent.

## LGPL source and relinking gate

The selected files still contain LGPL code. This review uses the actual
[LGPL 2.1 text shipped with libmbfl](https://github.com/php/php-src/blob/php-8.4.28/ext/mbstring/libmbfl/LICENSE),
also retained for libbcmath and libiconv. Sections 5/6 concern PHP combined with
those libraries; they do not automatically relicense the separate Pico files.
Section 6(a) permits the work using the library in **source and/or object form**,
with complete corresponding library sources/changes and material enabling a
modified library to be relinked into the executable. It also requires notices,
the license and terms permitting own-use modification and reverse engineering
for debugging it. The source definition includes compilation/installation
scripts. Section 6(b) is a different route requiring a genuinely replaceable
shared library. A `.dll` filename alone does not establish that route.

There is **no universal requirement to ship `.obj` files**, nor an explicit
byte-identical rebuild requirement. An adequate all-source route can satisfy
6(a). Demonstrating a usable rebuild/relink is our evidence of its adequacy,
not an extra license condition or a requirement that every user compile PHP.
The [FSF's static/dynamic linking FAQ](https://www.gnu.org/licenses/gpl-faq.html#LGPLStaticVsDynamic)
likewise identifies the ability to modify and relink as the relevant purpose.

The exact-source check on 2026-12-02 established:

| Component | Evidence for the selected binary/source route |
| --- | --- |
| libbcmath 0.2 | PHP `-n` loads bcmath. [Pinned `config.w32`](https://github.com/php/php-src/blob/php-8.4.28/ext/bcmath/config.w32) adds bundled libbcmath C files to the extension; source and build script are in the retained PHP source ZIP. |
| libmbfl 1.3.2 | [Pinned mbstring `config.w32`](https://github.com/php/php-src/blob/php-8.4.28/ext/mbstring/config.w32) compiles its bundled sources into mbstring. The selected `php_mbstring.dll` has no separate libmbfl import. Complete subtree and Windows configuration are retained. |
| libiconv 1.19 | PHP `-n` loads iconv; the selected import table has no libiconv DLL. [Pinned iconv configuration](https://github.com/php/php-src/blob/php-8.4.28/ext/iconv/config.w32) searches static libraries first. The SBOM identifies winlibs commit `8f55a0aa6532f30f947261d90e72b200f350a5df`; its retained archive includes `source/COPYING.LIB`, `source/libcharset/COPYING.LIB`, source and [MSVC17 build projects/script](https://github.com/winlibs/libiconv/blob/8f55a0aa6532f30f947261d90e72b200f350a5df/MSVC17/vs17.bat). |

The aggregate SBOM records bundled-source digests for libbcmath
`606f11cff8cfed448f244feb8e098e935ceee38a61f5a45a75c98d5b0a51d65e`
and libmbfl `1a78df3219f29715268be763fb60e5042cf1a70c8dbe7a1b7c5838578ec96131`.
These are upstream's declared subtree digests, not new independent
recalculations. The source-archive SHA-256 values above were independently
checked. The SBOM's license labels are an inventory; original per-file notices
remain authoritative and are preserved.

The frozen ZIP already contains both source archives and the notices. The
remaining gap is **not merely finding those sources**: no complete, checked
Windows build/relink procedure and dependency-input set accompanies the
selected official binaries. PHP's
[official build guide](https://wiki.php.net/internals/windows/stepbystepbuild_sdk_2)
requires a compiler/SDK, PHP SDK and third-party headers/libraries. Generic PHP
build scripts are present, but not a configured `config.nice`/generated
Makefile, a pinned SDK/dependency snapshot, a link map or application objects.
The iconv project fixes toolset `v143` and Windows SDK `10.0.20348.0`; those
project settings alone do not provide the rest of the PHP build environment.

For example, the same SBOM identifies libxml2 `2.11.9-8` at winlibs
`c8797dc3b7964fabdb94d0b3176afb461afbd40b` and Oniguruma `6.9.10` at
`fceeeffdb609661ffaea9be4075c6ff4d6696611`; DOM and mbstring depend on those
respectively. Their build inputs have not been assembled/tested here. These
examples are not a claim that every optional library in the aggregate SBOM
belongs to our three-file selection, or that a historical compiler version,
link map and objects are each independently mandatory.

A maintainer could close this technically by supplying and checking the
complete source/build-input route, including a modified-library relink, or
an adequate object/relink route. We did neither in this bounded follow-up and
did not install a compiler. Before distributing the combined binary, the owner
must establish the chosen route's completeness and rights; if disputed,
obtain advice on **whether these precise materials satisfy LGPL 2.1 6(a)**.
This is a specific evidence gap, not a finding that LGPL forbids redistribution
of official PHP. Do not replace it with an unreviewed three-year written offer.

## Microsoft runtime gate

The selected PHP files import `VCRUNTIME140.dll` and Windows/UCRT components.
Windows 10 and later include UCRT as an OS component; this does not establish
that the separate Visual C++ runtime DLL is present. See
[Microsoft's UCRT deployment reference](https://learn.microsoft.com/en-us/cpp/windows/universal-crt-deployment?view=msvc-170).

Microsoft's [Visual C++ redistribution reference](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files?view=msvc-170)
restricts redistribution of its package and individual binaries to licensed
Visual Studio users. App-local placement is technically supported; it does
not remove that entitlement condition. The standard redistributable installer
requires elevation and is unsuitable for the requested no-administrator flow.
The [2022 REDIST list](https://learn.microsoft.com/en-us/visualstudio/releases/2022/redistribution)
is a file list under applicable license terms, not an independent license grant.

The [standalone C Runtime terms](https://visualstudio.microsoft.com/license-terms/vs2022-cruntime/)
grant installation/use rights; they do not establish this project's right to
redistribute the DLL. The owner's Visual Studio redistribution entitlement has
**not** been established. Visual Studio Code is not such evidence.
[Visual Studio Community's terms](https://visualstudio.microsoft.com/license-terms/vs2022-ga-community/)
include a conditional REDIST grant. Community may provide a no-cost option if
the owner's use qualifies, but we have not established an applicable license,
accepted its terms or checked all its distribution conditions. Do not infer a
need to buy Visual Studio, or require it of people running Pico Local.

The exact unresolved decision for a self-contained ZIP is: identify the
licensed distributor and applicable Visual Studio edition/license, then confirm
that the app-local CRT distribution and recipient terms satisfy that license.
The applicable license holder or adviser must resolve any uncertainty;
downloading Microsoft's installer or extracting its CAB is not a substitute.

Primary Microsoft license documents retrieved over HTTPS on 2026-12-02:

| Document | Bytes | SHA-256 |
| --- | ---: | --- |
| VS 2022 C Runtime terms DOCX | 39,644 | `f1e3d56ceb2ad68aae0711b910375009e651ac5530fa0760f0dea6e81e54fae1` |
| VS 2022 Community terms DOCX | 62,859 | `41a207b10c8ab91d0d2f10a854715f73dca54509581692d2fe179aa3ffcb8540` |

Earlier internal research retained this exact Microsoft input, without running
its installer:

| Input | Recorded value |
| --- | --- |
| Runtime release | Visual C++ 14.44.35211.0, x64, VS17 |
| Official entry point | `https://aka.ms/vs/17/release/vc_redist.x64.exe` |
| Installer SHA-256 | `cc0ff0eb1dc3f5188ae6300faef32bf5beeba4bdd6e8e445a9184072096b713b` |
| Selected app-local candidate | `vcruntime140.dll`, 124,544 bytes |
| DLL SHA-256 | `d5e4d9a3e835fa679450145d6a7d94e36573a509317111904d9b3712c30d9066` |

Do not treat the mutable `aka.ms` link as a frozen artifact: verify the exact
input hash. The Microsoft candidate is **not approved for redistribution**.
Do not copy arbitrary DLLs from `System32`, bundle an installer silently, or
claim an existing machine's successful run proves that a clean machine has
the dependency. A prototype that uses the machine's installed runtime must
record that host dependency explicitly.

## Complete format: checked materials and publication conditions

The frozen complete candidate from recipe `37cf2490bde3e2121ac76ef3f793b9498d24e4f0`
was inspected without extracting or running its binaries. Its ZIP is
41,002,144 bytes, SHA-256
`04d16f84f939aa8918c91e0b77d463239b070e9ece345ad7f3030141f468f457`.
The [recorded manifest](metrics/pico-local-native-candidates/complete/manifest.json)
and [checksums](metrics/pico-local-native-candidates/complete/SHA256SUMS)
identify the exact files. This index is repository-side evidence: it does not
replace `licenses/RUNTIME.md` inside that frozen ZIP or change its checksum.

Paths below are relative to the extracted `Pico Local` folder. Each listed
outer file was read from the exact ZIP and checked against its manifest.

| Material already supplied | Where to inspect it |
| --- | --- |
| Original PHP notices and acknowledgment | `licenses/php/license.txt`, `readme-redist-bins.txt`, `README.md`, `snapshot.txt`; wrapper acknowledgment in `licenses/README.txt`. The full notice index is retained, including references to optional upstream components. |
| Nine separately accessible source notices | `licenses/php/source-notices/`: TSRM, Zend, Boost.Context assembly, Lexbor license/NOTICE, libbcmath, libmbfl, timelib and libavifinfo. These are a convenience subset, not the complete source notice set. |
| Matching complete PHP source | `sources/php-8.4.28-src.zip`, hash `e149005f3799e38e2d736fa2e2a87a66610bcbda5b25a29c0bb54ddf4a700b27`. It contains the complete libbcmath/libmbfl subtrees, their licenses and per-file notices, plus `ext/bcmath/config.w32`, `ext/mbstring/config.w32` and `ext/iconv/config.w32`. |
| Matching libiconv fork source | `sources/libiconv-8f55a0aa6532f30f947261d90e72b200f350a5df.tar.gz`, hash `3d2aa028550a104ba513aa4b9e23f59994445cf31089de9a43eb2f791fb00230`. Inside its named root are `source/COPYING.LIB`, `source/libcharset/COPYING.LIB` and `MSVC17/vs17.bat`/projects. |
| Upstream inventory with its original scope | `licenses/php/full-upstream-runtime.spdx.json`, hash `45807f23f6fa5f4f6d60d9f689e3dfee62928fb51f783a3f64593641758936b6`. This inventories the full upstream archive, not just the selected files. |
| Unchanged Microsoft end-user terms | `licenses/microsoft/Visual-C-Runtime-2015-2022-license.rtf`, 9,235 bytes, hash `8099dc3cf9502c335da829e5c755948a12e3e6de490eb492a99deb673d883d8b`. Retaining this document does not establish a distributor's license. |

This closes the **location and integrity check of these existing materials**.
It does not establish that the dependency/build inputs are complete or that a
modified LGPL library can be relinked. The remaining release conditions for
the complete format are all required:

1. **CRT redistribution: pending.** Identify the licensed distributor and
   applicable Visual Studio terms; establish the right to supply this
   unmodified DLL and the required recipient terms. Microsoft still makes
   redistribution conditional on a valid license; file hashes and the runtime
   end-user EULA cannot provide that entitlement.
2. **LGPL route: pending.** Establish that these precise materials, supplemented
   where necessary, satisfy [LGPL 2.1 section 6(a)](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.en.html)
   or another adequate route. An all-source route is possible; neither object
   files nor a byte-identical rebuild are universally required. No checked
   complete build/relink route has been demonstrated here.
3. **First start offline on clean Windows 11: passed on 2026-12-02.** The exact
   complete ZIP above passed on a new Windows 11 Enterprise Evaluation x64
   26H2 VM, build 26300.9457, using the standard `pico` account. Neither x64 nor
   x86 system VCRUNTIME140 was present, and the VM's NIC was disconnected
   before its first launch. Explorer extraction, double-click/browser opening,
   Notepad save, refresh, close/reopen persistence, app-local CRT, loopback and
   private/404 routes were verified. [Evidence and limitations](metrics/pico-local-clean-win11-20261202/result.json).
   This passes that functional condition for one image, not conditions 1 or 2.

The complete format remains private until all those conditions are evidenced.
No compiler, installer or license-acceptance step was run for this materials
inspection. Removing the app-local CRT would remove that binary from our
redistribution, but would create a system-CRT prerequisite and would not resolve
PHP's incorporated LGPL obligations or prove a self-contained first start.

### Concrete LGPL reconstruction materials still missing

The exact DLL's original configuration command has now been recovered:

```text
cscript /nologo /e:jscript configure.js "--enable-snapshot-build" "--enable-debug-pack" "--disable-zts" "--enable-object-out-dir=../obj/" "--enable-com-dotnet=shared" "--without-analyzer" "--with-pgo"
```

The frozen package already includes PHP's complete libmbfl/libbcmath sources
and the matching libiconv fork. Its Windows configurations also need libxml2,
Oniguruma and zlib static libraries/headers. The following official SDK archives
were inspected over HTTPS on 2026-12-02; these are measured download hashes,
not a claim that upstream used these archive bytes for its historical build.

| Official dependency archive | Bytes | SHA-256 |
| --- | ---: | --- |
| [libiconv-1.19-vs17-x64.zip](https://downloads.php.net/~windows/php-sdk/deps/vs17/x64/libiconv-1.19-vs17-x64.zip) | 1,881,623 | `4fd0048d0985c6f32ff933187c360571b0380cb20690ae501ce233fb376360d1` |
| [libxml2-2.11.9-8-vs17-x64.zip](https://downloads.php.net/~windows/php-sdk/deps/vs17/x64/libxml2-2.11.9-8-vs17-x64.zip) | 7,430,777 | `be1f55cb950b19400caa33b95fb8463fde4d5da4602d2eb53c6bae4c4530a1e2` |
| [libonig-6.9.10-vs17-x64.zip](https://downloads.php.net/~windows/php-sdk/deps/vs17/x64/libonig-6.9.10-vs17-x64.zip) | 661,832 | `a2c85df53bd6977f4ec5ba62094695d2b419c6b9d37db8f43d91e14d7ef968b9` |
| [zlib-1.4-vs17-x64.zip](https://downloads.php.net/~windows/php-sdk/deps/vs17/x64/zlib-1.4-vs17-x64.zip) | 215,116 | `60020bf729ad6a2a8674d83120ffda3fb82e42aa78f8576b730a829ea215f5cb` |

These are **not added to the frozen ZIP**. The remaining technical work is to
pin the needed SDK/build scripts, provide these dependency inputs and notices
(or the corresponding complete sources/recipes), and establish usable steps
to rebuild PHP/mbstring with a modified LGPL component. No such relink has been
performed. LGPL 2.1 section 6(a) permits source and/or object form; neither a
universal object-file requirement nor an identical binary hash is asserted.
PGO may be disabled for a functional reconstruction. See the upstream Windows
configurations for [libxml](https://github.com/php/php-src/blob/php-8.4.28/ext/libxml/config.w32),
[mbstring](https://github.com/php/php-src/blob/php-8.4.28/ext/mbstring/config.w32)
and [zlib](https://github.com/php/php-src/blob/php-8.4.28/ext/zlib/config.w32).

For the separate CRT gate, the owner must identify the licensed distributor
and applicable entitlement/recipient terms. Visual Studio Community may be
free for eligible individual/OSS use; this is **not a requirement to buy**
Visual Studio. No qualifying accepted license has been evidenced here. A
successful clean test and an app-local DLL do not supply that license.

## Review outcome and maintenance

**Lightweight publication authorized separately:** the owner has expressly
accepted an experimental public ZIP containing only Pico/permissive libraries
and MIT launcher source, with PHP downloaded directly by the user. Absence of a
clean Windows VM does not block that authorized experiment; the release must
state it as unverified, together with actual disconnected operation. This
does not clear distribution of either the complete PHP/CRT ZIP or WASM ZIP.
The earlier evidence gates below describe those profiles and historical review;
they do not transfer the CRT/LGPL binary redistribution gate to an unprepared
lightweight ZIP that contains neither binary set.

**Self-contained ZIP: publication pending.** Keep recipe `2923215` and its ZIP
private: neither the Microsoft redistribution entitlement nor completeness of
the LGPL source/relink route has been established. The owner-confirmed launch
on a second laptop is useful functional evidence, not redistribution clearance
or a clean Windows/prerequisite inventory. Clean-Windows validation is a
separate remaining check.

**Official-download alternative: a different, narrower profile.** A wrapper
that contains Pico/launcher files and downloads the pinned PHP ZIP directly
from PHP's official HTTPS origin onto the user's machine does not itself ship
those PHP or Microsoft binaries. This avoids our binary-redistribution route;
it is not a claim that the upstream files have no licenses. Retain the official
notices, verify the PHP checksum before extraction, and keep subsequent runs
offline once prepared. Mirroring or repacking that runtime for other users
would restore distributor obligations.

The alternative requires a compatible **officially installed x64 Visual C++
runtime**. UCRT supplied by Windows 11 alone does not meet that requirement.
If the runtime is absent, the user must obtain and accept Microsoft's official
installer; central installation can require administrator approval. No Visual
Studio, Composer, Git or Docker is required to run it. Do not advertise this
profile as an unconditional no-prerequisite/no-administrator portable kit.
Its download, launcher and clean-machine evidence must be reviewed separately
before it is labelled publicable; this document does not approve publication.

For each PHP/runtime change, a maintainer must verify the official hashes,
selected-file manifest, full notice set, SBOM/source revisions, supported
Windows x64 requirements and the launcher/security/persistence tests. Recheck
the Microsoft entitlement rather than inferring it from an old download.
App-local Microsoft DLLs also need maintainer-delivered security updates;
they do not automatically gain central runtime servicing. The normal user
does not need PHP, Composer, Git or Docker installed, but that product target
is not a substitute for clean-host validation.
