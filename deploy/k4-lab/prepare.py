#!/usr/bin/env python3
"""Prepare a local, reviewable Coolify build context; never connect or deploy. MIT."""
import argparse
import gzip
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import tarfile
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE_IMAGE = "php:8.4.28-apache-bookworm@sha256:4920870fe522bc33b79781364545992d5a2c7f2a80ae06ff3ac657c486f2b8fb"
TEXT_SUFFIXES = {".md", ".yml", ".yaml", ".twig", ".css", ".svg", ".txt", ".php", ".ini"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def tree(root):
    return {p.relative_to(root).as_posix(): digest(p.read_bytes())
            for p in sorted(root.rglob("*"), key=lambda p: p.relative_to(root).as_posix()) if p.is_file()}


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def demo_inputs(demo, allow_dirty):
    repository = ROOT.resolve()
    if ".." in demo.parts:
        raise SystemExit("Demo path must not contain parent traversals")
    if not demo.resolve().is_relative_to(repository) or demo.resolve() == repository:
        raise SystemExit("Demo must be a directory inside this repository")
    for path in (demo, *demo.parents):
        if path.is_symlink() or path.is_junction():
            raise SystemExit("Demo symlinks/junctions are not supported")
        if path.resolve() == repository:
            break
    demo = demo.resolve()
    relative = demo.relative_to(repository).as_posix()
    source_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repository, text=True).strip()
    status = subprocess.check_output(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all", "--", relative], cwd=repository)
    dirty = bool(status)
    if dirty and not allow_dirty:
        raise SystemExit("Demo source has uncommitted changes; commit it or use --allow-dirty for local testing only")
    source = {}
    if dirty:
        # Tracked files and non-ignored untracked files only; never enumerate with rglob.
        names = subprocess.check_output(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", relative], cwd=repository).split(b"\0")
        staged = subprocess.check_output(["git", "ls-files", "--stage", "-z", "--", relative], cwd=repository).split(b"\0")
        modes = {entry.split(b"\t", 1)[1].decode("utf-8"): entry.split(b" ", 1)[0]
                 for entry in staged if entry}
        for name in sorted(set(names)):
            if not name:
                continue
            name = name.decode("utf-8")
            path = repository / name
            for component in (path, *path.parents):
                if component.is_symlink() or component.is_junction():
                    raise SystemExit("Demo symlinks/junctions are not supported")
                if component == demo:
                    break
            if modes.get(name) in (b"120000", b"160000"):
                raise SystemExit("Demo symlinks/submodules are not supported")
            if path.is_file():
                source[path.relative_to(demo).as_posix()] = path.read_bytes()
    else:
        entries = subprocess.check_output(["git", "ls-tree", "-r", "-z", source_commit, "--", relative], cwd=repository).split(b"\0")
        for entry in entries:
            if not entry:
                continue
            metadata, raw_name = entry.split(b"\t", 1)
            mode = metadata.split(b" ", 1)[0]
            if mode not in (b"100644", b"100755"):
                raise SystemExit("Demo symlinks/submodules are not supported")
            name = raw_name.decode("utf-8")
            path = repository / name
            for component in (path, *path.parents):
                if component.is_symlink() or component.is_junction():
                    raise SystemExit("Demo symlinks/junctions are not supported")
                if component == demo:
                    break
            source[path.relative_to(demo).as_posix()] = subprocess.check_output(
                ["git", "show", source_commit + ":" + name], cwd=repository)
    for required in ("config/config.yml", "content/index.md", "content/404.md"):
        if required not in source:
            raise SystemExit("Demo requires versioned config/config.yml, content/index.md and content/404.md")
    return {"commit": source_commit, "dirty": dirty, "files": source}


def unpack(archive, output):
    def destination(name):
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or "\\" in name:
            raise RuntimeError("Unsafe archive path")
        target = output.joinpath(*path.parts)
        if not target.resolve().is_relative_to(output.resolve()):
            raise RuntimeError("Archive escaped output directory")
        return target
    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as source:
            for info in source.infolist():
                target = destination(info.filename)
                if info.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(source.read(info))
    else:
        with tarfile.open(archive) as source:
            for info in source.getmembers():
                target = destination(info.name)
                if info.isdir():
                    target.mkdir(parents=True, exist_ok=True)
                elif info.isfile():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(source.extractfile(info).read())
                else:
                    raise RuntimeError("Links/devices are not accepted in candidate archives")


def prepare(args):
    archive = Path(args.archive).resolve()
    demo = Path(args.demo).absolute()
    output = Path(args.output).resolve()
    artifact_sha = digest(archive.read_bytes())
    if artifact_sha != args.artifact_sha256.lower():
        raise SystemExit("Candidate archive SHA256 does not match the reviewed value")
    if output.exists():
        raise SystemExit("Choose a fresh output directory; existing paths are never removed")
    demo_before = demo_inputs(demo, args.allow_dirty)
    php = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    with tempfile.TemporaryDirectory(prefix="pico-k4-prepare-") as temporary:
        temporary = Path(temporary)
        unpack(archive, temporary)
        site = temporary / "pico"
        manifest = json.loads((site / "build-manifest.json").read_text(encoding="utf-8"))
        if not re.fullmatch(r"[0-9a-f]{40}", manifest.get("source_commit", "")):
            raise RuntimeError("Candidate source commit is not a full Git SHA")
        if manifest.get("source_dirty") and not args.allow_dirty:
            raise SystemExit("Deployment inputs must use a clean committed candidate; --allow-dirty is local testing only")
        actual = tree(site)
        if set(actual) != set(manifest["files_sha256"]) | {"build-manifest.json"}:
            raise RuntimeError("Candidate file inventory does not match its manifest")
        for name, expected in manifest["files_sha256"].items():
            if actual[name] != expected:
                raise RuntimeError("Candidate file hash mismatch: " + name)
        lock = json.loads((site / "composer.lock").read_text(encoding="utf-8"))
        if len(lock["packages"]) != 7:
            raise RuntimeError("This deployment profile expects the reviewed seven-package runtime")
        original_runtime = {name: value for name, value in actual.items() if name.startswith(("vendor/", "lib/"))}
        normalized_demo = {}
        # Replace sample content/config; preserve native themes/default for shared CSS.
        for name in ("content", "config"):
            target = site / name
            if target.exists():
                assert target.resolve().parent == site.resolve() and site.parent == temporary
                shutil.rmtree(target)
        for name, original_data in sorted(demo_before["files"].items()):
            relative = PurePosixPath(name)
            if relative.parts[0] not in ("content", "config", "themes", "assets"):
                continue
            if relative.parts[:2] == ("themes", "default"):
                raise RuntimeError("Demo must preserve the candidate's native default theme")
            data = original_data.replace(b"\r\n", b"\n") if relative.suffix.lower() in TEXT_SUFFIXES else original_data
            target = site.joinpath(*relative.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            normalized_demo[relative.as_posix()] = digest(data)
        subprocess.run([php, str(HERE / "validate-config.php"), str(site)], check=True)
        after = tree(site)
        assert original_runtime == {name: value for name, value in after.items() if name.startswith(("vendor/", "lib/"))}
        assert demo_before == demo_inputs(demo, args.allow_dirty), "Demo source changed during preparation"
        demo_sha = digest(json.dumps(normalized_demo, sort_keys=True, separators=(",", ":")).encode())
        context = output / "context"
        context.mkdir(parents=True)
        # Preserve the original candidate manifest outside the HTTP document root.
        (site / "build-manifest.json").unlink()
        shutil.copytree(site, context / "pico")
        write_json(context / "candidate-build-manifest.json", manifest)
        provenance = {
            "status": "prepared locally for review; no K4 connection or deployment performed",
            "public_url": "https://pico.gks.es/", "base_image": BASE_IMAGE,
            "candidate_source_commit": manifest["source_commit"], "candidate_source_dirty": bool(manifest.get("source_dirty")),
            "candidate_archive": archive.name, "candidate_archive_sha256": artifact_sha,
            "source_date_epoch": manifest["source_date_epoch"], "demo_tree_sha256": demo_sha,
            "demo_source_commit": demo_before["commit"], "demo_source_dirty": demo_before["dirty"],
            "demo_files_sha256": normalized_demo, "webroot_files_sha256": tree(context / "pico"),
            "runtime_packages": [{"name": p["name"], "version": p["version"]} for p in lock["packages"]],
            "runtime_policy": {"user": "33:33", "read_only": True, "internal_port": 8080,
                               "host_ports": [], "persistent_mounts": [], "tls": "existing Coolify proxy, not changed by this bundle"},
        }
        write_json(context / "provenance.json", provenance)
        replacements = {"SOURCE_SHORT": manifest["source_commit"][:12], "ARTIFACT_SHORT": artifact_sha[:12],
                        "DEMO_SHORT": demo_sha[:12], "SOURCE_COMMIT": manifest["source_commit"],
                        "ARTIFACT_SHA256": artifact_sha, "DEMO_SHA256": demo_sha}
        for name in ("Dockerfile", "apache.conf", "php.ini", "healthcheck.php", ".dockerignore", "compose.yaml"):
            text = (HERE / name).read_text(encoding="utf-8")
            if name == "compose.yaml":
                for token, value in replacements.items():
                    text = text.replace(token, value)
            (context / name).write_text(text, encoding="utf-8", newline="\n")
        image = "pico-k4-lab:" + manifest["source_commit"][:12] + "-" + artifact_sha[:12] + "-" + demo_sha[:12]
        write_json(context / "build-command.json", ["docker", "build", "--tag", image,
                   "--build-arg", "PICO_SOURCE_COMMIT=" + manifest["source_commit"],
                   "--build-arg", "PICO_ARTIFACT_SHA256=" + artifact_sha,
                   "--build-arg", "PICO_DEMO_SHA256=" + demo_sha, "."])
    bundle = output / "pico-k4-lab-context.tar.gz"
    with bundle.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb",
                                               mtime=manifest["source_date_epoch"], compresslevel=9) as compressed:
        with tarfile.open(fileobj=compressed, mode="w", format=tarfile.USTAR_FORMAT) as target:
            for path in [context] + sorted(context.rglob("*"), key=lambda p: p.relative_to(context).as_posix()):
                info = target.gettarinfo(str(path), arcname=path.relative_to(output).as_posix())
                info.uid = info.gid = 0
                info.uname = info.gname = ""
                info.mode, info.mtime = (0o755 if path.is_dir() else 0o644), manifest["source_date_epoch"]
                if path.is_file():
                    with path.open("rb") as data:
                        target.addfile(info, data)
                else:
                    target.addfile(info)
    review = {"status": provenance["status"], "public_url": provenance["public_url"],
              "candidate_source_commit": manifest["source_commit"], "candidate_source_dirty": provenance["candidate_source_dirty"],
              "candidate_archive_sha256": artifact_sha, "demo_tree_sha256": demo_sha,
              "demo_source_commit": demo_before["commit"], "demo_source_dirty": demo_before["dirty"],
              "context_archive_sha256": digest(bundle.read_bytes()), "base_image": BASE_IMAGE,
              "image_reference": image,
              "context_files_sha256": tree(context)}
    write_json(output / "review.json", review)
    print(json.dumps({name: review[name] for name in review if name != "context_files_sha256"}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True)
    parser.add_argument("--artifact-sha256", required=True)
    parser.add_argument("--demo", default=str(ROOT / "demo-site"))
    parser.add_argument("--php", default="php")
    parser.add_argument("--output", default=str(ROOT / "artifacts/k4-lab"))
    parser.add_argument("--allow-dirty", action="store_true", help="Allow dirty candidate/demo inputs for local development only; never approval-ready")
    prepare(parser.parse_args())
