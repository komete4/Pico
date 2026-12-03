#!/usr/bin/env python3
"""Local diagnostic pilot of pinned Pico Tags + Pagination; no production port. MIT."""
import argparse
from contextlib import contextmanager
from html.parser import HTMLParser
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time
from urllib.parse import quote, urljoin, urlsplit
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("pilot_inputs", ROOT / "deploy/k4-lab/prepare.py")
inputs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inputs)
BASELINE = "47356b562b1efcf1bc63eee04beb5ff61c496f51"
SOURCES = {
    "tags": {"repository": "PontusHorn/Pico-Tags", "revision": "197b50dd3cea5fe2174381f377afcf7774f4ec32",
             "path": "PicoTags.php", "blob": "1d7edf33fcc05317d84ff7554bca33eeab5bce01",
             "sha256": "0759de0b0e6373bff4d2e26bd5d8d77c255d84c1e70b128eb893f9d82ae560b6",
             "author": "Pontus Horn af Rantzien", "license": "MIT; separate original LICENSE"},
    "tags_license": {"repository": "PontusHorn/Pico-Tags", "revision": "197b50dd3cea5fe2174381f377afcf7774f4ec32",
             "path": "LICENSE", "blob": "3b997fc04faea0ef3821d6f93e0598c18bee9ed3",
             "sha256": "587581f2e95b80aa8e40320c1ad4288ce7f1e0a0c74b3ddf3e6f1f16b1ae3f47",
             "copyright": "Copyright (c) 2015 Pontus Horn af Rantzien"},
    "pagination": {"repository": "rewdy/Pico-Pagination", "revision": "1d15849f4946c62490f25c3b33a3069ddc0d5649",
             "path": "10-Pagination.php", "blob": "94b81947871da698068c6f733981da3913c2480f",
             "sha256": "bb7eec6b901e186df67f0110fe797ec68d6b2e7f329cb1a885715bd40b7a58b0",
             "author": "Andrew Meyer", "version": "1.7",
             "license": "MIT declared by @license URL in PHP header; no standalone LICENSE in pinned repository tree"},
}
GLOBAL_ORDER = ["posts/" + name for name in (
    "alpha-1", "beta-1", "alpha-2", "beta-2", "alpha-3", "alpha-4",
    "beta-3", "alpha-5", "beta-4", "alpha-6", "alpha-7")]
ALPHA = [f"posts/alpha-{i}" for i in range(1, 8)]
BETA = [f"posts/beta-{i}" for i in range(1, 5)]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def fetch_sources():
    result = {}
    for key, source in SOURCES.items():
        url = f"https://raw.githubusercontent.com/{source['repository']}/{source['revision']}/{source['path']}"
        with urllib.request.urlopen(url, timeout=30) as response:
            data = response.read()
        assert digest(data) == source["sha256"], ("Upstream checksum differs; do not extract or execute", key)
        result[key] = data
    return result


def replace_once(text, old, new):
    assert text.count(old) == 1, ("Pinned source differs from diagnostic recipe", old)
    return text.replace(old, new, 1)


def diagnostic_tags(original):
    text = original.decode("utf-8")
    for old, new in [
        ("class PicoTags extends AbstractPicoPlugin\n{", "class PicoTags extends AbstractPicoPlugin\n{\n    public const API_VERSION = 4;"),
        ("public function onPagesLoaded(&$pages, &$currentPage, &$previousPage, &$nextPage)", "public function onPagesLoaded(&$pages)"),
        ("public function onTwigRegistration()", "public function onTwigRegistered(&$twig)"),
        ("        $twig = $this->getPico()->getTwig();\n", ""),
        ("new Twig_SimpleFunction", "new \\Twig\\TwigFunction"),
        ("$headers['tags'] = 'Tags';", "$headers['Tags'] = 'tags';"),
        ("$headers['filter'] = 'Filter';", "$headers['Filter'] = 'filter';"),
    ]:
        text = replace_once(text, old, new)
    return text.encode("utf-8")


def diagnostic_pagination(original):
    text = original.decode("utf-8")
    for old, new in [
        ("class Pagination extends AbstractPicoPlugin {", "class Pagination extends AbstractPicoPlugin {\n    public const API_VERSION = 4;"),
        ("public function onPagesLoaded(&$pages, &$currentPage, &$previousPage, &$nextPage)", "public function onPagesLoaded(&$pages)"),
        ("public function onPageRendering(&$twig, &$twigVariables, &$templateName)", "public function onPageRendering(&$templateName, &$twigVariables)"),
    ]:
        text = replace_once(text, old, new)
    return text.encode("utf-8")


class Document(HTMLParser):
    def __init__(self, body):
        super().__init__(convert_charrefs=True)
        self.tag, self.number, self.total = None, None, None
        self.posts, self.links = [], {}
        self.feed(body)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "main":
            self.tag = attrs.get("data-tag-filter")
            self.number = int(attrs.get("data-page-number", "1"))
            self.total = int(attrs.get("data-total-pages", "1"))
        if tag == "li" and attrs.get("data-post-id"):
            self.posts.append(attrs["data-post-id"])
        if tag == "a" and attrs.get("href"):
            key = attrs.get("id") or ("open-" + attrs["data-open-tag"] if attrs.get("data-open-tag") else None)
            if key:
                self.links[key] = attrs["href"]


THEME = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{{ meta.title }}</title>
<style>body{font:18px/1.5 system-ui;max-width:60rem;margin:2rem auto;padding:0 1rem}a{margin-right:1rem}li{margin:.5rem 0}main{border-top:1px solid;padding-top:1rem}</style></head>
<body><h1>{{ meta.title }}</h1><nav aria-label="Topics">
<a href="{{ pages['tags/alpha'].url }}" data-open-tag="alpha">alpha</a>
<a href="{{ pages['tags/beta'].url }}" data-open-tag="beta">beta</a></nav>
{% set filter = current_page.meta.filter|default(current_page.meta.Filter|default('')) %}
{% set label = filter is iterable ? filter|join(',') : filter %}
<main data-tag-filter="{{ label }}" data-page-number="{{ page_number|default(1) }}" data-total-pages="{{ total_pages|default(1) }}">
<p>Tag: <strong>{{ label|default('all', true) }}</strong>; {{ page_of_page|default('No pagination control') }}</p>
{% set rows = __ROWS__ %}<ol>
{% for post in rows %}{% if post.id starts with 'posts/' %}<li data-post-id="{{ post.id }}"><a href="{{ post.url }}">{{ post.title }}</a> <time>{{ post.date }}</time></li>{% endif %}{% endfor %}
</ol><nav aria-label="Pagination">{{ pagination_links|default('')|raw }}</nav></main></body></html>
"""


def fixture_page(title, extra=""):
    return "---\nTitle: " + title + "\nLanguage: en\n" + extra + "---\n\n# " + title + "\n\nDisposable blog fixture.\n"


def prepare_site(archive, target, scratch, sources, profile):
    inputs.unpack(archive, target)
    assert sorted(p.name for p in target.iterdir()) == ["pico"]
    site = target / "pico"
    assert site.resolve().is_relative_to(scratch.resolve())
    manifest = json.loads((site / "build-manifest.json").read_text(encoding="utf-8"))
    original = inputs.tree(site)
    assert set(original) == set(manifest["files_sha256"]) | {"build-manifest.json"}
    assert all(original[name] == value for name, value in manifest["files_sha256"].items())
    assert manifest["source_commit"] == BASELINE and not manifest.get("source_dirty")
    assert len(manifest["dependencies"]) == 7
    for name in ("content", "config"):
        path = (site / name).resolve()
        assert path.parent == site.resolve() and path.is_relative_to(scratch.resolve()) and not path.is_symlink()
        shutil.rmtree(path)
        path.mkdir()
    (site / "content/tags").mkdir()
    (site / "content/posts").mkdir()
    (site / "content/index.md").write_text(fixture_page("Pilot blog"), encoding="utf-8", newline="\n")
    (site / "content/404.md").write_text(fixture_page("Not found"), encoding="utf-8", newline="\n")
    for tag in ("alpha", "beta"):
        (site / f"content/tags/{tag}.md").write_text(fixture_page(tag + " archive", "Filter: " + tag + "\n"), encoding="utf-8", newline="\n")
    for position, identifier in enumerate(GLOBAL_ORDER):
        tag = identifier.split("/")[1].split("-")[0]
        text = fixture_page(identifier, f"Date: '2026-01-20 12:00:{11-position:02d}'\nTags: {tag}\n")
        (site / "content" / (identifier + ".md")).write_text(text, encoding="utf-8", newline="\n")
    theme = site / "themes/pilot"
    assert not theme.exists()
    theme.mkdir()
    (theme / "pico-theme.yml").write_text("api_version: 4\n", encoding="utf-8", newline="\n")
    expression = {"tags-control": "pages|apply_tag_filter", "pagination-control": "paged_pages|default([])",
                  "combined": "paged_pages|default([])|apply_tag_filter", "unknown-filter": "pages|apply_tag_filter|paginate"}.get(profile, "pages")
    (theme / "index.twig").write_text(THEME.replace("__ROWS__", expression), encoding="utf-8", newline="\n")
    plugins = site / "plugins"
    plugins.mkdir(exist_ok=True)
    installed = {}
    if profile in ("original-tags", "original-combined", "tags-control", "combined", "unknown-filter"):
        data = sources["tags"] if profile.startswith("original") else diagnostic_tags(sources["tags"])
        (plugins / "PicoTags.php").write_bytes(data)
        # Pico's flat plugin loader rejects ancillary files in plugins/.
        # Retain the original notice outside that loader without replacing
        # the native installation's own LICENSE.
        (site / "PILOT-PicoTags-LICENSE.txt").write_bytes(sources["tags_license"])
        installed["PicoTags.php"] = digest(data)
    if profile in ("original-pagination", "original-combined", "pagination-control", "combined", "unknown-filter"):
        data = sources["pagination"] if profile.startswith("original") else diagnostic_pagination(sources["pagination"])
        (plugins / "10-Pagination.php").write_bytes(data)
        installed["10-Pagination.php"] = digest(data)
    preserved = {name: value for name, value in original.items() if not name.startswith(("content/", "config/"))}
    return site, manifest, preserved, installed


def diagnostic_lines(log_path, scratch):
    text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
    return [line.replace(str(scratch), "<disposable-site>").replace(scratch.as_posix(), "<disposable-site>")
            for line in text.splitlines() if any(term in line for term in (
                "Plugins using an older API", "Fatal error:", "Unknown \"paginate\"", "Warning:", "Deprecated:"))][:12]


@contextmanager
def serve(site, php, log_path, item, scratch):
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
                assert server.poll() is None, "Pilot PHP listener exited"
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=.2):
                        break
                except OSError:
                    time.sleep(.1)
            else:
                raise RuntimeError("Pilot listener did not become ready")
            yield base, server.pid
        finally:
            server.terminate()
            server.wait(timeout=15)
            log.flush()
            # Retain useful errors even when a profile assertion aborts before
            # the enclosing TemporaryDirectory cleans up its site.
            item["diagnostic_log_lines"] = diagnostic_lines(log_path, scratch)


def configure(site, base, rewrite):
    text = "\n".join(["site_title: Tags/Pagination diagnostic", "base_url: " + base,
        "rewrite_url: " + str(rewrite).lower(), "debug: false", "timezone: UTC", "language: en",
        "theme: pilot", "date_format: 'php:Y-m-d H:i:s'", "pages_order_by: date", "pages_order: desc",
        "twig_config: {autoescape: html, debug: false, cache: false}", "pagination_limit: 5",
        "pagination_filter_date: true", "pagination_sub_page: false", "pagination_page_indicator: page", ""])
    (site / "config/config.yml").write_text(text, encoding="utf-8", newline="\n")


def canonical(base, identifier, rewrite):
    return base + ((quote(identifier, safe="/") if rewrite else "?" + quote(identifier, safe="")) if identifier else "")


def observe(url, base, observations, label):
    assert url.startswith(base) and urlsplit(url).hostname == "127.0.0.1", "Never query a production URL"
    try:
        response = urllib.request.urlopen(url, timeout=15)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        body = response.read().decode("utf-8", errors="replace")
        parsed = Document(body)
        item = {"label": label, "url": url, "final_url": response.url, "http_status": response.status,
                "content_type": response.headers.get("Content-Type"), "filter": parsed.tag,
                "page_number": parsed.number, "total_pages": parsed.total,
                "post_ids": parsed.posts, "links": parsed.links}
        if response.status >= 400:
            item["body_excerpt"] = body[:250]
        observations.append(item)
        return item


def run(args):
    archive = Path(args.archive).resolve()
    output = Path(args.output).resolve()
    expected = args.sha256.lower()
    archive_hash = digest(archive.read_bytes())
    assert archive_hash == expected, "Native archive checksum differs; nothing extracted or executed"
    sources = fetch_sources()
    output.parent.mkdir(parents=True, exist_ok=True)
    report = {"experiment_completed": False, "input_archive_sha256": archive_hash,
              "native_source_commit": BASELINE, "sources": SOURCES, "profiles": [], "browser": [],
              "fixture": {"global_order": GLOBAL_ORDER, "alpha": ALPHA, "beta": BETA, "limit": 5,
                          "expected_alpha_pages": [ALPHA[:5], ALPHA[5:]], "expected_alpha_total_pages": 2},
              "diagnostic_changes": {"tags": ["API_VERSION=4", "onPagesLoaded signature", "onTwigRegistered passed environment",
                    "Twig\\TwigFunction", "Tags/Filter meta-header mapping direction"],
                    "pagination": ["API_VERSION=4", "onPagesLoaded signature", "onPageRendering API4 signature"]},
              "pagination_logic_changed": False,
              "limits": ["Synthetic dated blog on a verified native copy; no production or human-session claim",
                         "Loopback development router only; no Apache/Nginx/K4 acceptance",
                         "Temporary compatibility shims are diagnostics, not production plugin ports",
                         "Original upstream source is downloaded and checksum-verified, not vendored in this repository"]}
    php = str(Path(args.php).resolve()) if Path(args.php).is_file() else args.php
    try:
        with tempfile.TemporaryDirectory(prefix="pico-tags-pagination-pilot-") as temporary:
            scratch = Path(temporary).resolve()
            for profile in ("baseline", "original-tags", "original-pagination", "original-combined",
                            "tags-control", "pagination-control", "combined", "unknown-filter"):
                site, manifest, preserved, installed = prepare_site(archive, scratch / profile, scratch, sources, profile)
                item = {"profile": profile, "installed_sha256": installed, "observations": [], "modes": []}
                report["profiles"].append(item)
                log_path = output.parent / (output.stem + "-" + profile + ".log")
                with serve(site, php, log_path, item, scratch) as (base, pid):
                    item["server_pid"] = pid
                    for rewrite in (False, True):
                        configure(site, base, rewrite)
                        mode = "rewrite" if rewrite else "query"
                        results = item["observations"]
                        home = observe(base, base, results, mode + ":home")
                        if profile.startswith("original") or profile == "unknown-filter":
                            assert home["http_status"] == 500, (profile, mode, "Original compatibility failure was not reproduced", home)
                            continue
                        assert home["http_status"] == 200, (profile, mode, "Unexpected diagnostic profile failure", home)
                        alpha = observe(canonical(base, "tags/alpha", rewrite), base, results, mode + ":alpha")
                        beta = observe(canonical(base, "tags/beta", rewrite), base, results, mode + ":beta")
                        assert alpha["http_status"] == beta["http_status"] == 200
                        if profile == "baseline":
                            assert home["post_ids"] == GLOBAL_ORDER and alpha["post_ids"] == GLOBAL_ORDER
                        elif profile == "tags-control":
                            assert alpha["post_ids"] == ALPHA and beta["post_ids"] == BETA
                        elif profile == "pagination-control":
                            global_pages = [home]
                            while global_pages[-1]["links"].get("next_page_link"):
                                assert len(global_pages) < 4, "Pagination control loop"
                                target = urljoin(global_pages[-1]["final_url"], global_pages[-1]["links"]["next_page_link"])
                                global_pages.append(observe(target, base, results, mode + ":global-next"))
                            assert all(p["http_status"] == 200 and p["total_pages"] == 3 for p in global_pages)
                            assert [identifier for p in global_pages for identifier in p["post_ids"]] == GLOBAL_ORDER
                        elif profile == "combined":
                            next_url = urljoin(alpha["final_url"], alpha["links"]["next_page_link"])
                            following = observe(next_url, base, results, mode + ":generated-next")
                            previous_url = urljoin(following["final_url"], following["links"]["prev_page_link"])
                            previous = observe(previous_url, base, results, mode + ":generated-prev")
                            direct = observe(canonical(base, "tags/alpha/page/2", rewrite), base, results, mode + ":correct-tagged-page-2-control")
                            visited = alpha["post_ids"] + following["post_ids"]
                            tagged_union = alpha["post_ids"] + direct["post_ids"]
                            positions = [GLOBAL_ORDER.index(identifier) for identifier in visited if identifier in GLOBAL_ORDER]
                            contract = {"mode": mode, "tag_survives_generated_next": following["filter"] == "alpha",
                                "tag_survives_generated_prev": previous["filter"] == "alpha",
                                "first_page_matches_expected": alpha["post_ids"] == ALPHA[:5],
                                "next_page_matches_expected": following["post_ids"] == ALPHA[5:],
                                "previous_matches_first_page": previous["post_ids"] == alpha["post_ids"],
                                "page_numbers_correct": [alpha["page_number"], following["page_number"], previous["page_number"]] == [1, 2, 1],
                                "reached_posts_keep_date_order": len(positions) == len(visited) and all(a < b for a, b in zip(positions, positions[1:])),
                                "total_pages_correct": alpha["total_pages"] == following["total_pages"] == 2,
                                "missing_alpha": [p for p in ALPHA if p not in visited],
                                "repeated_entries": sorted({p for p in visited if visited.count(p) > 1}),
                                "other_tag_entries": [p for p in visited if p not in ALPHA],
                                "other_tag_entries_on_return": [p for p in previous["post_ids"] if p not in ALPHA],
                                "manual_tagged_page_2": {"filter": direct["filter"], "post_ids": direct["post_ids"],
                                    "total_pages": direct["total_pages"], "missing_alpha_across_two_tagged_pages": [p for p in ALPHA if p not in tagged_union]}}
                            contract["contract_passed"] = all(contract[name] for name in (
                                "tag_survives_generated_next", "tag_survives_generated_prev", "first_page_matches_expected",
                                "next_page_matches_expected", "previous_matches_first_page", "page_numbers_correct", "reached_posts_keep_date_order", "total_pages_correct")) and not any(contract[name] for name in ("missing_alpha", "repeated_entries", "other_tag_entries", "other_tag_entries_on_return"))
                            item["modes"].append(contract)
                            if args.browser:
                                browser_dir = output.parent / (output.stem + "-browser-" + mode)
                                command = ["node", str(ROOT / "tests/browser/tags-pagination.mjs"), "--url", base,
                                           "--mode", mode, "--output", str(browser_dir)]
                                if args.executable:
                                    command.extend(["--executable", args.executable])
                                browser = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
                                summary = json.loads((browser_dir / "summary.json").read_text(encoding="utf-8"))
                                report["browser"].append(summary)
                                assert browser.returncode == 0 and summary["experiment_completed"], browser.stdout + browser.stderr
                log = log_path.read_text(encoding="utf-8", errors="replace")
                item["diagnostic_log_lines"] = diagnostic_lines(log_path, scratch)
                if profile.startswith("original"):
                    assert "Plugins using an older API than version 4 found" in log, "The original 500 must be the API compatibility failure"
                elif profile == "unknown-filter":
                    assert 'Unknown "paginate" filter' in log, "The template probe must fail specifically on the missing filter"
                if profile not in ("original-tags", "original-pagination", "original-combined", "unknown-filter"):
                    assert not any(term in log for term in ("Fatal error:", "Warning:", "Deprecated:")), item["diagnostic_log_lines"]
                assert all(digest((site / name).read_bytes()) == value for name, value in preserved.items()), "Native core/default-theme bytes changed"
                item["native_engine_and_default_theme_unchanged"] = True
            report.update(experiment_completed=True, php_version=subprocess.check_output([php, "-r", "echo PHP_VERSION;"], text=True),
                          input_archive_unchanged=digest(archive.read_bytes()) == archive_hash)
            combined = next(p for p in report["profiles"] if p["profile"] == "combined")
            report["http_combined_contract_passed"] = all(m["contract_passed"] for m in combined["modes"])
            if args.browser:
                assert len(report["browser"]) == 2, "Both URL-mode browser experiments must complete"
            report["browser_combined_contract_passed"] = all(b["contract_ok"] for b in report["browser"]) if args.browser else None
            report["combined_contract_passed"] = report["http_combined_contract_passed"] and report["browser_combined_contract_passed"] is not False
            tags_failed = any(o["http_status"] != 200 for p in report["profiles"] if p["profile"] == "original-tags" for o in p["observations"])
            pagination_failed = any(o["http_status"] != 200 for p in report["profiles"] if p["profile"] == "original-pagination" for o in p["observations"])
            report["decision"] = {
                "tags": "adapt API4/Twig3 compatibility" if tags_failed else "original control loaded; original full tag flow needs separate validation",
                "pagination": ("adapt API4 compatibility and tagged filtering/count/link semantics" if pagination_failed else "adapt tagged filtering/count/link semantics")
                    if not report["combined_contract_passed"] else ("adapt API4 compatibility" if pagination_failed else "combined diagnostic contract passed"),
            }
            assert report["input_archive_unchanged"]
    except Exception as error:
        report["harness_error"] = str(error)
        write_json(output, report)
        raise
    write_json(output, report)
    print(json.dumps({key: value for key, value in report.items() if key not in ("profiles", "browser", "sources")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, help="Clean native ZIP built at the integrated baseline")
    parser.add_argument("--sha256", required=True, help="Expected native ZIP SHA-256, checked before extraction/execution")
    parser.add_argument("--php", default="php")
    parser.add_argument("--browser", action="store_true", help="Follow original generated links in no-JS Chromium")
    parser.add_argument("--executable", help="Optional existing Chromium executable")
    parser.add_argument("--output", required=True)
    run(parser.parse_args())
