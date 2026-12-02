# Pico Local: pinned Windows runtime and redistribution status

Reviewed **2026-12-02** for [#21](https://github.com/komete4/Pico/issues/21).
This is the runtime record for an **internal review prototype**, not permission
to publish its ZIP. Functional Windows tests, source availability and a
redistribution entitlement are separate checks.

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

PHP's [license 3.01](https://www.php.net/license/3_01.txt) permits binary
redistribution subject to its conditions. Keep the unmodified `license.txt`
and the required acknowledgment:

> This product includes PHP software, freely available from
> <http://www.php.net/software/>.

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
files too, including the files listed in this table and the libmbfl generated
data notice. Preserve their bytes and record their hashes. Retaining additional
upstream notices is preferable to incorrectly claiming that the aggregate SBOM
proves which static code is absent.

## LGPL source and relinking gate

The minimal binary set still has LGPL components. The
[libmbfl license in the pinned PHP source](https://github.com/php/php-src/blob/php-8.4.28/ext/mbstring/libmbfl/LICENSE)
and the corresponding libbcmath/libiconv license texts describe source and
linking obligations. Merely putting license text or a generic upstream URL in
the ZIP is not evidence that these are satisfied.

For a future binary distribution, use a documented applicable compliance
route. The practical candidate is to provide the corresponding sources,
changes, build inputs/instructions and the material needed to rebuild/relink
the affected PHP binary/extension with a modified library. Do not forbid the
modifications/reverse engineering needed for that purpose. A suitable shared
library mechanism is another route only if it actually permits replacing the
library and satisfies the applicable license conditions.

The downloaded PHP source ZIP includes libbcmath and libmbfl. libiconv needs
the exact winlibs fork source identified by the SBOM. These inputs are
available and hash-pinned; **we have not demonstrated a corresponding
rebuild/relink for this official Windows binary**. Source retention therefore
does not close the public redistribution gate. Do not substitute a promise to
host sources indefinitely or a written source offer without accepting and
maintaining its actual obligations.

PHP's [official Windows build instructions](https://wiki.php.net/internals/windows/stepbystepbuild_sdk_2)
describe compiler, SDK and library inputs. A maintainer's source-compliance
workflow is separate from the end user's unzip-and-launch experience; end
users must not be required to build PHP to run Pico Local.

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
grant installation/use rights but do not grant the general sharing right this
public ZIP needs. The owner's Visual Studio redistribution entitlement has
**not** been established. Visual Studio Code is not such evidence. This review
does not accept an agreement, install Visual Studio or require it of Pico users.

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

## Review outcome and maintenance

The source PR and an internal prototype may be reviewed now. Public ZIP
publication remains deferred until the owner reviews both the Microsoft
entitlement and LGPL/relink evidence. Any missing clean-Windows validation
must be recorded separately and must not be inferred from current-host tests.
If either redistribution requirement remains unresolved, keep the prototype
internal; do not label it a generally redistributable portable release.

For each PHP/runtime change, a maintainer must verify the official hashes,
selected-file manifest, full notice set, SBOM/source revisions, supported
Windows x64 requirements and the launcher/security/persistence tests. Recheck
the Microsoft entitlement rather than inferring it from an old download.
App-local Microsoft DLLs also need maintainer-delivered security updates;
they do not automatically gain central runtime servicing. The normal user
does not need PHP, Composer, Git or Docker installed, but that product target
is not a substitute for clean-host validation.
