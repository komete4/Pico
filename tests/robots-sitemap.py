#!/usr/bin/env python3
"""Exercise optional PicoRobots on a verified beta copy, with live Markdown edits. MIT.

Default: --archive BETA.zip --php php --output receipt.json starts one preview
process for both URL modes. For an isolated external server, first --prepare
NEW_DIRECTORY --archive BETA.zip, start the server on NEW_DIRECTORY/pico, then
--site NEW_DIRECTORY/pico --base-url http://127.0.0.1:PORT/ --profile apache.
Only disposable sites created by this script are accepted for external tests.
"""
import argparse
import hashlib
from html.parser import HTMLParser
import importlib.util
import ipaddress
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import tempfile
import time
from urllib.parse import quote, urlsplit
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PUBLISHED_SHA256 = "d7b859648a19dc108c164652e0559ae23f7468f5bb223bb1d54b7a75d726f811"
PUBLISHED_COMMIT = "1c9f353265ce14dcf42542e1afa43c612c9d66a1"
MARKER = ".pico-sitemap-disposable-test.json"
PREFIX = "robots-acceptance"
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
spec = importlib.util.spec_from_file_location("pico_sitemap_unpack", ROOT / "deploy/k4-lab/prepare.py")
inputs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inputs)


class Navigation(HTMLParser):
    def __init__(self, body):
        super().__init__(convert_charrefs=True)
        self.depth, self.links = 0, []
        self.feed(body)

    def handle_starttag(self, tag, attributes):
        if tag == "nav":
            self.depth += 1
        if tag == "a" and self.depth:
            href = dict(attributes).get("href")
            if href:
                self.links.append(href)

    def handle_endtag(self, tag):
        if tag == "nav":
            self.depth -= 1


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def prepare(archive, expected, target):
    assert re.fullmatch(r"[0-9a-f]{64}", expected), "An explicit SHA-256 is required"
    assert sha(archive) == expected, "Archive SHA-256 differs; nothing extracted"
    assert not target.exists(), "Preparation target must be new; no existing tree is replaced"
    target.mkdir(parents=True)
    inputs.unpack(archive, target)
    site = target / "pico"
    manifest = json.loads((site / "build-manifest.json").read_text(encoding="utf-8"))
    actual = inputs.tree(site)
    assert set(actual) == set(manifest["files_sha256"]) | {"build-manifest.json"}
    assert all(actual[name] == value for name, value in manifest["files_sha256"].items()), "Native manifest differs"
    if expected == PUBLISHED_SHA256:
        assert manifest["source_commit"] == PUBLISHED_COMMIT
    plugin = ROOT / "plugins/PicoRobots"
    assert (plugin / "PicoRobots.php").is_file(), "Optional plugin source is missing"
    destination = site / "plugins/PicoRobots"
    assert not destination.exists(), "The native package must not already contain the optional plugin"
    shutil.copytree(plugin, destination)
    # Test the integration routing, without rebuilding/changing the frozen beta.
    (site / ".htaccess").write_bytes((ROOT / ".htaccess").read_bytes())
    receipt = {"archive_sha256": expected, "native_source_commit": manifest["source_commit"],
               "published_beta": expected == PUBLISHED_SHA256,
               "plugin_files_sha256": inputs.tree(destination),
               "htaccess_sha256": sha(site / ".htaccess"),
               "preview_router_sha256": sha(ROOT / "scripts/preview.php")}
    write_json(site / MARKER, receipt)
    return site, receipt


class Fixtures:
    """Restore only explicitly tracked files, never delete an arbitrary tree."""
    def __init__(self, site):
        self.site = site.resolve()
        self.before = {}
        self.directories = set()

    def path(self, relative):
        path = self.site / relative
        assert path.resolve().is_relative_to(self.site), "Fixture escaped disposable site"
        return path

    def write(self, relative, data, must_be_new=False):
        path = self.path(relative)
        if path not in self.before:
            if must_be_new:
                assert not path.exists(), ("Refusing fixture collision", relative)
            self.before[path] = path.read_bytes() if path.exists() else None
        parent = path.parent
        while parent != self.site and not parent.exists():
            self.directories.add(parent)
            parent = parent.parent
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)
        return path

    def remove(self, relative):
        path = self.path(relative)
        assert path in self.before, "Only this test's files may be removed"
        path.unlink(missing_ok=True)

    def restore(self):
        for path, data in reversed(tuple(self.before.items())):
            assert path.resolve().is_relative_to(self.site)
            if data is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(data)
        for path in sorted(self.directories, key=lambda p: len(p.parts), reverse=True):
            assert path.resolve().is_relative_to(self.site)
            if path.exists() and not any(path.iterdir()):
                path.rmdir()


def page(title, extra="", text="PICO_SITEMAP_PUBLIC"):
    return f"---\nTitle: {title}\nDescription: Synthetic sitemap acceptance page\n{extra}---\n\n# {title}\n\n{text}\n"


def canonical(base, identifier, rewrite):
    if identifier == "index":
        identifier = ""
    elif identifier.endswith("/index"):
        identifier = identifier[:-6]
    return base + ((quote(identifier, safe="/") if rewrite else "?" + quote(identifier, safe="")) if identifier else "")


def check_site(site, base, profile, process=None):
    parsed_base = urlsplit(base)
    assert parsed_base.scheme == "http" and not parsed_base.username and not parsed_base.password
    assert parsed_base.hostname and ipaddress.ip_address(parsed_base.hostname).is_loopback, "Only literal loopback URLs are accepted"
    assert parsed_base.path == "/" and not parsed_base.query and not parsed_base.fragment, "Root-mount profile only"
    assert base.endswith("/")
    marker = json.loads((site / MARKER).read_text(encoding="utf-8"))
    assert marker["archive_sha256"] and marker["native_source_commit"]
    assert inputs.tree(site / "plugins/PicoRobots") == marker["plugin_files_sha256"], "Prepared plugin bytes changed"
    assert sha(site / ".htaccess") == marker["htaccess_sha256"]
    original_config = (site / "config/config.yml").read_bytes()
    original_robots = (site / "robots.txt").read_bytes()
    original_tree = inputs.tree(site)
    assert not (site / "sitemap.xml").exists(), "Use a fresh disposable copy; no owner file is replaced"
    for candidate in (site / "content").rglob(PREFIX + "*"):
        raise AssertionError(("Fixture namespace already exists", str(candidate)))
    fixtures = Fixtures(site)
    requests, phases = [], []
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def request(route, expected=200, headers=None):
        if process is not None:
            assert process.poll() is None, "The same preview process must remain alive"
        try:
            response = opener.open(urllib.request.Request(base + route, headers=headers or {}), timeout=10)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            data = response.read()
            content_type = response.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
            requests.append({"route": route, "status": response.status, "content_type": content_type})
            allowed = expected if isinstance(expected, (set, tuple)) else (expected,)
            assert response.status in allowed, (profile, route, response.status, allowed, data[:500])
            assert not any(term in data for term in (b"Fatal error:", b"Warning:", b"Deprecated:", b"Stack trace:", b"<?php")), (route, data[:500])
            return data, content_type

    def config(rewrite, enabled):
        text = original_config.decode("utf-8")
        assert not re.search(r"(?m)^PicoRobots(?:\.|:)", text), "Prepared config must have no existing PicoRobots settings"
        text, base_count = re.subn(r"(?m)^base_url:.*$", "base_url: " + base, text)
        rewrite_value = "~" if rewrite is None else str(rewrite).lower()
        text, rewrite_count = re.subn(r"(?m)^rewrite_url:.*$", "rewrite_url: " + rewrite_value, text)
        assert base_count == 1 and rewrite_count == 1
        if enabled is not None:
            text += "\nPicoRobots:\n    enabled: " + str(enabled).lower() + "\n"
        fixtures.write("config/config.yml", text)

    public = ["index", "about", "markdown", PREFIX + "/en/index", PREFIX + "/es/index",
              PREFIX + "/en/only", PREFIX + "/es/solo", PREFIX + "/nested/café & equals=proof",
              PREFIX + "/conflict/index"]
    excluded = [PREFIX + "/hidden", PREFIX + "/noindex", PREFIX + "/sitemap-false",
                PREFIX + "/plugin-private", PREFIX + "/yaml-broken", PREFIX + "/404", "_" + PREFIX + "-private"]

    def sitemap(rewrite, expected_ids, phase, route="sitemap.xml", headers=None):
        data, content_type = request(route, headers=headers)
        assert content_type in ("application/xml", "text/xml"), (route, content_type)
        xml = ET.fromstring(data)
        assert xml.tag == NS + "urlset", xml.tag
        nodes = xml.findall(NS + "url")
        urls = [node.findtext(NS + "loc") for node in nodes]
        assert all(isinstance(value, str) and value for value in urls)
        assert len(urls) == len(set(urls)), ("Duplicate canonical URL", urls)
        expected_urls = {canonical(base, identifier, rewrite) for identifier in expected_ids}
        assert set(urls) == expected_urls, {"profile": profile, "phase": phase, "missing": sorted(expected_urls - set(urls)), "unexpected": sorted(set(urls) - expected_urls)}
        assert not any(canonical(base, identifier, rewrite) in urls for identifier in excluded)
        for url in urls:
            assert url.startswith(base)
            request(url[len(base):])
        phases.append({"mode": "rewrite" if rewrite else "query", "phase": phase,
                       "urls": sorted(urls), "xml_sha256": hashlib.sha256(data).hexdigest(),
                       "server_pid": process.pid if process else None})
        return data

    try:
        config(False, None)
        request("", 200)
        fixtures.write("content/sitemap.xml.md", page("Not an XML document", text="PICO_SITEMAP_ROUTE_SPOOF"), must_be_new=True)
        spoof_body, spoof_type = request("sitemap.xml", 404)
        assert b"PICO_SITEMAP_ROUTE_SPOOF" not in spoof_body and b"<!doctype" not in spoof_body.lower()
        assert spoof_type == "text/plain", ("Disabled root endpoint must fail closed", spoof_type)
        fixtures.remove("content/sitemap.xml.md")
        request("sitemap.xml", 404)
        request("?sitemap.xml", 404)
        for identifier in public[3:]:
            extra = ""
            if identifier.endswith("en/index"):
                extra = "Language: en\nTranslations: {es: '" + PREFIX + "/es'}\n"
            elif identifier.endswith("es/index"):
                extra = "Language: es\nTranslations: {en: '" + PREFIX + "/en'}\n"
            elif "/es/" in identifier:
                extra = "Language: es\n"
            fixtures.write("content/" + identifier + ".md", page(identifier, extra), must_be_new=True)
        fixtures.write("content/" + PREFIX + "/conflict.md", page("Inaccessible conflict", text="PICO_INACCESSIBLE_CONFLICT"), must_be_new=True)
        for identifier, extra in [(PREFIX + "/hidden", "Hidden: true\n"),
                                  (PREFIX + "/noindex", "Robots: 'NoIndex, FOLLOW'\n"),
                                  (PREFIX + "/sitemap-false", "Sitemap: false\n"),
                                  (PREFIX + "/plugin-private", ""),
                                  (PREFIX + "/404", ""), ("_" + PREFIX + "-private", "")]:
            fixtures.write("content/" + identifier + ".md", page(identifier, extra), must_be_new=True)
        fixtures.write("content/" + PREFIX + "/yaml-broken.md", "---\nTitle: [broken\n---\n", must_be_new=True)
        # A separate access-control-style plugin removes a page after PicoRobots'
        # onPagesLoaded hook would run, and duplicates another canonical URL.
        # This checks final public inventory and deduplication rather than only
        # relying on PicoRobots' own metadata filters.
        fixtures.write("plugins/RobotsSitemapProbe/RobotsSitemapProbe.php", """<?php
class RobotsSitemapProbe extends AbstractPicoPlugin {
    public const API_VERSION = 4;
    public function onPagesLoaded(array &$pages): void {
        unset($pages['robots-acceptance/plugin-private']);
        if (isset($pages['robots-acceptance/en/index'])) {
            $pages['robots-acceptance/duplicate'] = $pages['robots-acceptance/en/index'];
            $pages['robots-acceptance/duplicate']['id'] = 'robots-acceptance/duplicate';
            $pages['robots-acceptance/foreign'] = $pages['robots-acceptance/en/index'];
            $pages['robots-acceptance/foreign']['id'] = 'robots-acceptance/foreign';
            $pages['robots-acceptance/foreign']['url'] = 'https://outside.example.test/foreign';
        }
    }
    public function onSitemap(array &$sitemap): void {
        $sitemap[] = ['url' => $this->getPico()->getPageUrl('robots-acceptance/plugin-private')];
        $sitemap[] = ['url' => 'https://outside.example.test/event-injection'];
        $sitemap[] = $sitemap[0];
    }
}
""", must_be_new=True)
        for rewrite in (False, True):
            # Pico drops /index in canonical URLs: this page aliases the XML
            # endpoint and must not advertise the sitemap as a content page.
            fixtures.write("content/sitemap.xml/index.md", page("Reserved endpoint index alias"), must_be_new=True)
            config(rewrite, True)
            sitemap(rewrite, public, "enabled-initial-bilingual")
            sitemap(rewrite, public, "query-endpoint", route="?sitemap.xml")
            sitemap(rewrite, public, "tracking-does-not-change-canonicals", route="sitemap.xml?tracking=acceptance")
            sitemap(rewrite, public, "configured-base-ignores-spoofed-host", headers={"Host": "attacker.invalid", "X-Forwarded-Host": "attacker.invalid", "X-Forwarded-Proto": "https"})
            for path in ("config/config.yml", "content/index.md", "vendor/autoload.php"):
                request(path, 403)
            for path in ("plugins/PicoRobots/PicoRobots.php", "plugins/PicoRobots/endpoint.php",
                         "plugins/PicoRobots/endpoint.php/sitemap.xml", "plugins/PicoRobots/theme/sitemap.twig"):
                request(path, {403, 404})
            request("?_" + PREFIX + "-private", 404)
            request("?" + quote(PREFIX + "/404", safe=""), 404)
            dynamic, renamed = PREFIX + "/live", PREFIX + "/renamed"
            live_path = fixtures.write("content/" + dynamic + ".md", page("Live publication"), must_be_new=True)
            sitemap(rewrite, public + [dynamic], "live-added-without-restart")
            fixtures.write("content/" + renamed + ".md", live_path.read_bytes(), must_be_new=True)
            fixtures.remove("content/" + dynamic + ".md")
            sitemap(rewrite, public + [renamed], "live-renamed-old-url-removed")
            fixtures.write("content/" + renamed + ".md", page("Live publication", "Robots: noindex, follow\n"))
            sitemap(rewrite, public, "live-noindex-withdrawn")
            fixtures.write("content/" + renamed + ".md", page("Live publication", "Robots: index, follow\n"))
            sitemap(rewrite, public + [renamed], "live-public-again")
            fixtures.remove("content/" + renamed + ".md")
            sitemap(rewrite, public, "live-deleted-withdrawn")
            owner = b'<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://owner.example.test/static-only</loc></url></urlset>\n'
            fixtures.write("sitemap.xml", owner, must_be_new=True)
            owner_hash = sha(site / "sitemap.xml")
            body, content_type = request("sitemap.xml")
            assert body == owner and content_type in ("text/xml", "application/xml")
            fixtures.remove("content/sitemap.xml/index.md")
            config(rewrite, False)
            assert request("sitemap.xml")[0] == owner
            assert sha(site / "sitemap.xml") == owner_hash
            fixtures.remove("sitemap.xml")
            request("sitemap.xml", 404)
            request("?sitemap.xml", 404)
            assert request("robots.txt")[0] == original_robots
            phases.append({"mode": "rewrite" if rewrite else "query", "phase": "static-owner-preserved-and-plugin-disabled",
                           "static_sha256": owner_hash, "robots_sha256": hashlib.sha256(original_robots).hexdigest(),
                           "server_pid": process.pid if process else None})
        # With rewriting autodetected, sitemap URLs must agree with the real
        # ordinary page renderer. This catches an endpoint/FastCGI environment
        # that forgot the rewriting flag used by the normal index.php route.
        config(None, True)
        inferred_rewrite = profile != "preview"
        navigation = Navigation(request("")[0].decode("utf-8"))
        about_urls = {canonical(base, "about", mode) for mode in (False, True)}
        assert set(navigation.links) & about_urls == {canonical(base, "about", inferred_rewrite)}, (
            "Ordinary native navigation must match this profile's auto rewriting flag", profile, navigation.links)
        sitemap(inferred_rewrite, public, "automatic-mode-matches-native-navigation")
        # A fresh site with no plugin still needs a genuine missing crawler-file
        # response. Temporarily move only the verified disposable plugin tree;
        # both resolved paths are confined to this test's marked site.
        plugin = (site / "plugins/PicoRobots").resolve()
        holding = (site / "plugins/.robots-acceptance-absent").resolve()
        assert plugin.is_relative_to(site.resolve()) and holding.is_relative_to(site.resolve())
        assert plugin.is_dir() and not holding.exists()
        plugin.rename(holding)
        try:
            body, content_type = request("sitemap.xml", 404)
            if profile == "preview":
                assert b"<!doctype" not in body.lower() and content_type == "text/plain"
            request("?sitemap.xml", 404)
            request("", 200)
        finally:
            assert holding.resolve().is_relative_to(site.resolve()) and not plugin.exists()
            holding.rename(plugin)
        phases.append({"phase": "plugin-physically-absent", "server_pid": process.pid if process else None})
        assert process is None or process.poll() is None
    finally:
        fixtures.restore()
    assert inputs.tree(site) == original_tree, "Test did not restore the disposable site's original bytes"
    return {"status": "pass", "profile": profile, "client_os": os.name, "base_url": base, "input": marker,
            "requests": requests, "phases": phases, "http_requests": len(requests),
            "one_server_process_for_all_mutations": True if process is not None else None,
            "external_server_restarts_performed_by_test": 0,
            "all_fixture_config_and_owner_file_bytes_restored": True,
            "limits": ["Synthetic owner/bilingual/access-control fixtures on a disposable copy; not production or a human session",
                       "Root mount only; no subdirectory-hosting claim",
                       "External profile process/container identity must be recorded by the server runner"]}


def main(args):
    if args.prepare:
        assert args.archive and not args.site
        site, receipt = prepare(Path(args.archive).resolve(), args.sha256, Path(args.prepare).resolve())
        print(json.dumps({"site": str(site), "input": receipt}, indent=2))
        return
    if args.site:
        assert args.base_url and args.profile != "preview", "External site needs loopback URL and a named server profile"
        result = check_site(Path(args.site).resolve(), args.base_url, args.profile)
    else:
        assert args.archive and args.profile == "preview"
        php = str(Path(args.php).resolve()) if Path(args.php).is_file() else args.php
        with tempfile.TemporaryDirectory(prefix="pico-robots-acceptance-") as temporary:
            stage = Path(temporary)
            site, _ = prepare(Path(args.archive).resolve(), args.sha256, stage / "installation")
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", 0))
                port = probe.getsockname()[1]
            base = f"http://127.0.0.1:{port}/"
            log_path = stage / "preview.log"
            with log_path.open("w", encoding="utf-8") as log:
                environment = dict(os.environ)
                environment.pop("PICO_URL_REWRITING", None)
                server = subprocess.Popen([php, "-S", f"127.0.0.1:{port}", "-t", str(site), str(ROOT / "scripts/preview.php")],
                                          stdout=log, stderr=log, env=environment)
                try:
                    for _ in range(80):
                        assert server.poll() is None, log_path.read_text(encoding="utf-8", errors="replace")
                        try:
                            with socket.create_connection(("127.0.0.1", port), timeout=.2):
                                break
                        except OSError:
                            time.sleep(.1)
                    else:
                        raise RuntimeError("Preview listener did not become ready")
                    result = check_site(site, base, "preview", server)
                    result["php_version"] = subprocess.check_output([php, "-r", "echo PHP_VERSION;"], text=True)
                finally:
                    server.terminate()
                    server.wait(timeout=15)
                text = log_path.read_text(encoding="utf-8", errors="replace")
                assert not any(error in text for error in ("Fatal error:", "Warning:", "Deprecated:")), text
    assert args.output, "--output is required for test execution"
    write_json(Path(args.output).resolve(), result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("requests", "phases")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive")
    parser.add_argument("--sha256", default=PUBLISHED_SHA256)
    parser.add_argument("--prepare", help="Create a new disposable beta/plugin copy and exit; server root is NEW_DIRECTORY/pico")
    parser.add_argument("--site", help="Existing marked disposable copy served by an external loopback server")
    parser.add_argument("--base-url")
    parser.add_argument("--profile", default="preview", choices=("preview", "apache", "nginx", "proxy"))
    parser.add_argument("--php", default="php")
    parser.add_argument("--output")
    main(parser.parse_args())
