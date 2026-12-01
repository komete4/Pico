#!/usr/bin/env python3
"""Real preview routing and canonical directory-alias protections. MIT."""
import argparse
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
import urllib.parse

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = b"PICO_PREVIEW_PRIVATE_ALIAS_SENTINEL"
OUTSIDE = b"PICO_PREVIEW_OUTSIDE_ALIAS_SENTINEL"
PUBLIC = b"PICO_PREVIEW_PUBLIC_ALIAS_SENTINEL"
PAGE = b"PICO_PREVIEW_NESTED_PAGE_SENTINEL"
ENCODED_PAGE = b"PICO_PREVIEW_ENCODED_PAGE_SENTINEL"


def link_directory(target, alias):
    if os.name == "nt":
        quote = lambda value: "'" + str(value).replace("'", "''") + "'"
        command = "New-Item -ItemType Junction -Path " + quote(alias) + " -Target " + quote(target)
        command += " -ErrorAction Stop | Out-Null"
        subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
                       check=True, capture_output=True, text=True)
    else:
        alias.symlink_to(target, target_is_directory=True)


def main(args):
    source = Path(args.site).resolve()
    if not (source / "index.php").is_file() or not (source / "vendor/autoload.php").is_file():
        raise SystemExit("--site must be an assembled installation with real dependencies")
    php = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    with tempfile.TemporaryDirectory(prefix="pico-preview-paths-") as temporary:
        root = Path(temporary)
        site = root / "pico"
        shutil.copytree(source, site)
        (site / "content/preview-private.txt").write_bytes(PRIVATE)
        nested = site / "content/preview-routes"
        nested.mkdir()
        (nested / "chapter.md").write_text("---\nTitle: Preview chapter\n---\n\n" + PAGE.decode() + "\n", encoding="utf-8")
        encoded_route = "preview-routes/caf\u00e9 & equals=proof"
        (site / "content" / (encoded_route + ".md")).write_text(
            "---\nTitle: Encoded preview chapter\n---\n\n" + ENCODED_PAGE.decode() + "\n", encoding="utf-8")
        public = site / "assets/preview-public"
        public.mkdir()
        (public / "probe.txt").write_bytes(PUBLIC)
        outside = root / "outside"
        outside.mkdir()
        (outside / "probe.txt").write_bytes(OUTSIDE)
        aliases = []
        try:
            for target, alias in ((site / "content", site / "assets/preview-private"),
                                  (outside, site / "assets/preview-outside"),
                                  (public, site / "assets/preview-alias")):
                link_directory(target, alias)
                aliases.append(alias)
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", 0))
                port = probe.getsockname()[1]
            url = f"http://127.0.0.1:{port}/"
            config = site / "config/config.yml"
            config.write_text(re.sub(r"(?m)^base_url:.*$", "base_url: " + url,
                                     config.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
            log_path = root / "server.log"
            with log_path.open("w+") as log:
                server = subprocess.Popen([php, "-S", f"127.0.0.1:{port}", "-t", str(site),
                                           str(ROOT / "scripts/preview.php")], stdout=log, stderr=log)
                try:
                    def request(route, status, marker=None):
                        try:
                            response = urllib.request.urlopen(url + route, timeout=10)
                        except urllib.error.HTTPError as error:
                            response = error
                        with response:
                            body = response.read()
                            assert response.status == status, (route, response.status, body[:500])
                            assert PRIVATE not in body and OUTSIDE not in body, (route, "private alias disclosed")
                            if marker is not None:
                                assert marker in body, (route, "expected public content missing")
                            assert not any(value in body for value in (b"Warning:", b"Fatal error:", b"Deprecated:"))
                    for attempt in range(50):
                        if server.poll() is not None:
                            raise RuntimeError(log_path.read_text())
                        try:
                            request("", 200)
                            break
                        except (OSError, urllib.error.URLError):
                            time.sleep(.1)
                    else:
                        raise RuntimeError("Preview server did not start")
                    request("content/preview-private.txt", 403)
                    request("assets/preview-private/preview-private.txt", 403)
                    request("assets/preview-outside/probe.txt", 403)
                    request("assets/preview-public/probe.txt", 200, PUBLIC)
                    request("assets/preview-alias/probe.txt", 200, PUBLIC)
                    request("themes/default/style.css", 200, b"color-scheme")
                    # The native package uses rewrite_url: false. A direct path
                    # must select the page, rather than silently rendering home.
                    request("?preview-routes/chapter", 200, PAGE)
                    request("preview-routes/chapter", 200, PAGE)
                    request("preview-routes/chapter?tracking=preview", 200, PAGE)
                    request("?preview-routes/missing", 404)
                    request("preview-routes/missing", 404)
                    request("preview-routes/missing?tracking=preview", 404)
                    request("index.php?preview-routes/chapter", 200, PAGE)
                    # Preserve Pico's explicit query-route precedence.
                    request("preview-routes/missing?preview-routes/chapter", 200, PAGE)
                    request("preview-routes/chapter?preview-routes/missing", 404)
                    encoded = urllib.parse.quote(encoded_route, safe="/")
                    request("?" + encoded, 200, ENCODED_PAGE)
                    request(encoded, 200, ENCODED_PAGE)
                    request(encoded.replace("/", "%2F"), 200, ENCODED_PAGE)
                    request("config/config.yml", 403)
                    request("content/index.md", 403)
                    request("vendor/autoload.php", 403)
                    request("lib/Pico.php", 403)
                    request("themes/default/index.twig", 403)
                    # Publishers may supply these optional static documents without PHP/plugins.
                    (site / "llms.txt").write_bytes(b"# Local fixture\n\n[Home](./)\n")
                    (site / "sitemap.xml").write_bytes(b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"/>')
                    request("llms.txt", 200, b"# Local fixture")
                    request("sitemap.xml", 200, b"<urlset")
                    # The root crawler-file exception must not expose an alias target.
                    # File symlinks need elevated privileges on Windows; Linux CI covers this.
                    if os.name != "nt":
                        robots = site / "robots.txt"
                        original = robots.read_bytes()
                        robots.unlink()
                        try:
                            robots.symlink_to(site / "content/preview-private.txt")
                            request("robots.txt", 403)
                        finally:
                            robots.unlink()
                            robots.write_bytes(original)
                finally:
                    server.terminate()
                    server.wait(timeout=10)
            assert not any(value in log_path.read_text() for value in ("Warning:", "Fatal error:", "Deprecated:"))
        finally:
            # Remove junctions explicitly before TemporaryDirectory's recursive cleanup.
            for alias in reversed(aliases):
                os.rmdir(alias) if os.name == "nt" else alias.unlink()
    print("PASS preview HTTP: direct/query/encoded routes and real 404s; private/outside aliases denied; public alias preserved; root crawler alias denied on Linux")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", required=True, help="Prepared package tree; copied into an isolated temporary directory")
    parser.add_argument("--php", default="php")
    main(parser.parse_args())
