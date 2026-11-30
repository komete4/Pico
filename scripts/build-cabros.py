#!/usr/bin/env python3
"""Build the optional, reproducible API 4 CabrOS theme ZIP. MIT."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "themes/cabros/"
TEXT = {".twig", ".css", ".yml", ".yaml", ".md", ".txt"}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def theme_inputs(allow_dirty=False):
    commit = git("rev-parse", "HEAD").decode().strip()
    dirty = bool(git("status", "--porcelain=v1", "--untracked-files=all"))
    if dirty and not allow_dirty:
        raise SystemExit("Use a clean committed checkout; --allow-dirty is for development only")
    names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", PREFIX).split(b"\0") if dirty else [
        entry.split(b"\t", 1)[1] for entry in git("ls-tree", "-r", "-z", commit, "--", PREFIX).split(b"\0") if entry]
    modes = {}
    for entry in git("ls-files", "--stage", "-z", "--", PREFIX).split(b"\0"):
        if entry:
            metadata, name = entry.split(b"\t", 1)
            modes[name] = metadata.split(b" ", 1)[0]
    files = {}
    for raw in sorted(set(names)):
        if not raw:
            continue
        name = raw.decode("utf-8")
        path = ROOT / name
        relative = path.relative_to(ROOT)
        if not name.startswith(PREFIX) or path.suffix.lower() not in TEXT:
            raise SystemExit("Unexpected theme file: " + name)
        if any(part.startswith(".") for part in relative.parts):
            raise SystemExit("Hidden theme files are not package inputs")
        for component in (path, *path.parents):
            if component.is_symlink() or component.is_junction():
                raise SystemExit("Theme symlinks and junctions are not accepted")
            if component == ROOT:
                break
        if modes.get(raw) in (b"120000", b"160000"):
            raise SystemExit("Theme symlinks and submodules are not accepted")
        if dirty and not path.is_file():
            continue
        data = path.read_bytes() if dirty else git("show", commit + ":" + name)
        files[name] = data.replace(b"\r\n", b"\n")
    for required in ("index.twig", "home.twig", "navigation.twig", "content.twig", "style.css", "pico-theme.yml", "README.md", "LICENSE.md"):
        if PREFIX + required not in files:
            raise SystemExit("Theme requires " + required)
    return {"commit": commit, "dirty": dirty, "files": files}


def build(args):
    source = theme_inputs(args.allow_dirty)
    output = Path(args.output).resolve()
    if output.exists():
        raise SystemExit("Choose a fresh --output directory; existing paths are never overwritten")
    epoch = int(git("show", "-s", "--format=%ct", source["commit"]).decode())
    manifest = {"status": "optional experimental theme; no release or deployment",
                "theme": "cabros", "api_version": 4, "source_commit": source["commit"],
                "source_dirty": source["dirty"], "source_date_epoch": epoch,
                "files_sha256": {name: sha(data) for name, data in source["files"].items()}}
    files = dict(source["files"])
    files["cabros-manifest.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    if theme_inputs(args.allow_dirty) != source:
        raise SystemExit("Theme changed during build; retry after editing finishes")
    output.mkdir(parents=True)
    for name, data in files.items():
        path = output / "unpacked" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    archive = output / "pico-theme-cabros.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as target:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, time.gmtime(max(epoch, 315532800))[:6])
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            target.writestr(info, data, compresslevel=9)
    theme = source["files"]
    metrics = {"archive": archive.name, "archive_sha256": sha(archive.read_bytes()),
               "zip_bytes": archive.stat().st_size, "theme_files": len(theme),
               "theme_bytes": sum(map(len, theme.values())),
               "css_bytes": sum(len(v) for k, v in theme.items() if k.endswith(".css")),
               "twig_bytes": sum(len(v) for k, v in theme.items() if k.endswith(".twig")),
               "new_runtime_dependencies": 0,
               "source_commit": source["commit"], "source_dirty": source["dirty"]}
    (output / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8", newline="\n")
    (output / "SHA256SUMS").write_text(f"{metrics['archive_sha256']}  {archive.name}\n", encoding="utf-8", newline="\n")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(ROOT / "artifacts/cabros-theme"))
    parser.add_argument("--allow-dirty", action="store_true", help="Development inputs only; records source_dirty:true")
    build(parser.parse_args())
