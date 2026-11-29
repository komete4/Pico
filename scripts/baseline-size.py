#!/usr/bin/env python3
"""Measure an explicitly assembled historical Pico installation, without publishing. MIT."""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tarfile
import tempfile
import time
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BASELINE = "da78ecc3177e9435191ff100a63aa298ad27c22d"
SOURCES = {
    "theme": ("picocms/pico-theme", "fbee9f7eb7400d2e04428ae38c24027d094e1e80"),
    "deprecated": ("picocms/pico-deprecated", "0edf3854590adb264635b61aa758968351a9e273"),
    "starter": ("picocms/pico-composer", "ae051cd4602d7e08c7450740f8e655ffb2517535"),
}
PINNED = {
    "erusev/parsedown": "1.7.4",
    "erusev/parsedown-extra": "0.8.1",
    "symfony/yaml": "5.4.57",
    "twig/twig": "3.31.1",
    "symfony/deprecation-contracts": "3.8.1",
    "symfony/polyfill-ctype": "1.37.0",
    "symfony/polyfill-mbstring": "1.43.3",
    "picocms/composer-installer": "2.0.1",
}


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unpack_source(repo, ref, target):
    request = urllib.request.Request(f"https://api.github.com/repos/{repo}/zipball/{ref}",
                                     headers={"User-Agent": "Pico-revival-baseline-measurement"})
    data = urllib.request.urlopen(request, timeout=60).read()
    with zipfile.ZipFile(io.BytesIO(data)) as source:
        for info in source.infolist():
            relative = Path(*Path(info.filename).parts[1:])
            if not relative.parts:
                continue
            dest = target / relative
            if not dest.resolve().is_relative_to(target.resolve()):
                raise RuntimeError("Unexpected source archive path")
            if info.is_dir():
                dest.mkdir(parents=True, exist_ok=True)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(source.read(info))
    return hashlib.sha256(data).hexdigest()


def archives(target, output, epoch):
    entries = [target] + sorted(target.rglob("*"))
    zip_path = output / "pico-historical-baseline.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in entries:
            info = zipfile.ZipInfo(path.relative_to(output).as_posix() + ("/" if path.is_dir() else ""),
                                   time.gmtime(max(epoch, 315532800))[:6])
            info.create_system = 3
            info.external_attr = ((0o40755 if path.is_dir() else 0o100644) << 16)
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, b"" if path.is_dir() else path.read_bytes(), compresslevel=9)
    tar_path = output / "pico-historical-baseline.tar.gz"
    with tar_path.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw,
                                                 mtime=epoch, compresslevel=9) as gz:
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
    return zip_path, tar_path


def smoke(target, php):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    # Keep logs outside the measured tree, and use the unmodified historical entry point.
    with tempfile.TemporaryFile() as log:
        server = subprocess.Popen([php, "-S", f"127.0.0.1:{port}", "-t", str(target)], stdout=log, stderr=log)
        try:
            for _ in range(50):
                if server.poll() is not None:
                    raise RuntimeError("Historical PHP preview stopped")
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=10) as response:
                        body = response.read().decode("utf-8")
                        assert response.status == 200 and "Welcome to Pico" in body
                        assert "Fatal error:" not in body
                        return {"status": response.status, "assertion": "Welcome to Pico rendered through original entry point, API 3 theme and PicoDeprecated"}
                except OSError:
                    time.sleep(.1)
            raise RuntimeError("Historical HTTP preview not ready")
        finally:
            server.terminate()
            server.wait(timeout=10)


def build(args):
    php = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    composer = [php, str(Path(args.composer).resolve())] if args.composer.endswith(".phar") else [args.composer]
    output = Path(args.output).resolve()
    if output.exists():
        raise SystemExit("Choose a fresh output directory; existing paths are never removed")
    output.mkdir(parents=True)
    build_root = ROOT / ".build"
    build_root.mkdir(exist_ok=True)
    epoch = int(subprocess.check_output(["git", "show", "-s", "--format=%ct", BASELINE], cwd=ROOT, text=True).strip())
    evidence = {"core": {"repository": "picocms/Pico", "commit": BASELINE}}
    with tempfile.TemporaryDirectory(prefix="baseline-size-", dir=build_root) as temporary:
        temp = Path(temporary).resolve()
        assert temp.parent == build_root.resolve() and temp.name.startswith("baseline-size-")
        core = temp / "core"
        core.mkdir()
        exported = subprocess.check_output(["git", "archive", "--format=tar", BASELINE], cwd=ROOT)
        with tarfile.open(fileobj=io.BytesIO(exported)) as source:
            source.extractall(core, filter="data")
        for name, (repo, ref) in SOURCES.items():
            digest = unpack_source(repo, ref, temp / name)
            evidence[name] = {"repository": repo, "commit": ref, "download_zip_sha256": digest}
        stage = temp / "starter"
        original = json.loads((stage / "composer.json").read_text())
        manifest = json.loads(json.dumps(original))
        manifest["repositories"] = [
            {"type": "path", "url": "../" + name,
             "options": {"symlink": False, "versions": {package: "3.0.x-dev"}}}
            for name, package in (("core", "picocms/pico"), ("theme", "picocms/pico-theme"),
                                  ("deprecated", "picocms/pico-deprecated"))]
        manifest["require"].update(PINNED)
        for package in ("picocms/pico", "picocms/pico-theme", "picocms/pico-deprecated"):
            manifest["require"][package] = "3.0.x-dev"
        manifest.update({"minimum-stability": "dev", "prefer-stable": True})
        write_json(stage / "composer.json", manifest)
        environment = dict(os.environ, COMPOSER_NO_INTERACTION="1")
        subprocess.run(composer + ["install", "--no-dev", "--prefer-dist", "--optimize-autoloader",
                                   "--no-progress"], cwd=stage, env=environment, check=True)
        subprocess.run(composer + ["check-platform-reqs", "--no-dev"], cwd=stage, env=environment, check=True)
        audit = subprocess.run(composer + ["audit", "--locked", "--no-dev", "--format=json"],
                               cwd=stage, env=environment, capture_output=True, text=True, check=True)
        lock = json.loads((stage / "composer.lock").read_text())
        # Retain the exact installing lock outside the distribution before restoring the
        # historical project's published constraints, as upstream build.sh did.
        shutil.copyfile(stage / "composer.lock", output / "install-composer.lock")
        for name in ("README.md", "CONTRIBUTING.md", "CHANGELOG.md", "SECURITY.md"):
            shutil.copyfile(core / name, stage / name)
        shutil.copyfile(core / "index.php.dist", stage / "index.php")
        shutil.copyfile(core / ".htaccess", stage / ".htaccess")
        vendor_core = stage / "vendor/picocms/pico"
        for name in ("index.php", "index.php.dist"):
            (vendor_core / name).unlink(missing_ok=True)
        original.update({"minimum-stability": "dev", "prefer-stable": True})
        write_json(stage / "composer.json", original)
        for name in ("assets", "content", "plugins", "themes"):
            (stage / name).mkdir(exist_ok=True)
        http = smoke(stage, php)
        target = output / "pico"
        shutil.copytree(stage, target)
    zip_path, tar_path = archives(target, output, epoch)
    files = [p for p in target.rglob("*") if p.is_file()]
    dependencies = [{"name": p["name"], "version": p["version"], "reference": p.get("source", {}).get("reference")}
                    for p in lock["packages"]]
    metrics = {
        "status": "measured historical composition, not a release or security claim",
        "assembly_script": "scripts/baseline-size.py", "baseline_commit": BASELINE,
        "source_date_epoch": epoch, "sources": evidence,
        "runtime": subprocess.check_output([php, "-r", "echo PHP_VERSION;"], text=True),
        "composer": subprocess.check_output(composer + ["--version", "--no-ansi"], text=True).strip(),
        "files": len(files), "extracted_bytes": sum(p.stat().st_size for p in files),
        "zip_bytes": zip_path.stat().st_size, "tar_gz_bytes": tar_path.stat().st_size,
        "dependencies": len(dependencies), "external_dependencies_excluding_core": len(dependencies) - 1,
        "external_runtime_dependencies_excluding_core_and_installer": len(dependencies) - 2,
        "resolved_packages": dependencies, "audit": json.loads(audit.stdout), "http_smoke": http,
        "install_lock_sha256": sha256(output / "install-composer.lock"),
        "archives_sha256": {p.name: sha256(p) for p in (zip_path, tar_path)},
        "scope": ["Actual pinned upstream core, default API 3 theme, PicoDeprecated and Composer 2 installer",
                  "Production Composer install, no dev packages, optimized autoloader; original parser pair retained",
                  "Core/runtime assets included from exported core archive inside vendor, root entry point and protections copied explicitly",
                  "Historical project constraints restored after installation; resulting distributed lock content hash is stale as in historical script",
                  "Explicit assembly comparable in installed purpose; not a byte-for-byte reproduction of a past published release",
                  "Archive encoding uses the same Python ZIP9/USTAR+gzip9 policy as scripts/build-dist.py"]}
    write_json(output / "metrics.json", metrics)
    artifact = ROOT / "artifacts/baseline-dist-metrics.json"
    artifact.parent.mkdir(exist_ok=True)
    write_json(artifact, metrics)
    print(json.dumps({k: metrics[k] for k in ("files", "extracted_bytes", "zip_bytes", "tar_gz_bytes", "dependencies")}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--php", default="php")
    parser.add_argument("--composer", default="composer")
    parser.add_argument("--output", default=str(ROOT / ".tools/baseline-dist"))
    build(parser.parse_args())
