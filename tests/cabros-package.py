#!/usr/bin/env python3
"""Install an actual optional theme ZIP into fresh and existing Pico copies. MIT."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load("cabros_test_native", "scripts/build-lab.py")


def check(args):
    archive = Path(args.archive).resolve()
    native = Path(args.native_archive).resolve()
    with zipfile.ZipFile(archive) as source:
        names = source.namelist()
        assert len(names) == len(set(names)), "Duplicate theme ZIP entries"
        assert all(not PurePosixPath(n).is_absolute() and ".." not in PurePosixPath(n).parts
                   and "\\" not in n and (n.startswith("themes/cabros/") or n == "cabros-manifest.json")
                   for n in names), "Unexpected package path"
        assert all((info.external_attr >> 16) & 0o170000 == 0o100000 for info in source.infolist()), "Non-file entry"
        manifest = json.loads(source.read("cabros-manifest.json"))
        assert manifest["api_version"] == 4 and manifest["theme"] == "cabros"
        assert set(names) == set(manifest["files_sha256"]) | {"cabros-manifest.json"}, "Theme inventory differs"
        files = {name: source.read(name) for name in manifest["files_sha256"]}
        assert all(hashlib.sha256(data).hexdigest() == manifest["files_sha256"][name] for name, data in files.items())
        scripts = {name for name in files if Path(name).suffix.lower() == ".js"}
        assert scripts == {"themes/cabros/appearance.js"}, scripts
        assert not any(Path(name).suffix.lower() in {".woff", ".woff2", ".php"} for name in files)
        assert b"Copyright (c) 2012 Dev7studios Ltd" in files["themes/cabros/LICENSE.md"]
    results = []
    with tempfile.TemporaryDirectory(prefix="pico-cabros-package-test-") as temporary:
        temporary = Path(temporary)
        for profile in ("fresh", "existing"):
            target = temporary / profile
            builder.inputs.unpack(native, target)
            site = target / "pico"
            native_manifest = json.loads((site / "build-manifest.json").read_text(encoding="utf-8"))
            before = builder.tree(site)
            assert set(before) == set(native_manifest["files_sha256"]) | {"build-manifest.json"}
            assert all(before[name] == digest for name, digest in native_manifest["files_sha256"].items())
            assert not any(name.startswith("themes/cabros/") for name in before), "Theme leaked into minimum engine ZIP"
            if profile == "existing":
                (site / "content/index.md").write_text(
                    "---\nTitle: Existing notebook\nAuthor: Demo author\n---\n\n# Existing notebook.\n\nKeep these words.\n",
                    encoding="utf-8")
                (site / "assets/keep.txt").write_text("Existing public asset\n", encoding="utf-8")
            existing = builder.tree(site)
            for name, data in files.items():
                destination = site / name
                assert not destination.exists(), "Installing the optional theme would overwrite existing files"
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(data)
            installed = builder.tree(site)
            assert all(installed[name] == digest for name, digest in existing.items()), "Installation changed existing site bytes"
            # Selection uses the ordinary config switch, not an engine mutation.
            config = site / "config/config.yml"
            text, count = re.subn(r"(?m)^theme:.*$", "theme: cabros", config.read_text(encoding="utf-8"))
            assert count == 1
            config.write_text(text, encoding="utf-8", newline="\n")
            php = r'''
require $argv[1] . '/vendor/autoload.php';
$_SERVER['REQUEST_URI'] = '/';
$_SERVER['SCRIPT_NAME'] = '/index.php';
$_SERVER['QUERY_STRING'] = '';
$pico = new Pico($argv[1], 'config/', 'plugins/', 'themes/');
echo $pico->run();
'''
            result = subprocess.run([args.php, "-d", "display_errors=1", "-r", php, str(site)],
                                    capture_output=True, text=True, check=True)
            assert "themes/cabros/style.css" in result.stdout, result.stdout[:500]
            scripts = re.findall(r"<script\b[^>]*>", result.stdout, re.IGNORECASE)
            assert len(scripts) == 1 and re.fullmatch(
                r'<script src="[^"]*/themes/cabros/appearance\.js">', scripts[0]), scripts
            assert not re.search(r"(?:Warning|Deprecated|Fatal error|Parse error):", result.stdout + result.stderr)
            assert not result.stderr, result.stderr
            if profile == "existing":
                assert "Existing notebook." in result.stdout and "Keep these words." in result.stdout
            results.append({"profile": profile, "installed": True, "existing_files_preserved": True,
                            "rendered_from_archive": True, "minimum_engine_excludes_theme": True})
    report = {"status": "passed", "theme_archive_sha256": builder.digest(archive.read_bytes()),
              "native_archive_sha256": builder.digest(native.read_bytes()),
              "theme_source_commit": manifest["source_commit"], "theme_source_dirty": manifest["source_dirty"],
              "theme_files": len(files), "profiles": results}
    if args.output:
        destination = Path(args.output).resolve()
        destination.parent.mkdir(parents=True, exist_ok=True)
        builder.write_json(destination, report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True)
    parser.add_argument("--native-archive", required=True)
    parser.add_argument("--php", default="php")
    parser.add_argument("--output")
    check(parser.parse_args())
