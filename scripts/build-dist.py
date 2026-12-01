#!/usr/bin/env python3
"""Build local installation archives from the committed distribution lock. MIT."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OMITTED_GENERATED_FILES = ["vendor/bin/yaml-lint", "vendor/bin/yaml-lint.bat"]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def stage_sources(stage, ref, dirty):
    # git archive honors export-ignore, which intentionally hides distribution/.
    # Read tracked blobs explicitly so ignored local files can never enter a build.
    selected = ["distribution/site", "lib", "distribution/composer.json", "distribution/composer.lock",
                "index.php.dist", ".htaccess", "robots.txt", "LICENSE.md", "SECURITY.md"]
    command = ["git", "ls-files", "-z"] if dirty else ["git", "ls-tree", "-r", "--name-only", "-z", ref]
    names = subprocess.check_output(command + ["--"] + selected, cwd=ROOT).split(b"\0")
    for raw_name in names:
        if not raw_name:
            continue
        name = raw_name.decode("utf-8")
        if name.startswith("distribution/site/"):
            destination = name[len("distribution/site/"):]
        elif name.startswith("distribution/"):
            destination = name[len("distribution/"):]
        elif name == "index.php.dist":
            destination = "index.php"
        else:
            destination = name
        source = ROOT / name
        if dirty and not source.is_file():
            continue
        data = source.read_bytes() if dirty else subprocess.check_output(["git", "show", ref + ":" + name], cwd=ROOT)
        target = stage / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


def build(args):
    args.php = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    args.composer = str(Path(args.composer).resolve()) if Path(args.composer).exists() else args.composer
    output = Path(args.output).resolve()
    # Never remove an arbitrary user-supplied output tree. Only create new paths.
    output.mkdir(parents=True, exist_ok=True)
    target = output / "pico"
    if target.exists():
        raise SystemExit(f"Output already exists: {target}. Choose a fresh --output directory.")
    ref = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip())
    if dirty and not args.allow_dirty:
        raise SystemExit("Build from a clean committed checkout, or pass --allow-dirty for a development build.")
    version_path = "distribution/revival-version.txt"
    distribution_version = ((ROOT / version_path).read_text(encoding="utf-8") if dirty else
                            subprocess.check_output(["git", "show", ref + ":" + version_path],
                                                    cwd=ROOT, text=True)).strip()
    epoch = int(os.environ.get("SOURCE_DATE_EPOCH") or subprocess.check_output(
        ["git", "show", "-s", "--format=%ct", ref], cwd=ROOT, text=True).strip())
    composer = [args.php, args.composer] if args.composer.endswith(".phar") else [args.composer]
    subprocess.run([args.php, "-r", "exit(extension_loaded('dom') && extension_loaded('mbstring') ? 0 : 1);"],
                   check=True)
    environment = dict(os.environ, COMPOSER_ROOT_VERSION="dev-revival", COMPOSER_NO_INTERACTION="1")
    # A transient staging directory prevents partially built packages looking installable.
    with tempfile.TemporaryDirectory(prefix="pico-build-") as tmp:
        stage = Path(tmp) / "pico"
        stage.mkdir()
        stage_sources(stage, ref, dirty)
        for name in ("plugins", "assets"):
            (stage / name).mkdir(exist_ok=True)
        subprocess.run(composer + ["validate", "--strict", "--no-check-publish"], cwd=stage, env=environment, check=True)
        subprocess.run(composer + ["install", "--no-dev", "--prefer-dist", "--no-plugins", "--no-scripts",
                                   "--no-progress", "--optimize-autoloader"], cwd=stage, env=environment, check=True)
        subprocess.run(composer + ["check-platform-reqs", "--no-dev"], cwd=stage, env=environment, check=True)
        audit = subprocess.run(composer + ["audit", "--locked", "--no-dev", "--format=json"],
                               cwd=stage, env=environment, check=True, capture_output=True, text=True)
        # Generated developer CLI launchers are not needed by the web runtime.
        # Keep the YAML package itself, Composer metadata and every license intact.
        for relative in OMITTED_GENERATED_FILES:
            (stage / relative).unlink(missing_ok=True)
        bin_dir = stage / "vendor/bin"
        if bin_dir.is_dir() and not any(bin_dir.iterdir()):
            bin_dir.rmdir()
        write_json(stage / "dependency-audit.json", json.loads(audit.stdout))
        lock = json.loads((stage / "composer.lock").read_text(encoding="utf-8"))
        components = []
        for package in lock["packages"]:
            components.append({"type": "library", "name": package["name"], "version": package["version"],
                               "purl": f"pkg:composer/{package['name']}@{package['version'].lstrip('v')}",
                               "licenses": [{"license": {"id": value}} for value in package.get("license", [])],
                               "externalReferences": [{"type": "vcs", "url": package["source"]["url"]
                                                       + "#" + package["source"]["reference"]}]})
        write_json(stage / "sbom.cdx.json", {"bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1,
                                           "components": components})
        files = {p.relative_to(stage).as_posix(): sha256(p)
                 for p in sorted(stage.rglob("*"), key=lambda p: p.relative_to(stage).as_posix()) if p.is_file()}
        write_json(stage / "build-manifest.json", {
            "status": "experimental independent distribution",
            "distribution_version": distribution_version,
            "source_commit": ref, "source_date_epoch": epoch,
            "source_dirty": dirty,
            "omitted_generated_files": OMITTED_GENERATED_FILES,
            "lock_sha256": sha256(stage / "composer.lock"),
            "dependencies": [{"name": p["name"], "version": p["version"], "reference": p["source"]["reference"]}
                             for p in lock["packages"]],
            "files_sha256": files})
        # Text is normalized independent of Git's Windows checkout newline policy.
        # All maintained sources use LF; Composer distribution bytes stay untouched.
        for p in stage.rglob("*"):
            if p.is_file() and "vendor" not in p.relative_to(stage).parts:
                data = p.read_bytes()
                p.write_bytes(data.replace(b"\r\n", b"\n"))
        # Hashes must describe normalized source files.
        manifest = json.loads((stage / "build-manifest.json").read_text(encoding="utf-8"))
        manifest["lock_sha256"] = sha256(stage / "composer.lock")
        manifest["files_sha256"] = {p.relative_to(stage).as_posix(): sha256(p)
                                    for p in sorted(stage.rglob("*"), key=lambda p: p.relative_to(stage).as_posix())
                                    if p.is_file() and p.name != "build-manifest.json"}
        write_json(stage / "build-manifest.json", manifest)
        shutil.copytree(stage, target)
    entries = [target] + sorted(target.rglob("*"), key=lambda p: p.relative_to(target).as_posix())
    zip_path = output / "pico-revival-candidate.zip"
    import time
    zip_time = time.gmtime(max(epoch, 315532800))[:6]
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in entries:
            name = path.relative_to(output).as_posix() + ("/" if path.is_dir() else "")
            info = zipfile.ZipInfo(name, zip_time)
            info.create_system = 3
            info.external_attr = ((0o40755 if path.is_dir() else 0o100644) << 16)
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, b"" if path.is_dir() else path.read_bytes(), compresslevel=9)
    tar_path = output / "pico-revival-candidate.tar.gz"
    with tar_path.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=epoch, compresslevel=9) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as archive:
            for path in entries:
                info = archive.gettarinfo(str(path), arcname=path.relative_to(output).as_posix())
                info.uid = info.gid = 0
                info.uname = info.gname = ""
                info.mode = 0o755 if path.is_dir() else 0o644
                info.mtime = epoch
                if path.is_file():
                    with path.open("rb") as data:
                        archive.addfile(info, data)
                else:
                    archive.addfile(info)
    package_files = [p for p in target.rglob("*") if p.is_file()]
    metrics = {"distribution_version": distribution_version,
               "files": len(package_files), "extracted_bytes": sum(p.stat().st_size for p in package_files),
               "zip_bytes": zip_path.stat().st_size, "tar_gz_bytes": tar_path.stat().st_size,
               "dependencies": len(lock["packages"]), "archives_sha256": {
                   p.name: sha256(p) for p in (zip_path, tar_path)}}
    write_json(output / "metrics.json", metrics)
    (output / "SHA256SUMS").write_text("".join(f"{sha256(p)}  {p.name}\n" for p in (zip_path, tar_path)),
                                       encoding="utf-8", newline="\n")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--php", default="php")
    parser.add_argument("--composer", default="composer", help="Composer executable or absolute .phar path")
    parser.add_argument("--output", default=str(ROOT / "dist"))
    parser.add_argument("--allow-dirty", action="store_true", help="Mark a development archive as built from uncommitted files")
    build(parser.parse_args())
