#!/usr/bin/env python3
"""Verify native/manual Compose preparation and rejected inputs without Docker. MIT."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PREPARE = ROOT / "deploy/compose/prepare.py"
spec = importlib.util.spec_from_file_location("pico_compose_prepare", PREPARE)
prepare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prepare)


def regression(args):
    checks = []
    manual_selection = None
    with tempfile.TemporaryDirectory(prefix="pico-compose-inputs-") as temporary:
        stage = Path(temporary)

        def run(archive, name, extra=(), error=None, sha=None):
            output = stage / name
            command = [sys.executable, str(PREPARE), "--archive", str(archive),
                       "--artifact-sha256", sha or hashlib.sha256(archive.read_bytes()).hexdigest(),
                       "--base-url", "http://127.0.0.1:8080/", "--output", str(output), *extra]
            result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
            if error:
                assert result.returncode != 0 and error in result.stderr, result.stdout + result.stderr
                assert not output.exists(), "Rejected input produced an installation directory"
            else:
                assert result.returncode == 0, result.stdout + result.stderr
            checks.append(name)
            return output

        archives = {"native": Path(args.native).resolve(), "manual": Path(args.manual).resolve()}
        for profile, archive in archives.items():
            output = run(archive, profile)
            repeat = run(archive, profile + "-repeat")
            assert prepare.archive_tools.tree(output) == prepare.archive_tools.tree(repeat)
            info = json.loads((output / "installation.json").read_text(encoding="utf-8"))
            assert info["profile"] == profile and len(info["runtime_packages"]) == 7
            assert info["candidate_archive_sha256"] == hashlib.sha256(archive.read_bytes()).hexdigest()
            compose = (output / "compose.yaml").read_text(encoding="utf-8")
            assert "PICO_SOURCE_COMMIT: " + info["candidate_source_commit"] in compose
            assert "PICO_ARTIFACT_SHA256: " + info["candidate_archive_sha256"] in compose
            assert "PICO_DEMO_SHA256: " + info["initial_data_sha256"] in compose
            coolify = (output / "coolify-compose.yaml").read_text(encoding="utf-8")
            assert coolify == prepare.coolify_variant(compose, 8080)
            assert "    ports:" not in coolify and '    expose:\n      - "8080"' in coolify
            assert coolify.count("${PICO_INSTALLATION_DIR:?required}") == 5
            assert info["initial_data_files_sha256"] == prepare.archive_tools.tree(output / "data")
            assert "base_url: 'http://127.0.0.1:8080/'" in (output / "data/config/config.yml").read_text(encoding="utf-8")
            assert "rewrite_url: true" in (output / "data/config/config.yml").read_text(encoding="utf-8")
            assert info["config_override"]["rewrite_url"] is True
            assert info["config_override"]["installed_sha256"] == info["initial_data_files_sha256"]["config/config.yml"]
            assert not (output / "context/pico/build-manifest.json").exists()
            for name in prepare.DATA_DIRS:
                assert (output / "data" / name).is_dir()
                assert list((output / "context/pico" / name).iterdir()) == []
            # Contexts never contain Markdown/config/theme data or any live destination.
            assert not list((output / "context/pico").rglob("index.md"))
            assert b"pico.gks.es" not in (output / "context/apache.conf").read_bytes()
            if profile == "manual":
                with zipfile.ZipFile(archive) as source:
                    package = json.loads(source.read("lab-manifest.json"))
                selected_theme = package["selected_theme"]
                assert selected_theme in ("lab", "cabros"), "Unexpected manual theme"
                config = (output / "data/config/config.yml").read_text(encoding="utf-8")
                assert re.search(r"(?m)^theme:[ \t]*" + re.escape(selected_theme) + r"[ \t]*$", config)
                assert (output / "data/themes" / selected_theme / "index.twig").is_file()
                assert (output / "data/themes/default/style.css").is_file()
                markdown_pages = len(list((output / "data/content").rglob("*.md")))
                if package.get("selected_profile") == "editorial":
                    assert selected_theme == "cabros" and markdown_pages == 71
                    assert not (output / "data/themes/lab").exists()
                    assert package["overlay_source_dirty"] is False
                    assert sum(name.startswith("content/") and name.endswith(".md")
                               for name in package["overlay_files_sha256"]) == 14
                manual_selection = {"theme": selected_theme,
                                    "selected_profile": package.get("selected_profile", "manual"),
                                    "markdown_pages": markdown_pages, "native_default_preserved": True}
            before = prepare.archive_tools.tree(output)
            result = subprocess.run([sys.executable, str(PREPARE), "--archive", str(archive),
                                     "--artifact-sha256", info["candidate_archive_sha256"],
                                     "--base-url", info["base_url"], "--output", str(output)], capture_output=True)
            assert result.returncode != 0 and b"never overwritten" in result.stderr
            assert before == prepare.archive_tools.tree(output)
            checks.append(profile + "-existing-output-preserved")
        native = archives["native"]
        run(native, "wrong-sha", sha="0" * 64, error="ZIP SHA256 differs")
        run(native, "unsafe-url", extra=("--base-url", "https://example.com/subpath/"), error="root URL")
        run(native, "unsafe-port", extra=("--port", "65536"), error="--port")

        def altered(name, transform=None, added=None):
            target = stage / (name + ".zip")
            with zipfile.ZipFile(native) as source, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as dest:
                for entry in source.infolist():
                    data = source.read(entry)
                    if transform:
                        data = transform(entry.filename, data)
                    dest.writestr(entry, data)
                if added:
                    dest.writestr(*added)
            return target

        dirty = altered("dirty", lambda name, data: json.dumps(dict(json.loads(data), source_dirty=True)).encode()
                        if name == "pico/build-manifest.json" else data)
        run(dirty, "dirty-input", error="clean committed")
        tampered = altered("tampered", lambda name, data: data + b"\nTampered\n" if name == "pico/content/index.md" else data)
        run(tampered, "tampered-input", error="file hash mismatch")
        traversal = altered("traversal", added=("../escape.txt", b"rejected"))
        run(traversal, "path-traversal", error="Unsafe or duplicate")
        link_info = zipfile.ZipInfo("pico/content/linked.md")
        link_info.create_system = 3
        link_info.external_attr = (stat.S_IFLNK | 0o777) << 16
        linked = altered("linked", added=(link_info, b"../../secret"))
        run(linked, "symlink-input", error="links and special")
    evidence = {"status": "passed; no Docker daemon or remote host used", "checks": checks,
                "manual_selection": manual_selection,
                "archives": {name: {"archive": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
                             for name, path in archives.items()}}
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    prepare.archive_tools.write_json(output, evidence)
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", required=True)
    parser.add_argument("--manual", required=True)
    parser.add_argument("--output", default="artifacts/compose-inputs.json")
    regression(parser.parse_args())
