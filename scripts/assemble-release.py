#!/usr/bin/env python3
"""Wrap reviewed beta archives; prepare Compose directories, never build/run/deploy. MIT.

Usage: python scripts/assemble-release.py --source CHECKOUT --native BUILD_DIR
       --editorial BUILD_DIR --theme BUILD_DIR --output FRESH_DIRECTORY

The four existing archives are byte copies. Only two new Compose ZIP wrappers
are created, using the existing source preparer. No Docker/server is invoked.

Run with Python 3.12+ from the clean release checkout. CHECKOUT must identify
that committed/tagged source; all three build directories must identify the same
clean commit and distribution version. The native directory supplies both ZIP
and tar.gz. The editorial directory supplies the 71-Markdown CabrOS website.
Each input directory must retain its metrics.json and SHA256SUMS.

The fresh output contains six named assets, delivery-manifest.json,
EXTRACTION-CHECKS.json and SHA256SUMS. The manifest records this recipe's hash.
Preparation and ZIP extraction checks do not replace Docker/runtime acceptance.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import zipfile

VERSION = "0.1.0-beta.1"
GUIDE_ROOT = "https://github.com/komete4/Pico/blob/revival-v0.1.0-beta.1/docs/revival/"


def fail(message):
    raise SystemExit(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def git(source, *arguments):
    return subprocess.check_output(["git", *arguments], cwd=source, text=True).strip()


def clean_checkout(source):
    if Path(git(source, "rev-parse", "--show-toplevel")).resolve() != source:
        fail("--source must be the actual checkout root")
    if git(source, "status", "--porcelain=v1", "--untracked-files=all"):
        fail("Source checkout must be clean and committed")
    commit = git(source, "rev-parse", "HEAD")
    if git(source, "show", commit + ":distribution/revival-version.txt") != VERSION:
        fail("Source distribution version is not " + VERSION)
    return commit, int(git(source, "show", "-s", "--format=%ct", commit))


def clean_identity(manifest, commit, prefix=""):
    if manifest.get(prefix + "source_commit") != commit or manifest.get(prefix + "source_dirty") is not False:
        fail("Input must identify the same clean source commit: " + prefix)


def versioned(manifest):
    if manifest.get("distribution_version") != VERSION:
        fail("Input distribution_version must be " + VERSION)


def sums(directory, name):
    rows = (directory / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    matches = [row.split()[0].lower() for row in rows if len(row.split()) == 2 and row.split()[1] == name]
    if matches != [sha(directory / name)]:
        fail("Input SHA256SUMS differs from archive: " + name)


def tree(directory):
    """All regular files, hidden files and directories; no symlink/junction input."""
    files, directories = {}, []
    for path in sorted(directory.rglob("*"), key=lambda p: p.relative_to(directory).as_posix()):
        if path.is_symlink() or path.is_junction():
            fail("Links are not delivery inputs: " + str(path))
        name = path.relative_to(directory).as_posix()
        if path.is_file():
            files[name] = sha(path)
        elif path.is_dir():
            directories.append(name)
        else:
            fail("Special file in delivery inputs: " + name)
    return {"files_sha256": files, "directories": directories}


def validate_tar(path):
    seen = set()
    with tarfile.open(path) as archive:
        for item in archive.getmembers():
            name = PurePosixPath(item.name)
            if (name.is_absolute() or ".." in name.parts or "\\" in item.name or ":" in item.name
                    or not name.parts or name.parts[0] != "pico" or name.as_posix() in seen
                    or not (item.isdir() or item.isfile())):
                fail("Unsafe native tar entry: " + item.name)
            seen.add(name.as_posix())


def zip_tree(directory, destination, prefix, epoch):
    entries = [directory] + sorted(directory.rglob("*"), key=lambda p: p.relative_to(directory).as_posix())
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in entries:
            if path.is_symlink() or path.is_junction():
                fail("Links are not kit inputs")
            relative = path.relative_to(directory).as_posix()
            name = prefix + ("/" + relative if relative != "." else "")
            name += "/" if path.is_dir() else ""
            entry = zipfile.ZipInfo(name, time.gmtime(max(epoch, 315532800))[:6])
            entry.create_system = 3
            entry.external_attr = (0o40755 if path.is_dir() else 0o100644) << 16
            entry.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(entry, b"" if path.is_dir() else path.read_bytes(), compresslevel=9)


def verify_zip_tree(archive, directory, prefix, expected):
    """Extract every entry safely; compare the complete tree, not a few markers."""
    seen = set()
    with zipfile.ZipFile(archive) as source:
        for entry in source.infolist():
            name = PurePosixPath(entry.filename)
            if (name.is_absolute() or ".." in name.parts or "\\" in entry.filename or ":" in entry.filename
                    or not name.parts or name.parts[0] != prefix or name.as_posix() in seen):
                fail("Unsafe or duplicate kit ZIP path")
            seen.add(name.as_posix())
            mode = (entry.external_attr >> 16) & 0xFFFF
            if mode != (0o40755 if entry.is_dir() else 0o100644):
                fail("Unexpected kit ZIP mode")
            destination = directory.joinpath(*name.parts)
            if not destination.resolve().is_relative_to(directory.resolve()):
                fail("Kit ZIP escaped extraction directory")
            if entry.is_dir():
                destination.mkdir(parents=True, exist_ok=True)
            else:
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(source.read(entry))
    if tree(directory / prefix) != expected:
        fail("Full extracted kit tree differs, including hidden/empty directories")


def start_guides(kind, port):
    label = "native starter" if kind == "native" else "editorial bilingual website"
    etiqueta = "inicio nativo" if kind == "native" else "sitio editorial bilingüe"
    english = f"""# Start Pico {VERSION} · {label}

Experimental independent revival; original authorship and MIT licensing remain.
This is not an official successor or a stable release.

1. Extract the entire ZIP into a new directory. Preserve hidden files and empty
   directories, including `context/.dockerignore` and the four `data/` folders.
2. Start a local Docker Engine on Linux, or Docker Desktop in Linux-container
   mode, with Compose v2. This prepared kit needs no host PHP, Composer or Python.
3. In the directory containing `compose.yaml`, run:

```sh
docker compose up --build --detach --wait
```

Then open http://127.0.0.1:{port}/. The first uncached start downloads the pinned
PHP base image and build prerequisites; offline operation is not promised.

Edit `data/content/index.md` and refresh. Keep all four owner directories:
`data/content`, `data/config`, `data/assets`, `data/themes`. Keep `context/`
unchanged. Recreating the container retains these host files:

```sh
docker compose up --detach --force-recreate --wait
docker compose down
```

Stop the project before backing up the **whole installation**, including all
four data directories. Restore that complete backup with the project stopped,
then start it with `docker compose up --detach --wait`. Retain the matching image
for exact image rollback; a fresh build is not promised to reproduce an image.

Complete instructions: [installation and recovery]({GUIDE_ROOT}INSTALLATION.md).
The loopback configuration is local only. Hosting, TLS or Coolify require a
separate reviewed destination/configuration. See [EMPEZAR.md](EMPEZAR.md).
"""
    spanish = f"""# Empezar con Pico {VERSION} · {etiqueta}

Recuperación independiente y experimental; conserva autoría y licencia MIT.
No es un sucesor oficial ni una versión estable.

1. Extrae el ZIP completo en una carpeta nueva. Conserva archivos ocultos y
   directorios vacíos, incluidos `context/.dockerignore` y las cuatro carpetas `data/`.
2. Inicia Docker Engine local en Linux, o Docker Desktop en modo contenedores
   Linux, con Compose v2. Este kit preparado no necesita PHP, Composer ni Python
   en el equipo.
3. En la carpeta que contiene `compose.yaml`, ejecuta:

```sh
docker compose up --build --detach --wait
```

Abre http://127.0.0.1:{port}/. El primer inicio sin caché descarga la imagen PHP
fijada y requisitos de construcción; no se promete funcionamiento sin conexión.

Edita `data/content/index.md` y recarga. Conserva los cuatro directorios del
propietario: `data/content`, `data/config`, `data/assets`, `data/themes`.
Mantén `context/` sin cambios. Recrear el contenedor conserva esos archivos:

```sh
docker compose up --detach --force-recreate --wait
docker compose down
```

Detén el proyecto antes de copiar como backup la **instalación completa**, con
los cuatro directorios de datos. Restaura la copia completa con el proyecto
detenido y arranca con `docker compose up --detach --wait`. Conserva también la
imagen correspondiente para volver a ella; reconstruir no garantiza la misma imagen.

Guía completa (en inglés): [instalación y recuperación]({GUIDE_ROOT}INSTALLATION.md).
La configuración de loopback es sólo local. Alojamiento, TLS o Coolify requieren
un destino y configuración revisados aparte. Consulta [START.md](START.md).
"""
    return english, spanish


def assemble(args):
    source = Path(args.source).resolve()
    commit, epoch = clean_checkout(source)
    native_dir, editorial_dir, theme_dir = [Path(value).resolve() for value in (args.native, args.editorial, args.theme)]
    output = Path(args.output).absolute()
    if os.path.lexists(output):
        fail("Choose a fresh --output directory; no existing path is overwritten")
    if any(output.resolve().is_relative_to(path) for path in (native_dir, editorial_dir, theme_dir)):
        fail("Delivery output must be separate from input build directories")
    spec = importlib.util.spec_from_file_location("delivery_compose", source / "deploy/compose/prepare.py")
    prepare = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prepare)
    native_zip, native_tar = native_dir / "pico-revival-candidate.zip", native_dir / "pico-revival-candidate.tar.gz"
    website_zip, theme_zip = editorial_dir / "pico-lab-manual.zip", theme_dir / "pico-theme-cabros.zip"
    for directory, name in [(native_dir, native_zip.name), (native_dir, native_tar.name),
                            (editorial_dir, website_zip.name), (theme_dir, theme_zip.name)]:
        sums(directory, name)
        prepare.safe_zip(directory / name) if name.endswith(".zip") else validate_tar(directory / name)
    input_sha = {str(path): sha(path) for path in (native_zip, native_tar, website_zip, theme_zip)}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="pico-delivery-", dir=output.parent) as temporary:
        work = Path(temporary).resolve()
        assert work.parent == output.parent.resolve()
        delivery = work / "delivery"
        delivery.mkdir()
        nsite, esite, tsite, tar_site = [work / name for name in ("native", "editorial", "theme", "native-tar")]
        for archive, destination in [(native_zip, nsite), (website_zip, esite), (theme_zip, tsite), (native_tar, tar_site)]:
            prepare.archive_tools.unpack(archive, destination)
        native = json.loads((nsite / "pico/build-manifest.json").read_text(encoding="utf-8"))
        editorial = json.loads((esite / "lab-manifest.json").read_text(encoding="utf-8"))
        theme = json.loads((tsite / "cabros-manifest.json").read_text(encoding="utf-8"))
        prepare.inventory(nsite / "pico", native, {"build-manifest.json"})
        prepare.inventory(esite, editorial, {"lab-manifest.json"})
        prepare.inventory(tsite, theme, {"cabros-manifest.json"})
        clean_identity(native, commit)
        clean_identity(theme, commit)
        for prefix in ("candidate_", "builder_", "demo_", "overlay_"):
            clean_identity(editorial, commit, prefix)
        for manifest in (native, editorial):
            versioned(manifest)
        optional = editorial["optional_theme_source"]
        if optional["commit"] != commit or optional["dirty"] is not False:
            fail("Editorial theme source must be clean and match the accepted commit")
        if (editorial.get("selected_profile"), editorial.get("selected_theme")) != ("editorial", "cabros"):
            fail("Website input must be the accepted editorial CabrOS profile")
        if len(list((esite / "pico/content").rglob("*.md"))) != 71:
            fail("Website input must contain exactly 71 Markdown sources")
        if json.loads((esite / "candidate-build-manifest.json").read_text(encoding="utf-8")) != native:
            fail("Website input was not composed from this exact native manifest")
        if editorial["candidate_archive_sha256"] != input_sha[str(native_zip)]:
            fail("Website native archive hash differs")
        editorial_files = tree(esite / "pico")["files_sha256"]
        if any(editorial_files.get(name) != expected for name, expected in theme["files_sha256"].items()):
            fail("Website CabrOS files differ from the selected theme ZIP")
        if tree(nsite) != tree(tar_site):
            fail("Native ZIP and tar have different complete extracted trees")
        if any(manifest.get("source_date_epoch") != epoch for manifest in (native, editorial, theme)):
            fail("Input timestamps must be the accepted source commit epoch")
        native_metrics = json.loads((native_dir / "metrics.json").read_text(encoding="utf-8"))
        editorial_metrics = json.loads((editorial_dir / "metrics.json").read_text(encoding="utf-8"))
        for metrics in (native_metrics, editorial_metrics):
            versioned(metrics)
        if any(native_metrics["archives_sha256"].get(path.name) != input_sha[str(path)] for path in (native_zip, native_tar)):
            fail("Native metrics archive hashes differ")
        if editorial_metrics.get("archive_sha256") != input_sha[str(website_zip)] or editorial_metrics.get("markdown_pages") != 71:
            fail("Editorial metrics hash or Markdown count differs")
        for prefix in ("candidate_", "builder_", "demo_", "overlay_"):
            clean_identity(editorial_metrics, commit, prefix)
        theme_metrics = json.loads((theme_dir / "metrics.json").read_text(encoding="utf-8"))
        clean_identity(theme_metrics, commit)
        if theme_metrics.get("archive_sha256") != input_sha[str(theme_zip)]:
            fail("Theme metrics archive hash differs")
        assets, proofs = {}, {}
        copies = [(native_zip, f"pico-revival-{VERSION}.zip"), (native_tar, f"pico-revival-{VERSION}.tar.gz"),
                  (website_zip, f"pico-website-{VERSION}.zip"), (theme_zip, f"pico-theme-cabros-{VERSION}.zip")]
        for original, name in copies:
            shutil.copyfile(original, delivery / name)
            if sha(delivery / name) != input_sha[str(original)]:
                fail("Byte-copy hash differs")
            assets[name] = {"sha256": sha(delivery / name), "bytes": original.stat().st_size,
                            "original_archive": original.name, "byte_copy": True}
            proofs[name] = {"input_manifest_inventory_verified": True, "byte_copy_identical": True}
        for kind, archive, port in [("native", native_zip, 8132), ("website", website_zip, 8133)]:
            kit = work / (kind + "-kit")
            url = f"http://127.0.0.1:{port}/"
            command = [sys.executable, str(source / "deploy/compose/prepare.py"), "--archive", str(archive),
                       "--artifact-sha256", input_sha[str(archive)], "--base-url", url,
                       "--port", str(port), "--output", str(kit)]
            prepared = subprocess.run(command, cwd=source, capture_output=True, text=True, encoding="utf-8")
            if prepared.returncode:
                fail(prepared.stdout + prepared.stderr)
            repeated_kit = work / (kind + "-preparation-repeat")
            repeated_preparation = subprocess.run(command[:-1] + [str(repeated_kit)], cwd=source,
                                                 capture_output=True, text=True, encoding="utf-8")
            if repeated_preparation.returncode or tree(kit) != tree(repeated_kit):
                fail("Compose preparation is not tree-repeatable: " + repeated_preparation.stderr)
            installation = json.loads((kit / "installation.json").read_text(encoding="utf-8"))
            versioned(installation)
            if installation["candidate_source_commit"] != commit or installation["candidate_archive_sha256"] != input_sha[str(archive)]:
                fail("Prepared kit identity differs")
            for name in prepare.DATA_DIRS:
                if not (kit / "data" / name).is_dir() or list((kit / "context/pico" / name).iterdir()):
                    fail("Kit must retain four host-data directories and empty runtime mount points")
            if not (kit / "context/.dockerignore").is_file():
                fail("Hidden Docker build input is missing")
            english, spanish = start_guides(kind, port)
            (kit / "START.md").write_text(english, encoding="utf-8", newline="\n")
            (kit / "EMPEZAR.md").write_text(spanish, encoding="utf-8", newline="\n")
            initial = tree(kit)
            kit_manifest = {"schema_version": 1, "distribution_version": VERSION, "kit": kind,
                            "source_commit": commit, "source_dirty": False, "source_date_epoch": epoch,
                            "input_archive": archive.name, "input_archive_sha256": input_sha[str(archive)],
                            "configured_loopback_url": url, "configured_host_port": port,
                            "data_directories": list(prepare.DATA_DIRS), **initial,
                            "manifest_self_hash": "Recorded in external delivery-manifest.json kit inventory and ZIP checksum",
                            "verification_scope": "Preparation, deterministic ZIP repack and full-tree extraction only",
                            "preparation_tree_repeated_identical": True,
                            "docker_or_server_started": False, "win11_runtime_tested": False,
                            "coolify_panel_tested": False, "offline_first_start_promised": False}
            write_json(kit / "kit-manifest.json", kit_manifest)
            full = tree(kit)
            prefix = "pico-compose-" + kind
            name = f"pico-compose-{kind}-{VERSION}.zip"
            zip_tree(kit, delivery / name, prefix, epoch)
            repeated = work / (kind + "-repack.zip")
            zip_tree(kit, repeated, prefix, epoch)
            if (delivery / name).read_bytes() != repeated.read_bytes():
                fail("Compose kit ZIP repack is not byte identical")
            extracted = work / (kind + "-extracted")
            verify_zip_tree(delivery / name, extracted, prefix, full)
            assets[name] = {"sha256": sha(delivery / name), "bytes": (delivery / name).stat().st_size,
                            "kit_manifest_sha256": sha(kit / "kit-manifest.json"), "kit_tree": full}
            proofs[name] = {"prepared_not_executed": True, "repacked_byte_identical": True,
                            "preparation_tree_repeated_identical": True,
                            "complete_extracted_tree_identical": True, "zip_modes": "files 0644; directories 0755",
                            "hidden_files_and_empty_directories_preserved": True,
                            "host_ACL_or_runtime_behavior_tested": False}
        if len(assets) != 6 or clean_checkout(source) != (commit, epoch):
            fail("Delivery asset count or source state changed during preparation")
        if any(sha(Path(path)) != expected for path, expected in input_sha.items()):
            fail("An input archive changed during assembly")
        write_json(delivery / "EXTRACTION-CHECKS.json", {"status": "pass", "assets": proofs,
                   "native_zip_and_tar_full_tree_identical": True,
                   "limits": ["ZIP metadata modes checked; host extraction ACLs are not certified",
                              "No Docker, server, registry, Win11 runtime or Coolify-panel execution"]})
        write_json(delivery / "delivery-manifest.json", {"schema_version": 1, "distribution_version": VERSION,
                   "source_commit": commit, "source_dirty": False, "source_date_epoch": epoch,
                   "recipe_sha256": hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                   "recipe_hash_normalization": "LF (Git source text)", "assets": assets,
                   "theme_version_basis": "Same clean source commit's distribution/revival-version.txt; theme ZIP unchanged",
                   "extraction_checks_sha256": sha(delivery / "EXTRACTION-CHECKS.json"),
                   "status": "Local delivery assembly for owner review; publication and execution are separate actions"})
        checksum_names = sorted([*assets, "EXTRACTION-CHECKS.json", "delivery-manifest.json"])
        (delivery / "SHA256SUMS").write_text("".join(sha(delivery / name) + "  " + name + "\n" for name in checksum_names),
                                             encoding="utf-8", newline="\n")
        if os.path.lexists(output):
            fail("Output appeared during assembly; refusing overwrite")
        assert delivery.resolve().is_relative_to(output.parent.resolve())
        os.replace(delivery, output)
    print(json.dumps({"status": "prepared, packaged and extraction-checked; not executed or published",
                      "output": str(output), "distribution_version": VERSION, "source_commit": commit,
                      "assets": {name: {"sha256": item["sha256"], "bytes": item["bytes"]} for name, item in assets.items()}}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("source", "native", "editorial", "theme", "output"):
        parser.add_argument("--" + name, required=True)
    assemble(parser.parse_args())
