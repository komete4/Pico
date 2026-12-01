#!/usr/bin/env python3
"""Prepare a fresh loopback CabrOS evaluation copy from a verified native ZIP. MIT."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


package = load("cabros_package", "scripts/build-cabros.py")
native = load("cabros_native_inputs", "scripts/build-lab.py")


def prepare(args):
    if not 1024 <= args.port <= 65535:
        raise SystemExit("Use an unprivileged loopback port")
    source = package.theme_inputs(args.allow_dirty)
    archive = Path(args.archive).resolve()
    digest = package.sha(archive.read_bytes())
    if digest != args.artifact_sha256.lower():
        raise SystemExit("Native archive SHA256 differs from --artifact-sha256")
    output = Path(args.output).resolve()
    if output.exists():
        raise SystemExit("Choose a fresh --output directory; existing previews are never overwritten")
    url = f"http://127.0.0.1:{args.port}/"
    profile = "manual" if args.profile == "native" else args.profile
    overlay = native.inputs.demo_inputs(ROOT / "cabros-demo" / profile, args.allow_dirty)
    manual = native.inputs.demo_inputs(ROOT / "demo-site", args.allow_dirty) if profile == "manual" else None
    with tempfile.TemporaryDirectory(prefix="pico-cabros-preview-") as temporary:
        stage = Path(temporary)
        native.inputs.unpack(archive, stage)
        if sorted(p.name for p in stage.iterdir()) != ["pico"]:
            raise SystemExit("Native archive must contain only pico/")
        site = stage / "pico"
        manifest = json.loads((site / "build-manifest.json").read_text(encoding="utf-8"))
        actual = native.tree(site)
        if set(actual) != set(manifest["files_sha256"]) | {"build-manifest.json"} or any(
                actual[name] != expected for name, expected in manifest["files_sha256"].items()):
            raise SystemExit("Native archive inventory or file hash mismatch")
        if manifest.get("source_dirty") and not args.allow_dirty:
            raise SystemExit("Use a clean native candidate")
        engine = {k: v for k, v in actual.items() if not k.startswith(("content/", "config/")) and k != "build-manifest.json"}
        # Both targets are inside the temporary directory allocated above.
        for name in ("content", "config"):
            target = site / name
            assert target.resolve().parent == site.resolve() and site.parent == stage
            if target.exists():
                shutil.rmtree(target)
        allowed = {"content": {".md"}, "config": {".yml", ".yaml"},
                   "assets": {".svg", ".png", ".jpg", ".jpeg", ".webp", ".avif", ".gif"}}
        for content_source in ([manual, overlay] if manual else [overlay]):
            for name, data in sorted(content_source["files"].items()):
                parts = Path(name).parts
                if parts[0] not in allowed:
                    continue
                if Path(name).suffix.lower() not in allowed[parts[0]] or any(p.startswith(".") for p in parts):
                    raise SystemExit("Unsupported preview source: " + name)
                path = site / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data.replace(b"\r\n", b"\n"))
        if manual and 'content/manual.md' not in overlay['files']:
            # Retain its title/body; distinguish the handbook hub from the new home.
            original_home = manual["files"]["content/index.md"].replace(b"\r\n", b"\n")
            if not original_home.startswith(b"---\n"):
                raise SystemExit("Original handbook home must have YAML front matter")
            original_home = original_home.replace(b"---\n", b"---\nNav: Manual completo\n", 1)
            (site / "content/manual.md").write_bytes(original_home)
        for name, data in source["files"].items():
            path = site / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        config_path = site / "config/config.yml"
        config = config_path.read_text(encoding="utf-8")
        config, count = re.subn(r"(?m)^base_url:.*$", "base_url: " + url, config)
        if count != 1:
            raise SystemExit("Profile must define exactly one base_url")
        if args.profile == "native":
            config, count = re.subn(r"(?m)^theme:.*$", "theme: default", config)
            if count != 1:
                raise SystemExit("Profile must define exactly one theme")
            # The native theme has no optional home.twig editorial layout. Its
            # welcome remains the unmodified real handbook home with one H1.
            (site / "content/index.md").write_bytes(manual["files"]["content/index.md"].replace(b"\r\n", b"\n"))
        config_path.write_text(config, encoding="utf-8", newline="\n")
        final_files = native.tree(site)
        if any(final_files.get(name) != value for name, value in engine.items()):
            raise SystemExit("Native engine or default theme changed")
        # Native manifest describes original bytes, so retain it outside the webroot.
        (site / "build-manifest.json").unlink()
        native.write_json(stage / "candidate-build-manifest.json", manifest)
        native.write_json(stage / "preview-manifest.json", {
            "status": "isolated local evaluation only", "profile": args.profile, "url": url,
            "native_archive_sha256": digest, "native_source_commit": manifest["source_commit"],
            "theme_source_commit": source["commit"], "theme_source_dirty": source["dirty"],
            "manual_source_commit": manual["commit"] if manual else None,
            "manual_original_pages": sum(n.startswith("content/") and n.endswith(".md") for n in manual["files"]) if manual else 0,
            "native_engine_preserved": True, "files_sha256": native.tree(site)})
        shutil.copyfile(ROOT / "scripts/preview.php", stage / "preview.php")
        if source != package.theme_inputs(args.allow_dirty):
            raise SystemExit("Theme changed during preview preparation")
        shutil.copytree(stage, output)
    php = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    command = [php, "-S", f"127.0.0.1:{args.port}", "-t", str(output / "pico"), str(output / "preview.php")]
    native.write_json(output / "start-command.json", command)
    print(json.dumps({"url": url, "profile": args.profile, "site": str(output / "pico"), "start_command": command}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True)
    parser.add_argument("--artifact-sha256", required=True)
    parser.add_argument("--profile", choices=["manual", "personal", "minimal", "native"], default="manual")
    parser.add_argument("--port", type=int, default=8086)
    parser.add_argument("--output", required=True)
    parser.add_argument("--php", default="php")
    parser.add_argument("--allow-dirty", action="store_true", help="Development inputs only")
    prepare(parser.parse_args())
