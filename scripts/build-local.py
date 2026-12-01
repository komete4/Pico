#!/usr/bin/env python3
"""Assemble a pinned, reproducible Windows x64 INTERNAL review prototype. MIT.

No downloader, installer, server, license acceptance or publication is invoked.
Runtime redistribution clearance remains incomplete; there is no public mode.
All input hashes are checked before reading archive members or creating output.
Maintainer requirements: Python 3.12+ and Git; neither is needed by the kit user.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import tempfile
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0-beta.1"
PHP_VERSION = "8.4.28"
NATIVE_COMMIT = "1c9f353265ce14dcf42542e1afa43c612c9d66a1"
ZIP_NAME = "pico-local-internal-0.1.0-beta.1-windows-x64.zip"
PREFIX = "Pico Local"
INPUTS = {
    "native": ("d7b859648a19dc108c164652e0559ae23f7468f5bb223bb1d54b7a75d726f811",
               "https://github.com/komete4/Pico/releases/download/revival-v0.1.0-beta.1/pico-revival-0.1.0-beta.1.zip"),
    "php_runtime": ("c1f9280588b7b6ad7b518969022f0b0175f106fab9d0639ad0e4ce7cd47ac1ed",
                    "https://downloads.php.net/~windows/releases/php-8.4.28-nts-Win32-vs17-x64.zip"),
    "crt_dll": ("d5e4d9a3e835fa679450145d6a7d94e36573a509317111904d9b3712c30d9066",
                "https://download.visualstudio.microsoft.com/download/pr/e9604e21-4b79-4096-a4b3-1b63d4b55b4d/CC0FF0EB1DC3F5188AE6300FAEF32BF5BEEBA4BDD6E8E445A9184072096B713B/VC_redist.x64.exe"),
    "crt_license": ("8099dc3cf9502c335da829e5c755948a12e3e6de490eb492a99deb673d883d8b",
                    "https://visualstudio.microsoft.com/license-terms/vs2022-cruntime/"),
    "php_source": ("e149005f3799e38e2d736fa2e2a87a66610bcbda5b25a29c0bb54ddf4a700b27",
                   "https://downloads.php.net/~windows/releases/php-8.4.28-src.zip"),
    "iconv_source": ("3d2aa028550a104ba513aa4b9e23f59994445cf31089de9a43eb2f791fb00230",
                     "https://codeload.github.com/winlibs/libiconv/tar.gz/8f55a0aa6532f30f947261d90e72b200f350a5df"),
    "php_sbom": ("45807f23f6fa5f4f6d60d9f689e3dfee62928fb51f783a3f64593641758936b6",
                 "https://downloads.php.net/~windows/releases/php-8.4.28-nts-Win32-vs17-x64.zip.spdx.json"),
}
PHP_BINARIES = ("php.exe", "php8.dll", "ext/php_mbstring.dll")
PHP_NOTICES = ("license.txt", "readme-redist-bins.txt", "README.md", "snapshot.txt")
SOURCE_NOTICES = (
    "TSRM/LICENSE", "Zend/LICENSE", "Zend/asm/LICENSE", "ext/dom/lexbor/LICENSE",
    "ext/dom/lexbor/NOTICE", "ext/bcmath/libbcmath/LICENSE", "ext/mbstring/libmbfl/LICENSE",
    "ext/date/lib/LICENSE.rst", "ext/standard/libavifinfo/LICENSE",
)
RECIPES = (
    "scripts/build-local.py", "scripts/preview.php", "distribution/local/Start-Pico.ps1",
    "distribution/local/Start Pico.cmd", "distribution/local/Iniciar Pico.cmd",
    "distribution/local/START.md", "distribution/local/LEEME.md",
    "docs/revival/PICO-LOCAL-RUNTIME.md",
)


def fail(message):
    raise SystemExit("Pico Local: " + message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def git(*arguments):
    return subprocess.check_output(["git", *arguments], cwd=ROOT, text=True).strip()


def verified_inputs(args):
    result, receipts = {}, {}
    for name, (expected, url) in INPUTS.items():
        path = Path(getattr(args, name))
        if not path.is_file() or path.is_symlink() or path.is_junction():
            fail("Input must be a regular file, not a link: " + str(path))
        data = path.read_bytes()
        actual = digest(data)
        if actual != expected:
            fail("SHA-256 mismatch for " + name + ": expected " + expected + ", got " + actual)
        # Keep the verified bytes, so a concurrent file change cannot replace a
        # checked input between checksum verification and archive selection.
        result[name] = data
        receipts[name] = {"url": url, "sha256": actual, "bytes": len(data)}
    receipts["crt_dll"]["archive_member"] = "attached-container/a12/vcruntime140.dll_amd64"
    receipts["crt_dll"]["parent_installer_sha256"] = "cc0ff0eb1dc3f5188ae6300faef32bf5beeba4bdd6e8e445a9184072096b713b"
    receipts["crt_dll"]["parent_installer_verification"] = "Historical provenance; this builder verifies the extracted DLL only."
    receipts["crt_license"]["archive_member"] = "UX container/u4 (English RTF, original bytes)"
    return result, receipts


def safe_zip(path, required_prefix=None):
    """Validate every entry before selecting files; no extractall or link writes."""
    archive = zipfile.ZipFile(io.BytesIO(path) if isinstance(path, bytes) else path)
    seen = set()
    try:
        for item in archive.infolist():
            name = PurePosixPath(item.filename)
            normalized = name.as_posix().casefold()
            mode = (item.external_attr >> 16) & 0xFFFF
            if (not name.parts or name.is_absolute() or ".." in name.parts
                    or any(char in item.filename for char in ("\\", ":", "\0"))
                    or normalized in seen or item.flag_bits & 1
                    or stat.S_IFMT(mode) not in (0, stat.S_IFREG, stat.S_IFDIR)
                    or (required_prefix is not None and name.parts[0] != required_prefix)):
                fail("Unsafe, duplicate or non-regular ZIP entry: " + item.filename)
            seen.add(normalized)
        return archive
    except BaseException:
        archive.close()
        raise


def member(archive, name):
    try:
        info = archive.getinfo(name)
        if info.is_dir():
            fail("Required file is a directory: " + name)
        return archive.read(info)
    except KeyError:
        fail("Required archive member missing: " + name)


def put(stage, relative, data):
    path = stage.joinpath(*PurePosixPath(relative).parts)
    if path.exists():
        fail("Duplicate kit output: " + relative)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def source_bytes(name, commit, dirty):
    if dirty:
        path = ROOT / name
        if not path.is_file() or path.is_symlink() or path.is_junction():
            fail("Recipe source missing or not a regular file: " + name)
        data = path.read_bytes()
    else:
        data = subprocess.check_output(["git", "show", commit + ":" + name], cwd=ROOT)
    # Maintained source text is canonical UTF-8/LF, independently of checkout CRLF.
    return data.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")


def zip_tree(stage, destination, epoch):
    timestamp = time.gmtime(max(epoch, 315532800))[:6]
    if timestamp[0] > 2107:
        fail("SOURCE_DATE_EPOCH is outside the ZIP timestamp range")
    paths = [stage] + sorted(stage.rglob("*"), key=lambda path: path.relative_to(stage).as_posix())
    with zipfile.ZipFile(destination, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in paths:
            if path.is_symlink() or path.is_junction():
                fail("Links are not kit inputs")
            relative = path.relative_to(stage).as_posix()
            name = PREFIX + ("/" + relative if relative != "." else "")
            info = zipfile.ZipInfo(name + ("/" if path.is_dir() else ""), timestamp)
            info.create_system = 3
            info.external_attr = (0o40755 if path.is_dir() else 0o100644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, b"" if path.is_dir() else path.read_bytes(), compresslevel=9)


def build(args):
    if not args.internal_prototype:
        fail("--internal-prototype is required; public redistribution is not enabled")
    output = Path(args.output).absolute()
    if os.path.lexists(output):
        fail("Output already exists; choose a fresh --output directory: " + str(output))
    paths, receipts = verified_inputs(args)
    commit = git("rev-parse", "HEAD")
    dirty = bool(git("status", "--porcelain=v1", "--untracked-files=all"))
    if dirty and not args.allow_dirty:
        fail("Use a clean committed checkout, or --allow-dirty for an internal development prototype")
    epoch = int(os.environ.get("SOURCE_DATE_EPOCH") or git("show", "-s", "--format=%ct", commit))
    if epoch < 0:
        fail("SOURCE_DATE_EPOCH must not be negative")
    recipes = {name: source_bytes(name, commit, dirty) for name in RECIPES}

    with tempfile.TemporaryDirectory(prefix="pico-local-build-") as temporary:
        temp = Path(temporary)
        stage = temp / PREFIX
        stage.mkdir()
        with safe_zip(paths["native"], "pico") as archive:
            original = {PurePosixPath(item.filename).relative_to("pico").as_posix(): archive.read(item)
                        for item in archive.infolist() if not item.is_dir()}
            native_directories = sorted(PurePosixPath(item.filename).relative_to("pico").as_posix()
                                        for item in archive.infolist() if item.is_dir()
                                        and len(PurePosixPath(item.filename).parts) > 1)
        native_manifest = json.loads(original["build-manifest.json"])
        original_hashes = {name: digest(data) for name, data in original.items()}
        if (native_manifest.get("source_commit") != NATIVE_COMMIT
                or native_manifest.get("source_dirty") is not False
                or native_manifest.get("distribution_version") != VERSION
                or native_manifest.get("files_sha256") != {name: value for name, value in original_hashes.items()
                                                          if name != "build-manifest.json"}
                or len(original) != 380 or len(native_manifest.get("dependencies", [])) != 7):
            fail("Published native manifest/inventory does not match the fixed beta")
        configured, count = re.subn(rb"(?m)^base_url:[^\r\n]*", b"base_url: http://127.0.0.1:8139/",
                                    original["config/config.yml"])
        if count != 1:
            fail("Native configuration must have exactly one base_url")
        # Preserve empty owner-facing directories such as assets/ and plugins/;
        # file hashes alone cannot describe this part of the native ZIP contract.
        for name in native_directories:
            stage.joinpath("web", *PurePosixPath(name).parts).mkdir(parents=True, exist_ok=True)
        for name, data in sorted(original.items()):
            put(stage, "web/" + name, configured if name == "config/config.yml" else data)

        with safe_zip(paths["php_runtime"]) as archive:
            for name in PHP_BINARIES:
                put(stage, "runtime/php/" + name, member(archive, name))
            for name in PHP_NOTICES:
                put(stage, "licenses/php/" + name, member(archive, name))
        with safe_zip(paths["php_source"]) as archive:
            for name in SOURCE_NOTICES:
                put(stage, "licenses/php/source-notices/" + name, member(archive, name))
        put(stage, "runtime/php/vcruntime140.dll", paths["crt_dll"])
        put(stage, "licenses/microsoft/Visual-C-Runtime-2015-2022-license.rtf", paths["crt_license"])
        put(stage, "sources/php-8.4.28-src.zip", paths["php_source"])
        put(stage, "sources/libiconv-8f55a0aa6532f30f947261d90e72b200f350a5df.tar.gz", paths["iconv_source"])
        put(stage, "licenses/php/full-upstream-runtime.spdx.json", paths["php_sbom"])
        put(stage, "runtime/preview.php", recipes["scripts/preview.php"])
        # Windows PowerShell 5.1 needs a BOM to decode non-ASCII source reliably.
        put(stage, "runtime/Start-Pico.ps1", b"\xef\xbb\xbf" + recipes["distribution/local/Start-Pico.ps1"])
        for name in ("Start Pico.cmd", "Iniciar Pico.cmd"):
            put(stage, name, recipes["distribution/local/" + name].replace(b"\n", b"\r\n"))
        for name in ("START.md", "LEEME.md"):
            put(stage, name, recipes["distribution/local/" + name])
        put(stage, "licenses/RUNTIME.md", recipes["docs/revival/PICO-LOCAL-RUNTIME.md"])
        put(stage, "INTERNAL-ONLY.txt", (
            "INTERNAL REVIEW PROTOTYPE - DO NOT REDISTRIBUTE\n"
            "Microsoft CRT redistribution entitlement and LGPL relinking evidence remain unresolved.\n"
            "Sources/notices are supplied for review; their inclusion is not a clearance decision.\n"
            "No installer was run and no license agreement was accepted by this builder.\n\n"
            "PROTOTIPO INTERNO PARA REVISION - NO REDISTRIBUIR\n"
            "Quedan pendientes los derechos de redistribucion de Microsoft CRT y la evidencia LGPL.\n"
        ).encode("utf-8"))
        put(stage, "licenses/README.txt", (
            "This product includes PHP software, freely available from http://www.php.net/software/.\n\n"
            "The native web retains its original licenses and seven-library SBOM under web/.\n"
            "licenses/php contains the four notices from the complete official PHP runtime ZIP,\n"
            "plus selected component notices from the unmodified PHP source ZIP.\n"
            "full-upstream-runtime.spdx.json inventories the COMPLETE upstream runtime ZIP; it is\n"
            "not a claim that every upstream component is present in this smaller prototype.\n"
            "The prototype selects php.exe, php8.dll, php_mbstring.dll and one app-local CRT DLL.\n"
            "The original PHP and libiconv source archives are included under sources/.\n"
            "They do not establish that LGPL build/relink obligations have been satisfied.\n"
            "The Microsoft RTF is retained unchanged, without accepting it. See RUNTIME.md.\n"
        ).encode("utf-8"))

        web_hashes = {path.relative_to(stage / "web").as_posix(): digest(path.read_bytes())
                      for path in (stage / "web").rglob("*") if path.is_file()}
        changed = [name for name in original_hashes if original_hashes[name] != web_hashes.get(name)]
        if set(web_hashes) != set(original_hashes) or changed != ["config/config.yml"]:
            fail("Unexpected change to the original native web")
        web_directories = sorted(path.relative_to(stage / "web").as_posix()
                                 for path in (stage / "web").rglob("*") if path.is_dir())
        if web_directories != native_directories:
            fail("Native web directory inventory changed")
        files = {path.relative_to(stage).as_posix(): digest(path.read_bytes())
                 for path in sorted(stage.rglob("*")) if path.is_file()}
        manifest = {
            "status": "internal review prototype; not cleared for redistribution",
            "internal_only": True, "public_redistribution_enabled": False,
            "redistribution_blockers": ["Microsoft CRT entitlement not established", "LGPL build/relink evidence incomplete"],
            "distribution_version": VERSION, "platform": "Windows x64", "php_version": PHP_VERSION,
            "source_commit": commit, "source_dirty": dirty, "source_date_epoch": epoch,
            "source_recipe_hash_policy": "Maintained UTF-8 source normalized without BOM and with LF; package file hashes describe final encoding.",
            "source_recipe_sha256": {name: digest(data) for name, data in recipes.items()},
            "inputs": receipts,
            "native_web": {"source_commit": NATIVE_COMMIT, "payload_files": 379, "total_files": 380,
                           "runtime_libraries": 7, "changed_files": changed,
                           "unchanged_file_count": 379,
                           "directories": native_directories,
                           "config_sha256_before": original_hashes["config/config.yml"],
                           "config_sha256_after": web_hashes["config/config.yml"],
                           "initial_base_url": "http://127.0.0.1:8139/",
                           "original_build_manifest_unchanged": True},
            "runtime_files": {name.removeprefix("runtime/php/"): value for name, value in files.items()
                              if name.startswith("runtime/php/")},
            "files_sha256": files,
            "manifest_excludes_itself": True,
            "acceptance": "Packaging only; consult the separate recorded Windows launcher/runtime tests.",
        }
        manifest_data = json_bytes(manifest)
        put(stage, "manifest.json", manifest_data)
        zip_path = temp / ZIP_NAME
        zip_tree(stage, zip_path, epoch)
        # Re-read the exact archive to verify its complete final inventory/bytes.
        with safe_zip(zip_path, PREFIX) as archive:
            extracted = {PurePosixPath(item.filename).relative_to(PREFIX).as_posix(): digest(archive.read(item))
                         for item in archive.infolist() if not item.is_dir()}
        if extracted != dict(files, **{"manifest.json": digest(manifest_data)}):
            fail("Final ZIP inventory differs from the staged prototype")
        sums = digest(zip_path.read_bytes()) + "  " + ZIP_NAME + "\n" + digest(manifest_data) + "  manifest.json\n"
        # Only a fresh output is created, after validation/build succeeds. No cleanup or overwrite.
        output.mkdir(parents=True, exist_ok=False)
        shutil.copyfile(zip_path, output / ZIP_NAME)
        (output / "manifest.json").write_bytes(manifest_data)
        (output / "SHA256SUMS").write_text(sums, encoding="ascii", newline="\n")
        print(json.dumps({"status": "internal prototype assembled", "output": str(output),
                          "archive": ZIP_NAME, "sha256": digest((output / ZIP_NAME).read_bytes()),
                          "bytes": (output / ZIP_NAME).stat().st_size, "source_commit": commit,
                          "source_dirty": dirty, "public_redistribution_enabled": False}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in INPUTS:
        parser.add_argument("--" + argument.replace("_", "-"), required=True, help="Exact pinned " + argument.replace("_", " ") + " file")
    parser.add_argument("--output", required=True, help="Fresh output directory; never overwritten")
    parser.add_argument("--internal-prototype", action="store_true", required=True, help="Acknowledge this is not cleared for public redistribution")
    parser.add_argument("--allow-dirty", action="store_true", help="Internal development preview only; record source_dirty=true")
    build(parser.parse_args())
