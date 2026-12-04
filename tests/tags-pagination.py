#!/usr/bin/env python3
"""Accept optional Tags + Pagination on a verified native copy and real HTTP. MIT.

No original archive, owner content, core or shipped theme is modified. The fixture
copies the documented archive.twig itself, rather than a second implementation.
Only loopback PHP's development router is exercised; this is not a hosting claim.
"""
import argparse
from contextlib import contextmanager
import hashlib
from html.parser import HTMLParser
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import tempfile
import time
from urllib.parse import parse_qs, quote, unquote, urlencode, urljoin, urlsplit
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("tag_archive_inputs", ROOT / "deploy/k4-lab/prepare.py")
inputs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inputs)
ORDER = ["posts/" + name for name in (
    "alpha-1", "beta-1", "alpha-2", "beta-2", "alpha-3", "alpha-4",
    "beta-3", "alpha-5", "beta-4", "alpha-6", "alpha-7")]
ALPHA = [f"posts/alpha-{index}" for index in range(1, 8)]
BETA = [f"posts/beta-{index}" for index in range(1, 5)]
PROFILES = {
    "combined": {"tags": True, "pagination": True, "sources": ("PicoTags", "Pagination")},
    "tags-only": {"tags": True, "pagination": False, "sources": ("PicoTags",)},
    "pagination-only": {"tags": False, "pagination": True, "sources": ("Pagination",)},
    "default-disabled": {"tags": False, "pagination": False, "sources": ("PicoTags", "Pagination")},
    "explicit-disabled": {"tags": False, "pagination": False, "sources": ("PicoTags", "Pagination")},
}
WRAPPER = """<!doctype html>
<html lang="{{ meta.language|default(meta.Language|default('en'))|e('html_attr') }}" data-language-key="{{ meta.language is defined ? 'language' : 'Language' }}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ meta.title|e }}</title><style>
body{font:18px/1.5 system-ui;max-width:60rem;margin:2rem auto;padding:0 1rem}
nav{display:flex;flex-wrap:wrap;gap:1rem}li{margin:.5rem 0}main{border-top:1px solid;padding-top:1rem}
</style></head><body><h1>{{ meta.title|e }}</h1><nav aria-label="Archives">
<a id="open-all" href="{{ pages.index.url|e('html_attr') }}">All posts</a>
{% set alpha_archive = pages['tags/alpha']|default(pages['tags/alpha/index']|default(null)) %}
<a id="open-alpha" href="{{ alpha_archive.url|e('html_attr') }}">alpha</a>
<a id="open-beta" href="{{ pages['tags/beta'].url|e('html_attr') }}">beta</a>
</nav>
{% include 'archive.twig' %}
{% if pico_tags is defined %}<aside id="all-tags" data-tags="{{ pico_tags.getAllTags()|json_encode|e('html_attr') }}"></aside>{% endif %}
</body></html>
"""


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


class ArchiveDocument(HTMLParser):
    def __init__(self, body):
        super().__init__(convert_charrefs=True)
        self.number = self.total = self.items = None
        self.ids, self.links, self.archive_count = [], {}, 0
        self.unavailable, self.all_tags, self.language, self.language_key = False, None, None, None
        self.feed(body)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "html":
            self.language = attrs.get("lang")
            self.language_key = attrs.get("data-language-key")
        if attrs.get("id") == "archive":
            self.archive_count += 1
            self.number = int(attrs["data-current-page"])
            self.total = int(attrs["data-total-pages"])
            self.items = int(attrs["data-total-items"])
        if tag == "li" and attrs.get("data-post-id"):
            self.ids.append(attrs["data-post-id"])
        if tag == "a" and attrs.get("href"):
            if attrs.get("id"):
                self.links[attrs["id"]] = attrs["href"]
            for rel in attrs.get("rel", "").split():
                if rel in ("next", "prev"):
                    assert rel not in self.links, "One rendered control per direction"
                    self.links[rel] = attrs["href"]
        if attrs.get("id") == "archive-unavailable":
            self.unavailable = True
        if attrs.get("id") == "all-tags":
            self.all_tags = json.loads(attrs["data-tags"])


def fixture_page(title, extra="", language="en"):
    return f"---\nTitle: {title}\nLanguage: {language}\n{extra}---\n\n# {title}\n\nDisposable blog fixture.\n"


def prepare_site(archive, target, scratch, profile):
    assert not target.exists(), "Use a fresh disposable tree"
    inputs.unpack(archive, target)
    assert sorted(path.name for path in target.iterdir()) == ["pico"]
    site = target / "pico"
    manifest = json.loads((site / "build-manifest.json").read_text(encoding="utf-8"))
    original = inputs.tree(site)
    assert set(original) == set(manifest["files_sha256"]) | {"build-manifest.json"}, "Native inventory differs"
    assert all(original[name] == value for name, value in manifest["files_sha256"].items()), "Native manifest hash differs"
    assert len(manifest["dependencies"]) == 7, "The native seven-library package is required"
    for name in ("content", "config"):
        directory = (site / name).resolve()
        assert directory.parent == site.resolve() and directory.is_relative_to(scratch) and not directory.is_symlink()
        shutil.rmtree(directory)
        directory.mkdir()

    def add(identifier, title, extra="", language="en"):
        path = site / "content" / (identifier + ".md")
        assert not path.exists()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(fixture_page(title, extra, language), encoding="utf-8", newline="\n")

    add("index", "All posts")
    add("404", "Not found")
    add("tags/alpha", "alpha archive", "Filter: [alpha]\n", "es")
    add("tags/beta", "beta archive", "Filter: beta\n")
    add("tags/either-csv", "CSV OR archive", "Filter: 'alpha, beta'\n")
    add("tags/either-yaml", "YAML OR archive", "Filter: [alpha, beta]\n")
    add("tags/none", "Empty archive", "Filter: missing-tag\n")
    # Non-post metadata probes must not alter the eleven-entry archive fixture.
    add("notes/tag-zero", "Zero tag", "Tags: '0'\n")
    add("notes/tag-empty", "Empty tags", "Tags: ['', '  ', gamma]\n")
    for position, identifier in enumerate(ORDER):
        tag, number = identifier.split("/")[1].split("-")
        title = ("A" if tag == "alpha" else "B") + number
        tags = ("Tags: [" + tag + ", shared]\n") if position % 2 else ("Tags: '" + tag + ", shared'\n")
        add(identifier, title, f"Date: '2026-01-20 12:00:{11-position:02d}'\n" + tags)
    theme = site / "themes/tag-archives"
    assert not theme.exists()
    theme.mkdir()
    (theme / "pico-theme.yml").write_text("api_version: 4\n", encoding="utf-8", newline="\n")
    (theme / "index.twig").write_text(WRAPPER, encoding="utf-8", newline="\n")
    example = ROOT / "plugins/Pagination/examples/archive.twig"
    assert example.is_file(), "The shipped integration example must exist"
    shutil.copyfile(example, theme / "archive.twig")
    installed = {}
    for name in PROFILES[profile]["sources"]:
        source, destination = ROOT / "plugins" / name, site / "plugins" / name
        assert source.is_dir() and not destination.exists(), "Only install optional plugins in a fresh native copy"
        shutil.copytree(source, destination)
        installed[name] = inputs.tree(destination)
    # The absent-component tests must actually omit its source, not merely its flag.
    for name in {"PicoTags", "Pagination"} - set(PROFILES[profile]["sources"]):
        assert not (site / "plugins" / name).exists()
    preserved = {name: value for name, value in original.items() if not name.startswith(("content/", "config/"))}
    receipt = {"native_source_commit": manifest["source_commit"], "native_source_dirty": manifest.get("source_dirty"),
               "native_files_verified": len(manifest["files_sha256"]), "native_dependencies": len(manifest["dependencies"]),
               "installed_files_sha256": installed, "example_sha256": sha(example),
               "actual_example_copied": sha(theme / "archive.twig") == sha(example),
               "plugin_sources_present": list(PROFILES[profile]["sources"])}
    return site, preserved, receipt


def configure(site, base, rewrite, profile):
    # Query uses the unregistered custom header. Rewrite also exercises a theme
    # which registers Language => language, as the editorial themes do.
    theme_config = "api_version: 4\n" + ("meta:\n    Language: language\n" if rewrite else "")
    (site / "themes/tag-archives/pico-theme.yml").write_text(theme_config, encoding="utf-8", newline="\n")
    text = "\n".join(["site_title: Tag archives acceptance", "base_url: " + base,
        "rewrite_url: " + str(rewrite).lower(), "debug: false", "timezone: UTC", "language: en",
        "theme: tag-archives", "date_format: 'php:Y-m-d H:i:s'", "pages_order_by: date", "pages_order: desc",
        "twig_config: {autoescape: false, debug: false, cache: false}", ""])
    if profile != "default-disabled":
        text += "PicoTags: {enabled: " + str(PROFILES[profile]["tags"]).lower() + "}\n"
        text += "Pagination: {enabled: " + str(PROFILES[profile]["pagination"]).lower() + ", limit: 5}\n"
    (site / "config/config.yml").write_text(text, encoding="utf-8", newline="\n")


def canonical(base, identifier, rewrite):
    identifier = identifier.removesuffix("/index") if identifier != "index" else ""
    return base + ((quote(identifier, safe="/") if rewrite else "?" + quote(identifier, safe="")) if identifier else "")


def with_query(url, query):
    return url + ("&" if urlsplit(url).query else "?") + query


def assert_target(url, base, identifier, rewrite, page_number, context=None):
    value = urlsplit(url)
    assert value.scheme == "http" and value.netloc == urlsplit(base).netloc, ("Pagination stays on loopback", url)
    components = value.query.split("&") if value.query else []
    route_components = [part for part in components if "=" not in part]
    if rewrite:
        assert unquote(value.path) == "/" + identifier, ("Current archive pathname retained", url, identifier)
        assert not route_components, ("No duplicate unnamed Pico route in rewrite URL", url)
    elif identifier:
        assert value.path == "/" and len(route_components) == 1 and unquote(route_components[0]) == identifier, ("One current Pico route retained", url, identifier)
        components.remove(route_components[0])
    else:
        assert value.path == "/" and not route_components
    named = parse_qs("&".join(components), keep_blank_values=True)
    assert named.get("page", ["1"]) == [str(page_number)], ("Page parameter retained", url, page_number)
    if page_number == 1:
        assert "page" not in named, ("Canonical first-page links omit page", url)
    for name, values in (context or {}).items():
        assert named.get(name) == values, ("Named archive context retained", url, name, values)


def request(url, base, observations, label, expected=200):
    assert url.startswith(base) and urlsplit(url).hostname == "127.0.0.1", "Never query a production URL"
    try:
        response = urllib.request.urlopen(url, timeout=15)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        body = response.read().decode("utf-8", errors="replace")
        record = {"label": label, "url": url, "final_url": response.url, "http_status": response.status,
                  "content_type": response.headers.get("Content-Type")}
        observations.append(record)
        assert response.status == expected, (label, url, response.status, body[:400])
        doc = ArchiveDocument(body)
        record.update(post_ids=doc.ids, current_page=doc.number, total_pages=doc.total,
                      total_items=doc.items, links=doc.links, unavailable=doc.unavailable,
                      language=doc.language, language_key=doc.language_key)
        assert doc.archive_count == 1, ("Actual example rendered once", label, body[:400])
        return doc, record


@contextmanager
def serve(site, php, log_path):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    base = f"http://127.0.0.1:{port}/"
    environment = dict(os.environ)
    environment.pop("PICO_URL_REWRITING", None)
    with log_path.open("w", encoding="utf-8") as log:
        server = subprocess.Popen([php, "-S", f"127.0.0.1:{port}", "-t", str(site), str(ROOT / "scripts/preview.php")],
                                  stdout=log, stderr=log, env=environment)
        try:
            for _ in range(80):
                assert server.poll() is None, "PHP loopback listener exited"
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=.2):
                        break
                except OSError:
                    time.sleep(.1)
            else:
                raise RuntimeError("PHP loopback listener did not become ready")
            yield base, server.pid
        finally:
            server.terminate()
            server.wait(timeout=15)


def exercise(base, rewrite, profile, observations):
    options = PROFILES[profile]
    prefix = ("rewrite" if rewrite else "query") + ":"

    def observe(identifier, label=None, query=""):
        url = canonical(base, identifier, rewrite)
        return request(with_query(url, query) if query else url, base, observations, prefix + (label or identifier))

    def expect(doc, ids, total_items, total_pages, number=1, unavailable=False):
        assert doc.ids == ids, (profile, prefix, doc.ids, ids)
        assert (doc.items, doc.total, doc.number, doc.unavailable) == (total_items, total_pages, number, unavailable), (
            profile, prefix, doc.items, doc.total, doc.number, doc.unavailable, total_items, total_pages, number, unavailable)
        assert len(doc.ids) == len(set(doc.ids)), "No duplicate entries within a page"
        assert doc.language_key == ("language" if rewrite else "Language"), "Both raw and theme-registered language metadata are exercised"

    def sequence(identifier, expected_ids, chunks):
        doc, record = observe(identifier)
        reached = []
        first_ids = doc.ids
        for number, expected in enumerate(chunks, 1):
            expect(doc, expected, len(expected_ids), len(chunks), number)
            reached += doc.ids
            assert ("prev" in doc.links) == (number > 1)
            assert ("next" in doc.links) == (number < len(chunks))
            if number < len(chunks):
                target = urljoin(record["final_url"], doc.links["next"])
                assert_target(target, base, identifier, rewrite, number + 1)
                doc, record = request(target, base, observations, prefix + identifier + ":actual-next")
        assert reached == expected_ids and len(reached) == len(set(reached)), ("Every entry exactly once in order", reached)
        while doc.number > 1:
            target = urljoin(record["final_url"], doc.links["prev"])
            assert_target(target, base, identifier, rewrite, doc.number - 1)
            doc, record = request(target, base, observations, prefix + identifier + ":actual-prev")
            expect(doc, chunks[doc.number - 1], len(expected_ids), len(chunks), doc.number)
        assert doc.ids == first_ids, "Returning to page one reproduces the same exact entries"
        return doc

    if options["pagination"]:
        home = sequence("", ORDER, [ORDER[:5], ORDER[5:10], ORDER[10:]])
    else:
        home, _ = observe("")
        expect(home, ORDER, 11, 1)
        assert "next" not in home.links and "prev" not in home.links
    if options["tags"]:
        assert home.all_tags is not None, "Enabled Tags exposes the inventory helper"
        # getAllTags preserves the legacy flat list contract, including string zero.
        values = list(home.all_tags) if isinstance(home.all_tags, (list, dict)) else []
        assert {"alpha", "beta", "shared", "gamma", "0"}.issubset({str(value) for value in values}), home.all_tags
        for identifier, ids in (("tags/alpha", ALPHA), ("tags/beta", BETA),
                                ("tags/either-csv", ORDER), ("tags/either-yaml", ORDER)):
            if options["pagination"]:
                sequence(identifier, ids, [ids[offset:offset + 5] for offset in range(0, len(ids), 5)])
            else:
                doc, _ = observe(identifier)
                expect(doc, ids, len(ids), 1)
                assert "next" not in doc.links and "prev" not in doc.links
        empty, _ = observe("tags/none")
        expect(empty, [], 0, 0)
        assert "next" not in empty.links and "prev" not in empty.links
    else:
        assert home.all_tags is None
        for identifier in ("tags/alpha", "tags/beta", "tags/either-csv", "tags/either-yaml", "tags/none"):
            doc, _ = observe(identifier)
            expect(doc, [], 0, 0, unavailable=True)
            assert "next" not in doc.links and "prev" not in doc.links
    if options["pagination"]:
        route, ids = ("tags/alpha", ALPHA) if options["tags"] else ("", ORDER)
        for raw in ("page=0", "page=-2", "page=banana", "page%5B%5D=2", "page=", "page=1.5"):
            doc, _ = observe(route, "invalid:" + raw, raw)
            expect(doc, ids[:5], len(ids), (len(ids) + 4) // 5)
        last, _ = observe(route, "huge-page", "page=" + "9" * 80)
        count = (len(ids) + 4) // 5
        expect(last, ids[(count - 1) * 5:], len(ids), count, count)
        context = {"tag": ["alpha"], "view": ["compact"], "q": ["space & café"], "extra[one]": ["yes"]}
        query = urlencode([(name, value) for name, values in context.items() for value in values])
        doc, record = observe(route, "context-first", query)
        next_url = urljoin(record["final_url"], doc.links["next"])
        assert_target(next_url, base, route, rewrite, 2, context)
        next_doc, next_record = request(next_url, base, observations, prefix + "context-next")
        previous_url = urljoin(next_record["final_url"], next_doc.links["prev"])
        assert_target(previous_url, base, route, rewrite, 1, context)
        previous, _ = request(previous_url, base, observations, prefix + "context-prev")
        expect(previous, ids[:5], len(ids), (len(ids) + 4) // 5)
        # Preserve the owner's query spelling/order and repeated keys byte for
        # byte. parse_str()/http_build_query() would collapse duplicates and
        # rename dotted keys, although Pico's archive route is otherwise valid.
        for label, raw_query in (
            ("dotted-repeated", "view.mode=cards&tag=alpha&tag=beta"),
            ("encoded-empty", "%76iew%2Emode=cards&empty=&tag=alpha&tag=beta&q=two%20words&encoded=%26%3D%2f"),
        ):
            initial_url = with_query(canonical(base, route, rewrite), raw_query)
            first, first_record = request(initial_url, base, observations, prefix + label + ":first")
            expect(first, ids[:5], len(ids), (len(ids) + 4) // 5)
            following_url = urljoin(first_record["final_url"], first.links["next"])
            assert following_url == initial_url + "&page=2", ("Only append the new page; preserve raw archive context", initial_url, following_url)
            following, following_record = request(following_url, base, observations, prefix + label + ":next")
            expect(following, ids[5:10], len(ids), (len(ids) + 4) // 5, 2)
            returning_url = urljoin(following_record["final_url"], following.links["prev"])
            assert returning_url == initial_url, ("Previous restores the exact original query", initial_url, returning_url)
            returned, _ = request(returning_url, base, observations, prefix + label + ":prev")
            expect(returned, ids[:5], len(ids), (len(ids) + 4) // 5)
    if options["tags"] and options["pagination"]:
        # A first bare query component is Pico's query route. When removing
        # page=2 exposes such a context flag in rewrite mode, only that first
        # flag must gain '='. Later bare flags (and all query-mode context)
        # must retain their original bytes, order and encoding.
        for label, context, first_context in (
            ("bare-preview", "preview", "preview="),
            ("bare-encoded", "%70review&%6cater&x=%2f&view.mode=cards&tag=alpha&tag=beta",
             "%70review=&%6cater&x=%2f&view.mode=cards&tag=alpha&tag=beta"),
            ("bare-later", "view.mode=cards&preview&%6cater&x=%2f",
             "view.mode=cards&preview&%6cater&x=%2f"),
        ):
            archive_url = canonical(base, "tags/alpha", rewrite)
            initial_url = with_query(archive_url, "page=2&" + context)
            second, second_record = request(initial_url, base, observations, prefix + label + ":page-two")
            expect(second, ALPHA[5:], 7, 2, 2)
            previous_url = urljoin(second_record["final_url"], second.links["prev"])
            # Follow first: on the unfixed runtime the rendered rewrite link
            # really returns 404; retain that HTTP observation in a red receipt.
            first, first_record = request(previous_url, base, observations, prefix + label + ":actual-prev")
            expect(first, ALPHA[:5], 7, 2)
            expected_first_url = with_query(archive_url, first_context if rewrite else context)
            assert previous_url == expected_first_url, ("Normalize only the leading bare rewrite context", previous_url, expected_first_url)
            next_url = urljoin(first_record["final_url"], first.links["next"])
            assert next_url == expected_first_url + "&page=2", ("Preserve preview and later raw flags when advancing", next_url)
            returned, _ = request(next_url, base, observations, prefix + label + ":actual-next")
            expect(returned, ALPHA[5:], 7, 2, 2)
        # A literal '0' must survive PHP's falsey-string handling; an empty
        # first component can also become a Pico route. Cover the root archive
        # in query mode too, where there is no explicit unnamed route to guard it.
        for route, ids in (("tags/alpha", ALPHA), ("", ORDER)):
            for label, context, normalized in (("bare-zero", "0", "0="),
                                                ("bare-empty", "&preview", "=&preview")):
                archive_url = canonical(base, route, rewrite)
                second, second_record = request(with_query(archive_url, "page=2&" + context), base,
                    observations, prefix + label + ":" + (route or "root") + ":page-two")
                expect(second, ids[5:10], len(ids), (len(ids) + 4) // 5, 2)
                previous_url = urljoin(second_record["final_url"], second.links["prev"])
                first, _ = request(previous_url, base, observations,
                    prefix + label + ":" + (route or "root") + ":actual-prev")
                expect(first, ids[:5], len(ids), (len(ids) + 4) // 5)
                expected_context = normalized if rewrite or not route else context
                assert previous_url == with_query(archive_url, expected_context), (
                    "Only an unguarded first bare component is normalized, including zero/empty", previous_url, expected_context)


def run(args):
    archive, output = Path(args.archive).resolve(), Path(args.output).resolve()
    expected = args.sha256.lower()
    assert re.fullmatch(r"[0-9a-f]{64}", expected), "An explicit SHA-256 is required"
    archive_hash = sha(archive)
    assert archive_hash == expected, "Native archive checksum differs; nothing extracted or executed"
    output.parent.mkdir(parents=True, exist_ok=True)
    php = str(Path(args.php).resolve()) if Path(args.php).is_file() else args.php
    report = {"status": "running", "contract_passed": False, "input_archive_sha256": archive_hash,
              "preview_router_sha256": sha(ROOT / "scripts/preview.php"), "profiles": [], "browser": [],
              "fixture": {"global_order": ORDER, "alpha": ALPHA, "beta": BETA, "limit": 5},
              "limits": ["Synthetic eleven-post blog; no production, human-session or accessibility certification claim",
                         "Loopback PHP development router only; no Apache/Nginx/K4 profile claim",
                         "Native engine and default theme retained; only disposable content/config and a fixture wrapper are installed"]}
    try:
        report["php_version"] = subprocess.check_output([php, "-r", "echo PHP_VERSION;"], text=True)
        with tempfile.TemporaryDirectory(prefix="pico-tag-archives-") as temporary:
            scratch = Path(temporary).resolve()
            for profile in PROFILES:
                site, preserved, receipt = prepare_site(archive, scratch / profile, scratch, profile)
                item = {"profile": profile, "input": receipt, "observations": [], "modes_passed": []}
                report["profiles"].append(item)
                log_path = output.parent / (output.stem + "-" + profile + ".log")
                with serve(site, php, log_path) as (base, pid):
                    item["server_pid"] = pid
                    for rewrite in (False, True):
                        configure(site, base, rewrite, profile)
                        exercise(base, rewrite, profile, item["observations"])
                        mode = "rewrite" if rewrite else "query"
                        item["modes_passed"].append(mode)
                        if args.browser and profile == "combined":
                            browser_dir = output.parent / (output.stem + "-browser-" + mode)
                            command = ["node", str(ROOT / "tests/browser/tag-archives.mjs"), "--url", base,
                                       "--mode", mode, "--output", str(browser_dir)]
                            if args.executable:
                                command.extend(["--executable", args.executable])
                            browser = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
                            summary_path = browser_dir / "summary.json"
                            summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
                            report["browser"].append(summary)
                            assert browser.returncode == 0 and summary.get("contract_passed"), browser.stdout + browser.stderr
                    if profile == "combined":
                        # The core's directory-index alias must survive Pagination's generated links.
                        source = site / "content/tags/alpha.md"
                        target = site / "content/tags/alpha/index.md"
                        target.parent.mkdir()
                        source.rename(target)
                        for rewrite in (False, True):
                            configure(site, base, rewrite, profile)
                            doc, record = request(canonical(base, "tags/alpha", rewrite), base, item["observations"], "directory-index:first")
                            assert doc.ids == ALPHA[:5] and doc.total == 2
                            next_url = urljoin(record["final_url"], doc.links["next"])
                            assert_target(next_url, base, "tags/alpha", rewrite, 2)
                            following, following_record = request(next_url, base, item["observations"], "directory-index:next")
                            assert following.ids == ALPHA[5:] and following.total == 2
                            previous_url = urljoin(following_record["final_url"], following.links["prev"])
                            assert_target(previous_url, base, "tags/alpha", rewrite, 1)
                            previous, _ = request(previous_url, base, item["observations"], "directory-index:prev")
                            assert previous.ids == ALPHA[:5]
                        item["directory_index_alias_passed"] = True
                log = log_path.read_text(encoding="utf-8", errors="replace")
                item["diagnostic_log_lines"] = [line.replace(str(scratch), "<disposable-site>")
                    for line in log.splitlines() if any(term in line for term in ("Fatal error:", "Warning:", "Deprecated:", "Uncaught"))][:12]
                assert not item["diagnostic_log_lines"], item["diagnostic_log_lines"]
                assert all(sha(site / name) == value for name, value in preserved.items()), "Native engine/default-theme bytes changed"
                item["native_engine_and_default_theme_unchanged"] = True
            report["input_archive_unchanged"] = sha(archive) == archive_hash
            assert report["input_archive_unchanged"]
            if args.browser:
                assert len(report["browser"]) == 2 and all(value["contract_passed"] for value in report["browser"])
            report.update(status="passed", contract_passed=True,
                          http_checks=sum(len(profile["observations"]) for profile in report["profiles"]))
    except Exception as error:
        report.update(status="failed", harness_error=str(error))
        write_json(output, report)
        raise
    write_json(output, report)
    print(json.dumps({key: value for key, value in report.items() if key not in ("profiles", "browser")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, help="Native Pico ZIP (not an editorial overlay)")
    parser.add_argument("--sha256", required=True, help="Expected ZIP hash, verified before extraction/execution")
    parser.add_argument("--php", default="php")
    parser.add_argument("--browser", action="store_true", help="Click real archive links in Chromium with JavaScript disabled")
    parser.add_argument("--executable", help="Optional existing Chromium executable")
    parser.add_argument("--output", required=True)
    run(parser.parse_args())
