#!/usr/bin/env python3
"""Exercise the actual ZIP/tar installation, manifest, publishing and rollback. MIT."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import socket
import subprocess
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
import urllib.robotparser
import zipfile


def check_archive(archive, php, router=None):
    with tempfile.TemporaryDirectory(prefix="pico-install-") as temp:
        root = Path(temp)
        if zipfile.is_zipfile(archive):
            with zipfile.ZipFile(archive) as package:
                package.extractall(root)
        else:
            with tarfile.open(archive) as package:
                package.extractall(root, filter="data")
        site = root / "pico"
        manifest = json.loads((site / "build-manifest.json").read_text())
        actual_files = {p.relative_to(site).as_posix() for p in site.rglob("*") if p.is_file()}
        assert actual_files == set(manifest["files_sha256"]) | {"build-manifest.json"}
        for name, expected in manifest["files_sha256"].items():
            assert hashlib.sha256((site / name).read_bytes()).hexdigest() == expected, name
        assert len(json.loads((site / "sbom.cdx.json").read_text())["components"]) == 7
        assert not any((site / name).exists() for name in (".git", "tests", ".github", ".tools"))
        assert not (site / "vendor/bin").exists()
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        url = f"http://127.0.0.1:{port}/"
        config = site / "config/config.yml"
        config.write_text(re.sub(r"(?m)^base_url:.*$", "base_url: " + url, config.read_text()), newline="\n")
        log_path = root / "server.log"
        with log_path.open("w+") as log:
            command = [php, "-S", f"127.0.0.1:{port}", "-t", str(site)]
            if router:
                command.append(str(Path(router).resolve()))
            server = subprocess.Popen(command,
                                      stdout=log, stderr=log)
            try:
                def request(route, status, text, content_type=None):
                    try:
                        response = urllib.request.urlopen(url + route, timeout=10)
                    except urllib.error.HTTPError as error:
                        response = error
                    with response:
                        body = response.read().decode("utf-8")
                        assert response.status == status, (route, response.status, body)
                        assert text in body, (route, text, body)
                        if content_type:
                            assert response.headers.get('Content-Type', '').split(';', 1)[0].strip().lower() == content_type, (route, response.headers)
                        assert not any(term in body for term in ("Fatal error:", "Warning:", "Deprecated:"))
                        return body
                for attempt in range(50):
                    if server.poll() is not None:
                        raise RuntimeError(log_path.read_text())
                    try:
                        request("", 200, "A small home for your words.")
                        break
                    except (OSError, urllib.error.URLError):
                        time.sleep(.1)
                else:
                    raise RuntimeError("Preview server did not start")
                request("?about", 200, "Your first page, in three steps.")
                request("?markdown", 200, "A little Markdown goes a long way.")
                request("?missing", 404, "Page not found")
                request("?404", 404, "Page not found")
                request("themes/default/style.css", 200, "color-scheme")
                robots = request("robots.txt", 200, "User-agent: *", "text/plain")
                policy = urllib.robotparser.RobotFileParser()
                policy.parse(robots.splitlines())
                assert policy.can_fetch("Googlebot", url + "?about"), "Public indexing policy changed"
                page = site / "content/hello.md"
                page.write_bytes((Path(__file__).resolve().parents[1] / 'examples/publishing/hello.md').read_bytes())
                body = request("?hello", 200, "<strong>Works.</strong>")
                assert "Hello &amp; Café" in body and 'href="' + url + '?hello"' in body
                nested = site / 'content/notes/a-small-day.md'
                nested.parent.mkdir()
                nested.write_bytes((Path(__file__).resolve().parents[1] / 'examples/publishing/notes/a-small-day.md').read_bytes())
                nested_body = request('?notes/a-small-day', 200, '<h1>A small day</h1>')
                assert 'href="' + url + '?hello"' in nested_body
                (site / "content/0.md").write_text('---\nTitle: Zero\n---\n\n# Zero page\n')
                request("?0", 200, "<h1>Zero page</h1>")
                home = site / "content/index.md"
                backup = home.read_bytes()
                home.write_text('---\nTitle: Upgrade preview\n---\n\n# Changed site\n')
                request("", 200, "<h1>Changed site</h1>")
                home.write_bytes(backup)
                request("", 200, "A small home for your words.")
                if router:
                    request("llms.txt", 404, "Not found", "text/plain")
                    request("sitemap.xml", 404, "Not found", "text/plain")
                    for private in ("content/index.md", "config/config.yml", "vendor/autoload.php",
                                    "themes/default/index.twig", ".git/config", "composer.json"):
                        request(private, 403, "Private file")
            finally:
                server.terminate()
                server.wait(timeout=10)
        log_text = log_path.read_text()
        assert not any(term in log_text for term in ("Fatal error:", "Warning:", "Deprecated:")), log_text
        print(f"PASS {Path(archive).name}: complete hashes/SBOM, clean install, crawler documents, HTTP publishing and rollback")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", nargs="+")
    parser.add_argument("--php", default="php")
    parser.add_argument("--router", help="Also exercise the optional local-only preview router")
    args = parser.parse_args()
    for name in args.archives:
        check_archive(name, args.php, args.router)
