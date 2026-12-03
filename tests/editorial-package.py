#!/usr/bin/env python3
"""Check the real editorial ZIP, source composition and byte repeatability. MIT."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import socket
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("editorial_manual", ROOT / "tests/manual-site.py")
manual = importlib.util.module_from_spec(spec)
spec.loader.exec_module(manual)
builder = manual.builder


def native_llms_404(archive, temporary, php):
    destination = temporary / "native"
    builder.inputs.unpack(archive, destination)
    site = destination / "pico"
    assert not (site / "llms.txt").exists(), "Native Pico must not ship Pico Lab's index"
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    with (temporary / "native-php.log").open("w+", encoding="utf-8") as log:
        server = subprocess.Popen([php, "-S", f"127.0.0.1:{port}", "-t", str(site),
                                   str(ROOT / "scripts/preview.php")], stdout=log, stderr=log)
        try:
            for attempt in range(80):
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}/llms.txt", timeout=2):
                        raise AssertionError("Missing native llms.txt returned success")
                except urllib.error.HTTPError as response:
                    with response:
                        assert response.code == 404
                        assert response.headers.get_content_type() == "text/plain"
                        assert response.read() == b"Not found"
                    return True
                except (OSError, urllib.error.URLError):
                    assert server.poll() is None, "Native preview exited before responding"
                    time.sleep(.1)
            raise AssertionError("Native preview did not start")
        finally:
            server.terminate()
            server.wait(timeout=15)


def check(args):
    archive = Path(args.archive).resolve()
    native_archive = Path(args.native_archive).resolve()
    php = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    native_sha = builder.digest(native_archive.read_bytes())
    with tempfile.TemporaryDirectory(prefix="pico-editorial-package-") as temporary:
        stage = Path(temporary)
        unpacked = stage / "unpacked"
        builder.inputs.unpack(archive, unpacked)
        manifest = json.loads((unpacked / "lab-manifest.json").read_text(encoding="utf-8"))
        actual = builder.tree(unpacked)
        assert set(actual) == set(manifest["files_sha256"]) | {"lab-manifest.json"}, "Editorial inventory mismatch"
        assert all(actual[name] == sha for name, sha in manifest["files_sha256"].items()), "Editorial file hash mismatch"
        assert manifest["selected_profile"] == "editorial" and manifest["selected_theme"] == "cabros"
        assert manifest["candidate_archive_sha256"] == native_sha
        assert "](LEEME.md)" in (unpacked / "README.md").read_text(encoding="utf-8")
        assert (unpacked / "LEEME.md").is_file(), "The packaged Spanish guide link must resolve"
        source = builder.inputs.demo_inputs(ROOT / "demo-site", args.allow_dirty)
        overlay = builder.inputs.demo_inputs(ROOT / "cabros-demo/manual", args.allow_dirty)
        assert manifest["overlay_source_commit"] == overlay["commit"]
        assert manifest["overlay_source_dirty"] == overlay["dirty"]
        published_overlay = {name: builder.digest(data.replace(b"\r\n", b"\n"))
                             for name, data in overlay["files"].items()
                             if name.startswith(("content/", "config/", "assets/")) or name == "llms.txt"}
        assert manifest["overlay_files_sha256"] == published_overlay
        assert manifest["overlay_tree_sha256"] == builder.digest(
            json.dumps(published_overlay, sort_keys=True, separators=(",", ":")).encode())
        assert manifest["native_engine_preserved"]
        site = unpacked / "pico"
        llms_bytes = (site / "llms.txt").read_bytes()
        llms_text = llms_bytes.decode("utf-8")
        assert llms_bytes == overlay["files"]["llms.txt"].replace(b"\r\n", b"\n")
        assert len(llms_bytes) < 2048 and llms_text.startswith("# Pico Revival")
        assert len(re.findall(r"(?m)^# ", llms_text)) == 1 and "```" not in llms_text
        llms_links = re.findall(r"(?m)^- \[[^\]]+\]\((https://[^\s)]+)\)", llms_text)
        guide_links = {
            "https://pico.gks.es/?en%2Finstall": "en",
            "https://pico.gks.es/?en%2Flearn%2Ffirst-page": "en",
            "https://pico.gks.es/?instalar": "es",
            "https://pico.gks.es/?aprender%2Fprimera-pagina": "es",
        }
        assert set(llms_links) == set(guide_links) | {
            "https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1"}
        assert len(llms_links) == 5
        native_missing_index = native_llms_404(native_archive, stage, php)
        with zipfile.ZipFile(native_archive) as native:
            original = json.loads(native.read("pico/build-manifest.json"))
            assert original == json.loads((unpacked / "candidate-build-manifest.json").read_text(encoding="utf-8"))
            engine_files = [name for name in native.namelist() if not name.endswith("/")
                            and not name.startswith(("pico/content/", "pico/config/"))
                            and name != "pico/build-manifest.json"]
            for name in engine_files:
                assert (unpacked / name).read_bytes() == native.read(name), ("Native bytes changed", name)
        expected_content = {name: data.replace(b"\r\n", b"\n")
                            for content in (source, overlay) for name, data in content["files"].items()
                            if name.startswith("content/")}
        content_files = {"content/" + path.relative_to(site / "content").as_posix(): path.read_bytes()
                         for path in (site / "content").rglob("*.md")}
        assert len(content_files) == 71 and content_files == expected_content, "Editorial is the exact 71-source union"
        # Like prepare-cabros-demo, the editorial profile installs CabrOS without
        # copying the unused Lab presentation into the site.
        assert not (site / "themes/lab").exists()
        yaml = manual.read_yaml(site, php)
        config, pages = yaml["config"], yaml["pages"]
        assert config["base_url"] == "https://example.com/" and config["rewrite_url"] is False
        assert config["theme"] == "cabros" and config["language"] == "es"
        assert config["debug"] is False and config["twig_config"]["autoescape"] == "html"
        locales = config["cabros"]["locales"]
        assert locales["en"]["top_links"] == [{"page": "manual", "label": "Handbook"}, {"page": "en/project", "label": "Project"}]
        assert locales["es"]["top_links"] == [{"page": "manual-es", "label": "Manual"}, {"page": "proyecto", "label": "Proyecto"}]
        assert locales["en"]["home_label"] == "Home" and locales["es"]["home_label"] == "Inicio"
        overlay_ids = [name.removeprefix("content/").removesuffix(".md")
                       for name in overlay["files"] if name.startswith("content/") and name.endswith(".md")]
        assert len(overlay_ids) == 14
        pairs = set()
        for identifier in overlay_ids:
            meta = pages[identifier + ".md"]
            language = meta["Language"]
            assert language in ("en", "es") and meta["Translations"][language] == identifier
            other = "es" if language == "en" else "en"
            counterpart = meta["Translations"][other]
            paired = pages[counterpart + ".md"]
            assert paired["Language"] == other and paired["Translations"] == meta["Translations"]
            pairs.add(tuple(sorted(meta["Translations"].items())))
        assert len(pairs) == 7
        assert pages["index.md"]["Template"] == pages["es.md"]["Template"] == "home"
        assert "Template" not in pages["manual.md"] and "Template" not in pages["manual-es.md"]
        assert pages["manual.md"]["Translations"] == {"en": "manual", "es": "manual-es"}
        assert [row["value"] for row in pages["index.md"]["Stats"]] == ["509 KiB", ".md", "0", "MIT"]
        assert [row["label"] for row in pages["index.md"]["Stats"]] == ["Native ZIP", "Markdown content", "Databases", "Open-source license"]
        assert [row["label"] for row in pages["es.md"]["Stats"]] == ["ZIP nativo", "Contenido Markdown", "Bases de datos", "Licencia de código abierto"]
        report_url = "https://pagespeed.web.dev/analysis/https-pico-gks-es/kp21jhftac8kzpum3iaynh?form_factor=desktop"
        for name, labels, portable in [
            ("index.md", ["Performance", "Accessibility", "Best practices", "SEO"], "take your content with you by copying the folder"),
            ("es.md", ["Rendimiento", "Accesibilidad", "Buenas prácticas", "SEO"], "llévate el contenido copiando la carpeta"),
        ]:
            meta = pages[name]
            assert portable in meta["Deck"]
            assert [score["label"] for score in meta["BridgeScores"]] == labels
            assert [score["value"] for score in meta["BridgeScores"]] == [100] * 4
            assert meta["BridgeLink"] == report_url and "2026" in meta["BridgeLinkLabel"]
        original_config = (site / "config/config.yml").read_bytes()
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        base = f"http://127.0.0.1:{port}/"
        config_text = re.sub(r"(?m)^base_url:.*$", "base_url: " + base, original_config.decode("utf-8"))
        (site / "config/config.yml").write_text(config_text, encoding="utf-8", newline="\n")
        log_path = stage / "php.log"
        with log_path.open("w+", encoding="utf-8") as log:
            server = subprocess.Popen([php, "-S", f"127.0.0.1:{port}", "-t", str(site), str(ROOT / "scripts/preview.php")],
                                      stdout=log, stderr=log)
            try:
                for attempt in range(80):
                    try:
                        urllib.request.urlopen(base, timeout=2).close()
                        break
                    except (OSError, urllib.error.URLError):
                        if server.poll() is not None:
                            raise RuntimeError(log_path.read_text(encoding="utf-8"))
                        time.sleep(.1)
                else:
                    raise RuntimeError("Editorial preview did not start")
                with urllib.request.urlopen(base + "llms.txt", timeout=10) as response:
                    assert response.status == 200 and response.headers.get_content_type() == "text/plain"
                    assert response.read() == llms_bytes, "Serve the exact packaged Markdown, not HTML"
                for public_url, language in guide_links.items():
                    local_url = base + public_url.removeprefix("https://pico.gks.es/")
                    with urllib.request.urlopen(local_url, timeout=10) as response:
                        assert response.status == 200
                        body = response.read().decode("utf-8")
                    assert re.search(r'<html\s+lang="' + language + '"', body), public_url
                    assert manual.Document(body).canonical == [local_url], public_url
                for identifier, language in [("index", "en"), ("es", "es"), ("manual", "en"), ("manual-es", "es")]:
                    url = base + ("" if identifier == "index" else "?" + identifier)
                    with urllib.request.urlopen(url, timeout=10) as response:
                        body = response.read().decode("utf-8")
                        assert response.status == 200
                    parsed = manual.Document(body)
                    assert parsed.h1 == 1 and parsed.scripts == [base + "themes/cabros/appearance.js"] and not parsed.unsafe, identifier
                    assert re.search(r'<html\s+lang="' + language + '"', body), identifier
                    assert ('class="home"' in body) == (identifier in ("index", "es")), identifier
                    if identifier in ("index", "es"):
                        assert 'class="home-scores"' in body and body.count('class="score-scale"') == 4
                        assert report_url in body and pages[identifier + ".md"]["BridgeLinkLabel"] in body
                    assert len(parsed.canonical) == 1 and parsed.canonical[0] == url, identifier
            finally:
                server.terminate()
                server.wait(timeout=15)
                (site / "config/config.yml").write_bytes(original_config)
        assert not any(term in log_path.read_text(encoding="utf-8") for term in ("Fatal error:", "Warning:", "Deprecated:"))
        assert actual == builder.tree(unpacked), "HTTP checks changed packaged bytes"
        repeat = stage / "repeat"
        command = ["python", str(ROOT / "scripts/build-lab.py"), "--archive", str(native_archive),
                   "--artifact-sha256", native_sha, "--theme", "cabros", "--editorial",
                   "--php", php, "--output", str(repeat)]
        if args.allow_dirty:
            command.append("--allow-dirty")
        subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8")
        assert archive.read_bytes() == (repeat / "pico-lab-manual.zip").read_bytes(), "Editorial ZIP is not byte reproducible"
        repeat_metrics = json.loads((repeat / "metrics.json").read_text(encoding="utf-8"))
        for key in ("selected_profile", "overlay_source_commit", "overlay_source_dirty", "overlay_files_sha256", "overlay_tree_sha256"):
            assert repeat_metrics[key] == manifest[key], key
        bad_output = stage / "wrong-theme"
        rejected = subprocess.run(["python", str(ROOT / "scripts/build-lab.py"), "--archive", str(native_archive),
                                   "--artifact-sha256", native_sha, "--theme", "lab", "--editorial", "--output", str(bad_output)],
                                  cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        assert rejected.returncode and "--editorial requires --theme cabros" in rejected.stderr
        assert not bad_output.exists(), "Wrong-theme rejection created an output"
        report = {"status": "pass", "archive_sha256": builder.digest(archive.read_bytes()),
                  "native_archive_sha256": native_sha, "markdown_pages": 71, "overlay_markdown_pages": 14,
                  "overlay_translation_pairs": 7, "editorial_http_checks": 4,
                  "llms_sha256": builder.digest(llms_bytes), "llms_bytes": len(llms_bytes),
                  "llms_http_status": 200, "llms_content_type": "text/plain",
                  "llms_guide_links": guide_links, "native_llms_404": native_missing_index,
                  "native_files_preserved": len(engine_files), "byte_reproducible": True,
                  "wrong_theme_rejected": True, "selected_profile": "editorial",
                  "builder_source_dirty": manifest["builder_source_dirty"],
                  "overlay_source_commit": manifest["overlay_source_commit"],
                  "overlay_source_dirty": manifest["overlay_source_dirty"],
                  "limits": ["Package/loopback regression only; no human usability or deployment result"]}
        if args.output:
            output = Path(args.output)
            output.parent.mkdir(parents=True, exist_ok=True)
            builder.write_json(output, report)
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, help="Actual editorial manual ZIP")
    parser.add_argument("--native-archive", required=True)
    parser.add_argument("--php", default="php")
    parser.add_argument("--output")
    parser.add_argument("--allow-dirty", action="store_true", help="Development inputs only")
    check(parser.parse_args())
