#!/usr/bin/env python3
"""Assemble the official-download Windows x64 profile. MIT.

Reuses the published native beta and the original local builder's archive,
source-normalization and deterministic ZIP helpers. No PHP or Microsoft binary
is redistributed. End-user setup downloads PHP directly from its pinned official
HTTPS URL and requires an already installed Microsoft x64 runtime. No installer,
EULA acceptance, server or publication is invoked by this builder.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import tempfile


_spec = importlib.util.spec_from_file_location("pico_build_local", Path(__file__).with_name("build-local.py"))
local = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(local)
ZIP_NAME = "pico-local-official-inputs-candidate-0.1.0-beta.1-windows-x64.zip"
PUBLIC_VERSION = "0.1.0-alpha.1"
PUBLIC_ZIP_NAME = "pico-local-" + PUBLIC_VERSION + "-windows-x64-light.zip"
PROFILE = {
    "profile": "official-php-system-crt",
    "php": {"version": local.PHP_VERSION, "archive_url": local.INPUTS["php_runtime"][1],
            "archive_sha256": local.INPUTS["php_runtime"][0], "architecture": "x64", "profile": "NTS VS17"},
    "minimum_windows_build": 22000,
    "required_system_crt": {"dll": "vcruntime140.dll", "minimum_version": "14.44.35211.0",
                            "minimum_version_policy": "Conservative version tested on the development host; not the exact vendor minimum.",
                            "architecture": "x64", "official_download_url": "https://aka.ms/vs/17/release/vc_redist.x64.exe",
                            "installed_by_setup": False},
    "first_run_internet": True,
    "initial_setup": "automatic-on-start",
    "mode_approved_for_publication": False,
}
RECIPES = (
    "scripts/build-local.py", "scripts/build-local-alternative.py", "scripts/preview.php",
    "distribution/local/Start-Pico.ps1", "distribution/local/Get-PHP.ps1",
    "distribution/local/Start Pico.cmd", "distribution/local/Iniciar Pico.cmd",
    "distribution/local/Get PHP.cmd", "distribution/local/Obtener PHP.cmd",
    "distribution/local/ALTERNATIVE-START.md", "distribution/local/ALTERNATIVE-LEEME.md",
    "distribution/local/NOTICE.md",
)


def build(args):
    public = args.experimental
    if public and args.allow_dirty:
        local.fail("Experimental public packages require a clean committed checkout; --allow-dirty is private-only")
    zip_name = PUBLIC_ZIP_NAME if public else ZIP_NAME
    profile = dict(PROFILE, mode_approved_for_publication=public)
    output = Path(args.output).absolute()
    if os.path.lexists(output):
        local.fail("Output already exists; choose a fresh --output directory: " + str(output))
    native = Path(args.native)
    if not native.is_file() or native.is_symlink() or native.is_junction():
        local.fail("Native input must be a regular file, not a link")
    # Keep verified bytes to avoid an input being changed after its hash check.
    native_data = native.read_bytes()
    if local.digest(native_data) != local.INPUTS["native"][0]:
        local.fail("SHA-256 mismatch for the fixed published native package")
    commit = local.git("rev-parse", "HEAD")
    dirty = bool(local.git("status", "--porcelain=v1", "--untracked-files=all"))
    if dirty and not args.allow_dirty:
        local.fail("Use a clean committed checkout, or --allow-dirty for an internal development candidate")
    epoch = int(os.environ.get("SOURCE_DATE_EPOCH") or local.git("show", "-s", "--format=%ct", commit))
    if epoch < 0:
        local.fail("SOURCE_DATE_EPOCH must not be negative")
    recipes = {name: local.source_bytes(name, commit, dirty) for name in RECIPES}

    with tempfile.TemporaryDirectory(prefix="pico-local-alternative-") as temporary:
        temp = Path(temporary)
        stage = temp / local.PREFIX
        stage.mkdir()
        with local.safe_zip(native_data, "pico") as archive:
            original = {PurePosixPath(item.filename).relative_to("pico").as_posix(): archive.read(item)
                        for item in archive.infolist() if not item.is_dir()}
            directories = sorted(PurePosixPath(item.filename).relative_to("pico").as_posix()
                                 for item in archive.infolist() if item.is_dir()
                                 and len(PurePosixPath(item.filename).parts) > 1)
        original_hashes = {name: local.digest(data) for name, data in original.items()}
        native_manifest = json.loads(original["build-manifest.json"])
        if (native_manifest.get("source_commit") != local.NATIVE_COMMIT
                or native_manifest.get("source_dirty") is not False
                or native_manifest.get("distribution_version") != local.VERSION
                or native_manifest.get("files_sha256") != {name: value for name, value in original_hashes.items()
                                                          if name != "build-manifest.json"}
                or len(original) != 380 or len(native_manifest.get("dependencies", [])) != 7):
            local.fail("Published native manifest/inventory does not match the fixed beta")
        configured, count = re.subn(rb"(?m)^base_url:[^\r\n]*", b"base_url: http://127.0.0.1:8139/",
                                    original["config/config.yml"])
        if count != 1:
            local.fail("Native configuration must have exactly one base_url")
        for name in directories:
            stage.joinpath("web", *PurePosixPath(name).parts).mkdir(parents=True, exist_ok=True)
        for name, data in sorted(original.items()):
            local.put(stage, "web/" + name, configured if name == "config/config.yml" else data)
        local.put(stage, "runtime/preview.php", recipes["scripts/preview.php"])
        for name in ("Start-Pico.ps1", "Get-PHP.ps1"):
            local.put(stage, "runtime/" + name, b"\xef\xbb\xbf" + recipes["distribution/local/" + name])
        for name in ("Start Pico.cmd", "Iniciar Pico.cmd", "Get PHP.cmd", "Obtener PHP.cmd"):
            local.put(stage, name, recipes["distribution/local/" + name].replace(b"\n", b"\r\n"))
        for name in ("START.md", "LEEME.md"):
            guide = recipes["distribution/local/ALTERNATIVE-" + name]
            status = ("Experimental Pico Local " + PUBLIC_VERSION + ". Read the CRT and Internet requirements below.\n\n"
                      if public else "Private review candidate. Not approved for publication.\n\n")
            if name == "LEEME.md":
                status = ("Pico Local experimental " + PUBLIC_VERSION + ". Lee los requisitos CRT e Internet indicados abajo.\n\n"
                          if public else "Candidato privado. No aprobado para publicacion.\n\n")
            local.put(stage, name, status.encode("utf-8") + guide)
        local.put(stage, "runtime/system-runtime.json", local.json_bytes(profile))
        local.put(stage, "LICENSE.md", original["LICENSE.md"])
        local.put(stage, "NOTICE.md", recipes["distribution/local/NOTICE.md"])
        if not public:
            local.put(stage, "INTERNAL-ONLY.txt", (
            "INTERNAL REVIEW CANDIDATE - DO NOT PUBLISH OR REDISTRIBUTE YET\n"
            "This ZIP contains Pico and MIT launcher code, not PHP or Microsoft binaries.\n"
            "Start Pico.cmd obtains pinned PHP on first use from its official source, after checking\n"
            "the existing Microsoft x64 runtime. No Microsoft installer or EULA is invoked.\n"
            "A clean Windows 11/prerequisite installation has not yet been validated.\n"
            "See START.md / LEEME.md for the precise prerequisites and review limits.\n\n"
            "CANDIDATO INTERNO - NO PUBLICAR NI REDISTRIBUIR TODAVIA\n"
            "El ZIP no contiene binarios PHP ni Microsoft. Consulta LEEME.md.\n"
            ).encode("utf-8"))
        web_hashes = {path.relative_to(stage / "web").as_posix(): local.digest(path.read_bytes())
                      for path in (stage / "web").rglob("*") if path.is_file()}
        changed = [name for name in original_hashes if original_hashes[name] != web_hashes.get(name)]
        if set(web_hashes) != set(original_hashes) or changed != ["config/config.yml"]:
            local.fail("Unexpected change to the original native web")
        web_directories = sorted(path.relative_to(stage / "web").as_posix()
                                 for path in (stage / "web").rglob("*") if path.is_dir())
        if web_directories != directories:
            local.fail("Native web directory inventory changed")
        files = {path.relative_to(stage).as_posix(): local.digest(path.read_bytes())
                 for path in sorted(stage.rglob("*")) if path.is_file()}
        if any(name.lower().endswith((".exe", ".dll", ".msi", ".cab")) for name in files):
            local.fail("The official-download candidate must not redistribute runtime binaries")
        manifest = {
            "status": "experimental public lightweight package" if public else "internal official-download review candidate; publication pending",
            "profile": profile["profile"], "runtime_profile": profile,
            "internal_only": not public, "public_redistribution_enabled": public,
            "pico_local_version": PUBLIC_VERSION if public else None,
            "publication_scope": "This original unprepared ZIP only; downloaded PHP and system CRT retain their vendor terms.",
            "distribution_version": local.VERSION, "platform": "Windows 11 x64",
            "php_version": local.PHP_VERSION, "php_binaries_bundled": False,
            "microsoft_binaries_bundled": False, "installer_invoked": False,
            "source_commit": commit, "source_dirty": dirty, "source_date_epoch": epoch,
            "source_recipe_hash_policy": "Maintained UTF-8 source normalized without BOM and with LF; package file hashes describe final encoding.",
            "source_recipe_sha256": {name: local.digest(data) for name, data in recipes.items()},
            "inputs": {"native": {"url": local.INPUTS["native"][1], "sha256": local.digest(native_data), "bytes": len(native_data)}},
            "official_runtime_input": PROFILE["php"],
            "native_web": {"source_commit": local.NATIVE_COMMIT, "payload_files": 379, "total_files": 380,
                           "runtime_libraries": 7, "changed_files": changed, "unchanged_file_count": 379,
                           "directories": directories, "initial_base_url": "http://127.0.0.1:8139/",
                           "config_sha256_before": original_hashes["config/config.yml"],
                           "config_sha256_after": web_hashes["config/config.yml"],
                           "original_build_manifest_unchanged": True},
            "runtime_files": {}, "files_sha256": files, "manifest_excludes_itself": True,
            "acceptance": "Packaging only; a clean Windows prerequisite/Explorer/Notepad test remains separate.",
        }
        manifest_data = local.json_bytes(manifest)
        local.put(stage, "manifest.json", manifest_data)
        zip_path = temp / zip_name
        local.zip_tree(stage, zip_path, epoch)
        with local.safe_zip(zip_path, local.PREFIX) as archive:
            extracted = {PurePosixPath(item.filename).relative_to(local.PREFIX).as_posix(): local.digest(archive.read(item))
                         for item in archive.infolist() if not item.is_dir()}
        if extracted != dict(files, **{"manifest.json": local.digest(manifest_data)}):
            local.fail("Final ZIP inventory differs from the staged review candidate")
        archive_sha = local.digest(zip_path.read_bytes())
        sums = archive_sha + "  " + zip_name + "\n" + local.digest(manifest_data) + "  manifest.json\n"
        output.mkdir(parents=True, exist_ok=False)
        shutil.copyfile(zip_path, output / zip_name)
        (output / "manifest.json").write_bytes(manifest_data)
        (output / "SHA256SUMS").write_text(sums, encoding="ascii", newline="\n")
        print(json.dumps({"status": manifest["status"], "output": str(output), "archive": zip_name,
                          "sha256": archive_sha, "bytes": (output / zip_name).stat().st_size,
                          "source_commit": commit, "source_dirty": dirty,
                          "profile": profile["profile"], "public_redistribution_enabled": public}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", required=True, help="Exact pinned published native beta ZIP")
    parser.add_argument("--output", required=True, help="Fresh output directory; never overwritten")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--internal-prototype", action="store_true",
                        help="Acknowledge this is a private review candidate, not an approved public ZIP")
    mode.add_argument("--experimental", action="store_true", help="Build the authorized experimental public lightweight package; no PHP/CRT binaries")
    parser.add_argument("--allow-dirty", action="store_true", help="Internal development preview; record source_dirty=true")
    build(parser.parse_args())
