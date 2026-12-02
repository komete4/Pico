#!/usr/bin/env python3
"""Exercise the mapped EN/ES manual from actual archives on loopback. MIT."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import socket
import subprocess
import tempfile
import time
from urllib.parse import quote, unquote, urldefrag, urljoin, urlsplit
import urllib.error
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("bilingual_manual", ROOT / "tests/manual-site.py")
manual = importlib.util.module_from_spec(spec)
spec.loader.exec_module(manual)


class Document(manual.Document):
    def __init__(self, body):
        self.language = None
        self.alternates = []
        self.navigation = []
        self.switch = []
        self.nav_stack = []
        self.switch_text = None
        super().__init__(body)

    def handle_starttag(self, tag, values):
        super().handle_starttag(tag, values)
        attrs = dict(values)
        if tag == "html":
            self.language = attrs.get("lang")
        if tag == "nav":
            self.nav_stack.append("language-switch" in attrs.get("class", "").split())
        if tag == "link" and "alternate" in attrs.get("rel", "").split() and attrs.get("hreflang"):
            self.alternates.append((attrs["hreflang"], attrs.get("href")))
        if tag == "a" and attrs.get("href") and self.nav_stack and not any(self.nav_stack):
            self.navigation.append(attrs["href"])
        if tag in ("a", "span") and any(self.nav_stack) and (
                attrs.get("href") or attrs.get("aria-current") == "true"):
            self.switch_text = {"tag": tag, "attrs": attrs, "text": ""}
            self.switch.append(self.switch_text)
        if attrs.get("poster"):
            self.resources.append(attrs["poster"])
        if tag in ("iframe", "embed") and attrs.get("src"):
            self.resources.append(attrs["src"])
        if tag == "object" and attrs.get("data"):
            self.resources.append(attrs["data"])
        if attrs.get("srcset") and not attrs["srcset"].lstrip().startswith("data:"):
            self.resources.extend(item.strip().split()[0] for item in attrs["srcset"].split(",") if item.strip())

    def handle_endtag(self, tag):
        super().handle_endtag(tag)
        if tag in ("a", "span"):
            self.switch_text = None
        if tag == "nav":
            self.nav_stack.pop()

    def handle_data(self, data):
        super().handle_data(data)
        if self.switch_text is not None:
            self.switch_text["text"] += data


def route_id(identifier):
    return "" if identifier == "index" else identifier.removesuffix("/index")


def page_url(base, identifier, rewrite):
    route = route_id(identifier)
    return base + (("" if rewrite else "?") + quote(route, safe="/") if route else "")


def same_url(left, right):
    return unquote(urldefrag(left)[0]) == unquote(urldefrag(right)[0])


def switch_check(document, language, counterpart, fallback=False):
    for item in document.switch:
        visible = " ".join(item["text"].split())
        accessible = " ".join(item["attrs"].get("aria-label", "").split())
        assert visible and re.search(r"(?<!\w)" + re.escape(visible.casefold()) + r"(?!\w)", accessible.casefold()), (
            "Accessible language name must contain its complete visible label", visible, accessible)
    current = [item for item in document.switch if item["attrs"].get("aria-current") == "true"]
    assert len(current) == 1 and current[0]["tag"] == "span", ("One current-language span", current)
    assert current[0]["attrs"].get("lang") == language and current[0]["text"].strip(), current
    other = "es" if language == "en" else "en"
    links = [item for item in document.switch if item["tag"] == "a"]
    assert len(links) == 1 and links[0]["attrs"].get("hreflang") == other, ("One other-language link", links)
    assert same_url(links[0]["attrs"]["href"], counterpart), ("Wrong translated unit", links, counterpart)
    if fallback:
        assert re.search(r"\b(home|inicio)\b", links[0]["text"], re.I), ("Home fallback must be visible", links)


def check_mode(site, php, yaml, contract, rewrite, temporary, theme, browser=False, executable=None, routes_path=None, browser_output=None):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    base = f"http://127.0.0.1:{port}/"
    config = site / "config/config.yml"
    original_config = config.read_bytes()
    text = re.sub(r"(?m)^base_url:.*$", "base_url: " + base, original_config.decode("utf-8"))
    text = re.sub(r"(?m)^rewrite_url:.*$", "rewrite_url: " + str(rewrite).lower(), text)
    text = re.sub(r"(?m)^theme:.*$", "theme: " + theme, text)
    config.write_text(text, encoding="utf-8", newline="\n")
    owner = site / "content/hola.md"
    assert not owner.exists(), "Never overwrite an actual owner's hola.md"
    owner_bytes = ('---\r\nTitle: Owner fixture\r\nDescription: Synthetic unpaired owner content\r\n'
                   '---\r\n\r\n# Owner fixture\r\n\r\nMis palabras: áéíóú.\r\n').encode("utf-8")
    owner.write_bytes(owner_bytes)
    mode = "rewrite" if rewrite else "query"
    log_path = temporary / (theme + "-" + mode + ".log")
    cache, documents = {}, {}
    calls = 0
    ids = {name.removesuffix(".md"): meta for name, meta in yaml["pages"].items()}
    ids["hola"] = {"Language": "es"}
    aliases = {route_id(identifier): identifier for identifier in ids}
    errors = {identifier for identifier in ids if identifier.rsplit("/", 1)[-1] == "404"}
    pairs = {entry[language]: entry for entry in contract["routes"] for language in contract["languages"]}
    legacy_fragments = json.loads((ROOT / "tests/fixtures/bilingual-spanish-fragments.json").read_text(encoding="utf-8"))
    assert legacy_fragments["source_commit"] == contract["base_source"], "Spanish fragment baseline belongs to another source"

    def identify(url):
        parsed = urlsplit(url)
        route = unquote(parsed.query.split("&", 1)[0] if parsed.query else parsed.path).strip("/")
        return aliases.get(route, route or "index")

    def navigation_check(parsed, url, language):
        for href in parsed.navigation:
            target = urljoin(url, href)
            if urlsplit(target).netloc != urlsplit(base).netloc or (urlsplit(target).fragment and same_url(target, url)):
                continue
            target_id = identify(target)
            assert target_id in ids and target_id not in errors, (url, "Unknown navigation page", target)
            target_language = ids[target_id].get("Language", yaml["config"]["language"])
            assert target_language == language, (url, "Mixed-language navigation", target, target_language)

    with log_path.open("w+", encoding="utf-8") as log:
        server = subprocess.Popen([php, "-S", f"127.0.0.1:{port}", "-t", str(site),
                                   str(ROOT / "scripts/preview.php")], stdout=log, stderr=log)
        try:
            def request(url, expected=200):
                nonlocal calls
                url = urldefrag(url)[0]
                if url not in cache:
                    try:
                        response = urllib.request.urlopen(url, timeout=15)
                    except urllib.error.HTTPError as error:
                        response = error
                    with response:
                        cache[url] = (response.status, response.read(), response.headers.get("Content-Type", ""))
                    calls += 1
                status, body, content_type = cache[url]
                assert status == expected, (theme, mode, url, status, expected, body[:300])
                assert not any(term in body for term in (b"Fatal error:", b"Warning:", b"Deprecated:")), url
                return body, content_type

            def document(url, expected=200):
                body, content_type = request(url, expected)
                assert "text/html" in content_type, (url, content_type)
                parsed = Document(body.decode("utf-8"))
                expected_scripts = [base + "themes/cabros/appearance.js"] if theme == "cabros" else []
                assert parsed.h1 == 1 and parsed.scripts == expected_scripts and not parsed.unsafe, (url, "Invalid content semantics")
                documents[url] = parsed
                return parsed

            for attempt in range(80):
                if server.poll() is not None:
                    raise RuntimeError(log_path.read_text(encoding="utf-8"))
                try:
                    request(base)
                    break
                except (OSError, urllib.error.URLError):
                    time.sleep(.1)
            else:
                raise RuntimeError("Bilingual loopback preview did not start")

            for identifier, meta in ids.items():
                if identifier in errors:
                    continue
                url = page_url(base, identifier, rewrite)
                parsed = document(url)
                language = meta.get("Language", yaml["config"]["language"])
                assert parsed.language == language, (url, "HTML language", parsed.language, language)
                assert len(parsed.canonical) == 1 and same_url(parsed.canonical[0], url), (url, parsed.canonical)
                assert parsed.current and all(same_url(value, url) for value in parsed.current), (url, "Wrong current-page marker", parsed.current)
                entry = pairs.get(identifier)
                if entry is None and isinstance(meta.get("Translations"), dict):
                    other = "es" if language == "en" else "en"
                    target = meta["Translations"].get(other)
                    if target is not None:
                        assert target in ids and target not in errors, (identifier, "Missing declared translation", target)
                        assert ids[target].get("Language") == other, (identifier, "Wrong counterpart language", target)
                        assert ids[target].get("Translations", {}).get(language) == identifier, (identifier, "Nonreciprocal declared pair", target)
                        entry = {language: identifier, other: target}
                if entry:
                    expected = {lang: page_url(base, entry[lang], rewrite) for lang in contract["languages"]}
                    expected["x-default"] = expected["en"]
                    assert len(parsed.alternates) == len(expected), (url, parsed.alternates)
                    actual = dict(parsed.alternates)
                    assert set(actual) == set(expected) and all(same_url(actual[key], value) for key, value in expected.items()), (url, actual, expected)
                    other = "es" if language == "en" else "en"
                    switch_check(parsed, language, expected[other])
                else:
                    assert not parsed.alternates, (url, "Unpaired content invents hreflang", parsed.alternates)
                    switch_check(parsed, language, page_url(base, "index" if language == "es" else "es", rewrite), True)
                navigation_check(parsed, url, language)

            # An incomplete declaration must not advertise even a self alternate.
            # Mutate only this synthetic temporary owner fixture, then restore its
            # exact bytes and evict cached responses before the browser checks.
            owner_url = page_url(base, "hola", rewrite)
            owner_translation_cases = {
                "self_only": "Language: es\r\nTranslations:\r\n    es: hola\r\n",
                "dangling_peer": "Language: es\r\nTranslations:\r\n    es: hola\r\n    en: en/missing-owner-translation\r\n",
                "nonreciprocal_peer": "Language: es\r\nTranslations:\r\n    es: hola\r\n    en: en/install\r\n",
            }
            try:
                for case, metadata in owner_translation_cases.items():
                    variant = owner_bytes.replace(b"---\r\n\r\n", metadata.encode("utf-8") + b"---\r\n\r\n", 1)
                    assert variant != owner_bytes
                    owner.write_bytes(variant)
                    cache.pop(owner_url, None)
                    parsed = document(owner_url)
                    assert parsed.language == "es", (case, "Owner language changed")
                    assert len(parsed.canonical) == 1 and same_url(parsed.canonical[0], owner_url), (case, parsed.canonical)
                    assert not parsed.alternates, (case, "Incomplete owner pair invents hreflang", parsed.alternates)
                    switch_check(parsed, "es", page_url(base, "index", rewrite), True)
                    assert owner.read_bytes() == variant, (case, "Rendering changed the owner fixture")
            finally:
                owner.write_bytes(owner_bytes)
                cache.pop(owner_url, None)
                documents.pop(owner_url, None)
            document(owner_url)

            # Every previous Spanish chapter ID works through query, directory-index
            # aliases and percent-encoded nested routing; root/404 changes are explicit.
            preserved = 0
            for entry in contract["routes"]:
                if entry["previous_es"] in (None, "index", "404"):
                    continue
                old = entry["previous_es"]
                routes = [base + "?" + quote(route_id(old), safe="/"), base + "?" + quote(old, safe="")]
                if rewrite:
                    routes += [base + quote(route_id(old), safe="/"), base + quote(route_id(old), safe="")]
                for url in set(routes):
                    parsed = document(url)
                    assert parsed.language == "es" and len(parsed.canonical) == 1
                    assert same_url(parsed.canonical[0], page_url(base, entry["es"], rewrite)), (url, parsed.canonical)
                    preserved += 1

            error_routes = {"404": "en", "en/404": "en", "es/404": "es",
                            "missing-bilingual-page": "en", "en/missing-bilingual-page": "en",
                            "es/missing-bilingual-page": "es"}
            for route, language in error_routes.items():
                parsed = document(page_url(base, route, rewrite), 404)
                assert parsed.language == language, (route, "Wrong localized error", parsed.language)
                assert "noindex" in parsed.meta.get("robots", "").lower(), (route, parsed.meta)
                assert not parsed.canonical and not parsed.alternates and not parsed.current, (route, "Error advertises real content")
                navigation_check(parsed, page_url(base, route, rewrite), language)

            original_fragments = 0
            for entry in contract["routes"]:
                previous = entry["previous_es"]
                if previous is None:
                    continue
                expected = set(legacy_fragments["fragments"][previous])
                url = page_url(base, entry["es"], rewrite)
                assert expected <= documents[url].ids, (url, "Original Spanish fragment removed", sorted(expected - documents[url].ids))
                original_fragments += len(expected)

            links = fragments = resources = 0
            for url, parsed in list(documents.items()):
                for href in parsed.links:
                    target = urljoin(url, href)
                    if urlsplit(target).netloc != urlsplit(base).netloc:
                        manual.assert_public_external(target)
                        continue
                    expected = 404 if identify(target) in errors or identify(target) in error_routes else 200
                    body, _ = request(target, expected)
                    links += 1
                    fragment = unquote(urlsplit(target).fragment)
                    if fragment:
                        assert fragment in Document(body.decode("utf-8")).ids, (url, "Missing fragment", target)
                        fragments += 1
                for resource in parsed.resources:
                    target = urljoin(url, resource)
                    assert urlsplit(target).netloc == urlsplit(base).netloc, (url, "External asset", target)
                    data, content_type = request(target)
                    assert data, (target, "Empty asset")
                    resources += 1
                    if "text/css" in content_type:
                        css = data.decode("utf-8")
                        assert not re.search(r"@import\b", css), (target, "Unexpected CSS import")
                        for item in re.findall(r"url\(\s*['\"]?([^)'\"]+)", css):
                            asset = urljoin(target, item.strip())
                            assert urlsplit(asset).netloc == urlsplit(base).netloc, (target, "External CSS asset", asset)
                            request(asset)
            assert owner.read_bytes() == owner_bytes, "Rendering changed the owner's exact Markdown bytes"
            browser_result = None
            if browser:
                browser_path = (browser_output / (theme + "-" + mode)) if browser_output else temporary / (theme + "-" + mode + "-browser")
                inventory_path = temporary / (theme + "-" + mode + "-inventory.json")
                manual.builder.write_json(inventory_path, {"pages": {
                    identifier: {key: meta[key] for key in ("Language", "Translations") if key in meta}
                    for identifier, meta in ids.items()}})
                command = ["node", str(ROOT / "tests/browser/bilingual.mjs"), "--url", base,
                           "--routes", str(routes_path or ROOT / "docs/revival/i18n-routes.json"), "--owner", "hola",
                           "--inventory", str(inventory_path),
                           "--mode", mode, "--output", str(browser_path)]
                if executable:
                    command += ["--executable", executable]
                subprocess.run(command, cwd=ROOT, check=True)
                summary = json.loads((browser_path / "summary.json").read_text(encoding="utf-8"))
                browser_result = {"status": summary["status"], "cases": len(summary["cases"]),
                                  "failures": summary["failures"], "versions": summary["versions"],
                                  "javascriptEnabled": False}
            assert owner.read_bytes() == owner_bytes, "Evaluation changed the owner's exact Markdown bytes"
            return {"theme": theme, "mode": mode, "source_real_pages": len(ids) - len(errors) - 1,
                    "owner_fixture_pages": 1, "browser": browser_result,
                    "http_requests": calls, "preserved_spanish_route_checks": preserved,
                    "internal_link_occurrences": links, "fragment_occurrences": fragments,
                    "asset_occurrences": resources, "localized_error_checks": len(error_routes),
                    "incomplete_owner_translation_checks": list(owner_translation_cases),
                    "original_spanish_fragments_preserved": original_fragments,
                    "owner_fixture_exact_bytes_preserved": True}
        finally:
            server.terminate()
            server.wait(timeout=15)
            owner.unlink()
            config.write_bytes(original_config)
            log_text = log_path.read_text(encoding="utf-8")
            assert not any(term in log_text for term in ("Fatal error:", "Warning:", "Deprecated:")), log_text


def check(args):
    php = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    contract = json.loads(Path(args.routes).read_text(encoding="utf-8"))
    assert contract["languages"] == ["en", "es"] and contract["root_language"] == "en"
    assert contract["unmarked_owner_content_language"] == "es"
    with tempfile.TemporaryDirectory(prefix="pico-bilingual-test-") as temporary:
        stage = Path(temporary)
        manual.builder.inputs.unpack(Path(args.archive), stage)
        manifest = json.loads((stage / "lab-manifest.json").read_text(encoding="utf-8"))
        actual = manual.builder.tree(stage)
        assert set(actual) == set(manifest["files_sha256"]) | {"lab-manifest.json"}
        assert all(actual[name] == value for name, value in manifest["files_sha256"].items()), "Manual ZIP hash mismatch"
        site = stage / "pico"
        native = json.loads((stage / "candidate-build-manifest.json").read_text(encoding="utf-8"))
        assert native["source_commit"] == manifest["candidate_source_commit"]
        original = manual.builder.tree(site)
        assert all(original.get(name) == value for name, value in native["files_sha256"].items()
                   if not name.startswith(("content/", "config/"))), "Native engine/default theme changed"
        if args.theme_archive:
            with zipfile.ZipFile(args.theme_archive) as source:
                theme_manifest = json.loads(source.read("cabros-manifest.json"))
                assert set(source.namelist()) == set(theme_manifest["files_sha256"]) | {"cabros-manifest.json"}
                for name, digest in theme_manifest["files_sha256"].items():
                    assert name.startswith("themes/cabros/") and ".." not in Path(name).parts and "\\" not in name
                    data = source.read(name)
                    assert manual.builder.digest(data) == digest, ("CabrOS ZIP hash mismatch", name)
                    target = site / name
                    assert not target.exists() or target.read_bytes() == data, ("Optional theme would replace a different site file", name)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(data)
        before = manual.builder.tree(site)
        yaml = manual.read_yaml(site, php)
        selected = args.theme or yaml["config"]["theme"]
        assert selected in ("lab", "cabros"), ("Expected an actual bilingual lab/CabrOS artifact", selected)
        themes = list(dict.fromkeys([selected, "cabros"])) if args.theme_archive and not args.theme else [selected]
        assert yaml["config"]["language"] == "es", "Unmarked owner content must retain the real Spanish fallback"
        for entry in contract["routes"]:
            for language in contract["languages"]:
                meta = yaml["pages"][entry[language] + ".md"]
                assert meta.get("Language") == language, (entry[language], "Shipped Language must be explicit")
        assert yaml["pages"]["en/404.md"].get("Language") == "en"
        assert all(meta.get("Language") in contract["languages"] for meta in yaml["pages"].values())
        browser_output = Path(args.output).resolve().with_name(Path(args.output).stem + "-browser") if args.output else None
        modes = [check_mode(site, php, yaml, contract, rewrite, stage, theme, args.browser, args.executable, Path(args.routes).resolve(), browser_output)
                 for theme in themes for rewrite in (False, True)]
        assert before == manual.builder.tree(site), "Tests changed site/owner bytes after rollback"
        assert all(manual.builder.tree(site).get(name) == digest for name, digest in original.items()), "Optional theme changed original bytes"
        result = {"status": "pass", "archive_sha256": manual.builder.digest(Path(args.archive).read_bytes()),
                  "source_commit": manifest["demo_source_commit"], "mapped_units": len(contract["routes"]),
                  "yaml_pages": len(yaml["pages"]), "modes": modes, "site_bytes_preserved": True,
                  "human_usability_completed": False,
                  "limits": ["Synthetic owner fixture only; no real owner's hola.md read or changed",
                             "Loopback root query/rewrite profiles; no server or deployment acceptance",
                             "External navigation checked but never fetched; no human/actual-zoom result"]}
        if args.output:
            output = Path(args.output)
            output.parent.mkdir(parents=True, exist_ok=True)
            manual.builder.write_json(output, result)
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, help="Actual bilingual manual ZIP")
    parser.add_argument("--theme-archive", help="Actual optional CabrOS ZIP; also tests CabrOS if supplied")
    parser.add_argument("--theme", choices=["lab", "cabros"], help="Select one installed theme; default uses the artifact's configured theme")
    parser.add_argument("--routes", default=str(ROOT / "docs/revival/i18n-routes.json"))
    parser.add_argument("--php", default="php")
    parser.add_argument("--output")
    parser.add_argument("--browser", action="store_true", help="Run no-JS browser checks against these temporary sites")
    parser.add_argument("--executable", help="Optional Chromium executable for --browser")
    check(parser.parse_args())
