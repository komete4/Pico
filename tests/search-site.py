#!/usr/bin/env python3
"""Exercise optional PicoSearch on a verified editorial ZIP and real loopback PHP. MIT."""
import argparse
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
from urllib.parse import parse_qs, quote, urlencode, urljoin, urlsplit, urlunsplit
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "search-acceptance"
spec = importlib.util.spec_from_file_location("search_inputs", ROOT / "deploy/k4-lab/prepare.py")
inputs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inputs)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


class SearchDocument(HTMLParser):
    def __init__(self, body):
        super().__init__(convert_charrefs=True)
        self.form, self.inputs, self.results, self.states = None, [], [], []
        self.language, self.inside_form = None, False
        self.feed(body)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "html":
            self.language = attrs.get("lang")
        if tag == "form" and attrs.get("role") == "search":
            assert self.form is None, "Only one search form"
            self.form, self.inside_form = attrs, True
        if tag == "input" and self.inside_form and attrs.get("name"):
            self.inputs.append(attrs)
        if tag == "a" and attrs.get("data-page-id") is not None:
            self.results.append({"id": attrs["data-page-id"], "url": attrs.get("href")})
        if attrs.get("data-pico-search-state"):
            self.states.append(attrs["data-pico-search-state"])

    def handle_endtag(self, tag):
        if tag == "form":
            self.inside_form = False


def page(title, language=None, body="Ordinary public prose.", extra=""):
    return ("---\nTitle: " + title + "\n" + ("Language: " + language + "\n" if language else "")
            + extra + "---\n\n# " + title + "\n\n" + body + "\n")


def canonical(base, identifier, rewrite):
    if identifier == "index":
        return base
    identifier = identifier.removesuffix("/index")
    return base + (quote(identifier, safe="/") if rewrite else "?" + quote(identifier, safe=""))


def prepare(archive, expected, target):
    actual_sha = sha(archive)
    assert not expected or actual_sha == expected.lower(), "Wrong editorial archive SHA-256; nothing extracted"
    inputs.unpack(archive, target)
    manifest = json.loads((target / "lab-manifest.json").read_text(encoding="utf-8"))
    actual = inputs.tree(target)
    assert set(actual) == set(manifest["files_sha256"]) | {"lab-manifest.json"}, "Editorial inventory differs"
    assert all(actual[name] == value for name, value in manifest["files_sha256"].items()), "Editorial hash differs"
    assert manifest["selected_profile"] == "editorial" and manifest["selected_theme"] == "cabros"
    site = target / "pico"
    source = ROOT / "plugins/PicoSearch"
    destination = site / "plugins/PicoSearch"
    assert source.is_dir() and not destination.exists(), "Install the optional source only into the new disposable copy"
    shutil.copytree(source, destination)
    receipt = {"archive_sha256": actual_sha, "candidate_source_commit": manifest["candidate_source_commit"],
               "builder_source_commit": manifest["builder_source_commit"],
               "builder_source_dirty": manifest["builder_source_dirty"],
               "plugin_files_sha256": inputs.tree(source)}
    return site, receipt, actual


def install_fixtures(site):
    def add(identifier, title, language=None, body="Ordinary public prose.", extra=""):
        path = site / "content" / (identifier + ".md")
        assert not path.exists(), ("Never replace an existing source/owner page", identifier)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page(title, language, body, extra), encoding="utf-8", newline="\n")

    for identifier in ("search", "en/search"):
        source = site / "plugins/PicoSearch/examples/content" / (identifier + ".md")
        destination = site / "content" / (identifier + ".md")
        assert source.is_file() and not destination.exists(), "Install the actual optional example without replacing owner content"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(source.read_bytes() + b"\n\nexcludedsearchneedle\n")
    home = site / "content/index.md"
    text = home.read_text(encoding="utf-8")
    assert re.search(r"(?m)^Language: en$", text), "Use the actual English editorial root"
    home.write_text(text + "\nsharedlanguageneedle\n", encoding="utf-8", newline="\n")
    add(PREFIX + "/english-outside", "English outside en", "en", "sharedlanguageneedle")
    add(PREFIX + "/spanish", "Página española", "es", "sharedlanguageneedle")
    add(PREFIX + "/unmarked", "Unmarked owner", None, "unmarkedownerneedle")
    add(PREFIX + "/rank-title", "rankingneedle", "en")
    add(PREFIX + "/rank-body", "Ordinary ranking example", "en", "rankingneedle")
    add(PREFIX + "/zero", "Zero term example", "en", "A public 0 token.")
    for language in ("en", "es"):
        add(PREFIX + "/metadata-" + language, "Public metadata example", language,
            "Ordinary prose and a literal placeholder: %meta.Secret%.",
            "Secret: secretmetadataonlyneedle\nDescription: secretdescriptiononlyneedle\n")
        for suffix, extra in [("hidden", "Hidden: true\n"), ("noindex", "Robots: 'NoIndex, FOLLOW'\n"),
                              ("none", "Robots: none\n"), ("sitemap-false", "Sitemap: false\n"),
                              ("search-false", "Search: false\n"), ("excluded", ""),
                              ("pruned", ""), ("404", ""), ("_draft", ""), (".draft", "")]:
            add(PREFIX + "/" + language + "/" + suffix, "Excluded fixture", language,
                "excludedsearchneedle", extra)
        add(PREFIX + "/" + language + "/broken", "[broken", language, "excludedsearchneedle")
    late = site / "plugins/ZzzSearchAfter.php"
    assert not late.exists()
    late.write_text("""<?php
class ZzzSearchAfter extends AbstractPicoPlugin {
    public const API_VERSION = 4;
    protected $enabled = true;
    public function onPagesLoaded(array &$pages): void {
        unset($pages['search-acceptance/en/pruned'], $pages['search-acceptance/es/pruned']);
    }
}
""", encoding="utf-8", newline="\n")


def run(args):
    archive = Path(args.archive).resolve()
    output = Path(args.output).resolve()
    php = str(Path(args.php).resolve()) if Path(args.php).is_file() else args.php
    report = {"status": "running", "requests": [], "phases": [], "browser": [],
              "limits": ["Disposable editorial copy and synthetic fixtures; no production or human-session claim",
                         "Loopback development router at a root mount; no production server-profile claim"]}
    initial_sha = sha(archive)
    try:
        with tempfile.TemporaryDirectory(prefix="pico-search-acceptance-") as temporary:
            stage = Path(temporary)
            site, receipt, original = prepare(archive, args.sha256, stage / "installation")
            report["input"] = receipt
            install_fixtures(site)
            config = site / "config/config.yml"
            original_config = config.read_text(encoding="utf-8")
            assert not re.search(r"(?m)^(PicoSearch|search_excludes):", original_config)
            # Opt-in navigation only in the disposable evaluation copy.
            original_config = original_config.replace("- {page: en/project, label: Project}",
                "- {page: en/project, label: Project}\n                - {page: en/search, label: Search}")
            original_config = original_config.replace("- {page: proyecto, label: Proyecto}",
                "- {page: proyecto, label: Proyecto}\n                - {page: search, label: Buscar}")
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", 0))
                port = probe.getsockname()[1]
            base = f"http://127.0.0.1:{port}/"

            def configure(rewrite, enabled, english_route=None, autoescape=None):
                text = re.sub(r"(?m)^base_url:.*$", "base_url: " + base, original_config)
                text = re.sub(r"(?m)^rewrite_url:.*$", "rewrite_url: " + str(rewrite).lower(), text)
                if autoescape is not None:
                    text = re.sub(r"(?m)^(\s*)autoescape:.*$", r"\g<1>autoescape: " + str(autoescape).lower(), text)
                if (site / "content/en/search/index.md").is_file():
                    text = text.replace("page: en/search, label: Search", "page: en/search/index, label: Search")
                if enabled is not None:
                    text += "\nPicoSearch:\n    enabled: " + str(enabled).lower() + "\n"
                    if english_route:
                        text += "    pages: {es: search, en: " + english_route + "}\n"
                text += "\nsearch_excludes:\n    - search-acceptance/en/excluded\n    - search-acceptance/es/excluded\n"
                config.write_text(text, encoding="utf-8", newline="\n")

            def request(url, expected=200):
                assert url.startswith(base), "Never request a non-loopback page from this fixture"
                try:
                    response = urllib.request.urlopen(url, timeout=15)
                except urllib.error.HTTPError as error:
                    response = error
                with response:
                    body = response.read().decode("utf-8")
                    report["requests"].append({"url": url, "status": response.status, "final_url": response.url})
                    assert response.status == expected, (url, response.status, body[:300])
                    return SearchDocument(body), body, response.url

            def submit(language, query, rewrite):
                identifier = "search" if language == "es" else "en/search"
                doc, _, _ = request(canonical(base, identifier, rewrite))
                assert doc.form and doc.form.get("method", "get").lower() == "get", ("GET search form missing", identifier, doc.language)
                assert doc.language == language
                fields = [(field["name"], query if field["name"] == "q" else field.get("value", ""))
                          for field in doc.inputs if field.get("type", "text") in ("hidden", "text", "search")]
                assert len([name for name, _ in fields if name == "q"]) == 1
                # HTML GET submission replaces the action query; do not hide the old routing defect.
                action = urlsplit(urljoin(canonical(base, identifier, rewrite), doc.form.get("action", "")))
                target = urlunsplit((action.scheme, action.netloc, action.path, urlencode(fields), ""))
                result, body, final_url = request(target)
                assert result.language == language
                assert final_url.startswith(canonical(base, identifier, rewrite) + ("&" if not rewrite else "?") + "q="), ("Canonical submitted URL", final_url)
                assert parse_qs(urlsplit(final_url).query, keep_blank_values=True).get("q") == [query], ("Exact submitted query", final_url, query)
                return result, body

            def expect(language, query, rewrite, ids=None, first=None, state="results"):
                doc, body = submit(language, query, rewrite)
                actual_ids = [entry["id"] for entry in doc.results]
                assert len(actual_ids) == len(set(actual_ids)), ("Duplicate result IDs", actual_ids)
                if ids is not None:
                    assert set(actual_ids) == set(ids), (language, query, actual_ids, ids)
                if first:
                    assert actual_ids and actual_ids[0] == first, (language, query, actual_ids, first)
                assert state in doc.states, (language, query, doc.states)
                for entry in doc.results:
                    assert entry["url"] == canonical(base, entry["id"], rewrite), entry
                report["phases"].append({"mode": "rewrite" if rewrite else "query", "language": language,
                                         "query": query, "result_ids": actual_ids, "state": state})
                return doc, body

            def browser(rewrite, disabled=False, alias=False):
                folder = output.parent / (output.stem + ("-disabled" if disabled else "-alias" if alias else "") + ("-rewrite" if rewrite else "-query"))
                command = ["node", str(ROOT / "tests/browser/search.mjs"), "--url", base,
                           "--mode", "rewrite" if rewrite else "query", "--output", str(folder),
                           "--phase", "directory-index" if alias else "disabled" if disabled else "regular"]
                if args.executable:
                    command.extend(["--executable", args.executable])
                if disabled:
                    command.append("--disabled")
                completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
                summary = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
                report["browser"].append(summary)
                assert completed.returncode == 0 and summary["status"] == "passed", completed.stdout + completed.stderr

            configure(False, None)
            log_path = stage / "php.log"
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
                    for language, identifier in [("en", "en/search"), ("es", "search")]:
                        doc, _, _ = request(canonical(base, identifier, False))
                        assert not doc.form and not doc.results, "Installing the plugin must not enable it"
                    for rewrite in (False, True):
                        configure(rewrite, True)
                        expect("en", "Your first page", rewrite, first="en/learn/first-page")
                        expect("es", "Tu primera página", rewrite, first="aprender/primera-pagina")
                        expect("en", "processor", rewrite, ids=["en/learn/first-page"])
                        expect("es", "procesador", rewrite, ids=["aprender/primera-pagina"])
                        expect("en", "rankingneedle", rewrite, ids=[PREFIX + "/rank-title", PREFIX + "/rank-body"], first=PREFIX + "/rank-title")
                        zero, _ = expect("en", "0", rewrite)
                        assert PREFIX + "/zero" in [entry["id"] for entry in zero.results], "String 0 is a real query, not empty"
                        expect("en", "sharedlanguageneedle", rewrite, ids=["index", PREFIX + "/english-outside"])
                        expect("es", "sharedlanguageneedle", rewrite, ids=[PREFIX + "/spanish"])
                        expect("es", "unmarkedownerneedle", rewrite, ids=[PREFIX + "/unmarked"])
                        expect("en", "unmarkedownerneedle", rewrite, ids=[], state="none")
                        for language in ("en", "es"):
                            for query in ("secretmetadataonlyneedle", "secretdescriptiononlyneedle", "excludedsearchneedle", "noresultsuniquezzq"):
                                expect(language, query, rewrite, ids=[], state="none")
                            expect(language, "", rewrite, ids=[], state="empty")
                        attack = '\"><script>picoSearchInjected=1</script>'
                        _, body = expect("en", attack, rewrite, ids=[], state="none")
                        assert "<script>picoSearchInjected" not in body, "Search query must stay escaped"
                        configure(rewrite, True, autoescape=False)
                        _, body = expect("en", attack, rewrite, ids=[], state="none")
                        report["phases"][-1]["global_autoescape"] = False
                        assert "<script>picoSearchInjected" not in body, "Search query remains escaped with global autoescape disabled"
                        configure(rewrite, True)
                        doc, _, _ = request(canonical(base, "en/search", rewrite) + ("?" if rewrite else "&") + "q%5B%5D=array")
                        assert "empty" in doc.states and not doc.results, "Array query must not warn or search arbitrary metadata"
                        for malformed in ("q=%FF", "q=line%0Abreak"):
                            doc, _, _ = request(canonical(base, "en/search", rewrite) + ("?" if rewrite else "&") + malformed)
                            assert "empty" in doc.states and not doc.results, "Invalid UTF-8/control input is rejected without a warning"
                        if args.browser:
                            browser(rewrite)
                        # Directory-index targets keep Pico's canonical URL; a raw ID comparison
                        # incorrectly treats en/search/index as a different search page.
                        source = (site / "content/en/search.md").resolve()
                        alias = (site / "content/en/search/index.md").resolve()
                        assert source.is_relative_to(site.resolve()) and alias.is_relative_to(site.resolve())
                        assert source.is_file() and not alias.exists()
                        alias.parent.mkdir()
                        source.rename(alias)
                        try:
                            for configured in (None, "en/search/index"):
                                configure(rewrite, True, configured)
                                expect("en", "Your first page", rewrite, first="en/learn/first-page")
                                raw_route = base + ("en/search/index" if rewrite else "?en%2Fsearch%2Findex")
                                doc, _, _ = request(raw_route + ("?" if rewrite else "&") + "q=processor")
                                assert [entry["id"] for entry in doc.results] == ["en/learn/first-page"]
                            if args.browser:
                                browser(rewrite, alias=True)
                        finally:
                            assert alias.resolve().is_relative_to(site.resolve()) and not source.exists()
                            alias.rename(source)
                            alias.parent.rmdir()
                        configure(rewrite, False)
                        for language, identifier, unavailable in [("en", "en/search", "Search is unavailable on this site."),
                                                                   ("es", "search", "La búsqueda no está disponible en este sitio.")]:
                            doc, body, _ = request(canonical(base, identifier, rewrite))
                            assert doc.language == language and unavailable in body
                            assert not doc.form and not doc.results, "Disabled search retains a safe static page"
                            request(canonical(base, "index" if language == "en" else "es", rewrite))
                        if args.browser:
                            browser(rewrite, disabled=True)
                    assert server.poll() is None
                    report["one_server_process"] = True
                finally:
                    server.terminate()
                    server.wait(timeout=15)
            log_text = log_path.read_text(encoding="utf-8", errors="replace")
            assert not any(term in log_text for term in ("Fatal error:", "Warning:", "Deprecated:")), log_text
            for name, expected in original.items():
                if name.startswith("pico/") and not name.startswith(("pico/content/", "pico/config/")):
                    assert sha(stage / "installation" / name) == expected, ("Native/editorial engine bytes changed", name)
            assert sha(archive) == initial_sha, "Never modify the input ZIP"
            report.update(status="pass", http_requests=len(report["requests"]),
                          php_version=subprocess.check_output([php, "-r", "echo PHP_VERSION;"], text=True),
                          source_archive_unchanged=True, native_engine_unchanged=True)
    except Exception as error:
        report.update(status="failed", error=str(error))
        write_json(output, report)
        raise
    write_json(output, report)
    print(json.dumps({key: value for key, value in report.items() if key not in ("requests", "phases", "browser")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, help="Actual editorial Pico Lab ZIP")
    parser.add_argument("--sha256", help="Expected input SHA-256, before extraction")
    parser.add_argument("--php", default="php")
    parser.add_argument("--browser", action="store_true", help="Run the locked Playwright no-JavaScript journeys too")
    parser.add_argument("--executable", help="Optional existing Chromium/Chrome executable")
    parser.add_argument("--output", required=True)
    run(parser.parse_args())
