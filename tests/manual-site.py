#!/usr/bin/env python3
"""Validate the actual manual ZIP, YAML, all page links and local HTTP rendering. MIT."""
import argparse
from datetime import datetime
from html.parser import HTMLParser
import importlib.util
import ipaddress
import json
from pathlib import Path
import re
import socket
import subprocess
import tempfile
import time
from urllib.parse import unquote, urldefrag, urljoin, urlsplit
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("pico_lab_builder", ROOT / "scripts/build-lab.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class Document(HTMLParser):
    def __init__(self, body):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.in_title = False
        self.h1 = 0
        self.ids = set()
        self.links = []
        self.resources = []
        self.meta = {}
        self.canonical = []
        self.scripts = []
        self.unsafe = []
        self.current = []
        self.times = []
        self.current_time = None
        self.in_page_meta = False
        self.page_meta_text = ""
        self.feed(body)

    def handle_starttag(self, tag, values):
        attributes = dict(values)
        if tag == "title":
            self.in_title = True
        if tag == "h1":
            self.h1 += 1
        if tag == "time":
            self.current_time = {"datetime": attributes.get("datetime"), "text": ""}
            self.times.append(self.current_time)
        if tag == "p" and "page-meta" in attributes.get("class", "").split():
            self.in_page_meta = True
        if attributes.get("id"):
            assert attributes["id"] not in self.ids, ("duplicate HTML id", attributes["id"])
            self.ids.add(attributes["id"])
        if tag == "meta" and attributes.get("name"):
            self.meta[attributes["name"].lower()] = attributes.get("content", "")
        if tag in ("a", "area") and attributes.get("href"):
            self.links.append(attributes["href"])
            if attributes.get("aria-current") == "page":
                self.current.append(attributes["href"])
        if tag == "link" and attributes.get("href"):
            if "canonical" in attributes.get("rel", "").split():
                self.canonical.append(attributes["href"])
            elif "stylesheet" in attributes.get("rel", "").split():
                self.resources.append(attributes["href"])
        if tag in ("img", "source", "audio", "video") and attributes.get("src"):
            self.resources.append(attributes["src"])
        if tag == "img":
            assert "alt" in attributes, "Every image needs an alt attribute"
        if tag == "script":
            self.scripts.append(attributes.get("src", "inline"))
        for key, value in attributes.items():
            if key.lower().startswith("on") or (key.lower() in ("href", "src") and value and value.lstrip().lower().startswith("javascript:")):
                self.unsafe.append((tag, key, value))

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "time":
            self.current_time = None
        if tag == "p":
            self.in_page_meta = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.current_time is not None:
            self.current_time["text"] += data
        if self.in_page_meta:
            self.page_meta_text += data


def read_yaml(site, php):
    code = r'''
require $argv[1] . '/vendor/autoload.php';
$root = $argv[1];
$result = ['pages' => [], 'yaml_examples' => 0, 'frontmatter_examples' => 0,
    'config' => Symfony\Component\Yaml\Yaml::parseFile($root . '/config/config.yml')];
$iterator = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($root . '/content', FilesystemIterator::SKIP_DOTS));
foreach ($iterator as $file) {
    if ($file->getExtension() !== 'md') { continue; }
    $raw = file_get_contents($file->getPathname());
    if (!preg_match('/\A(?:\xEF\xBB\xBF)?---\R(.*?)\R---(?:\R|$)/s', $raw, $match)) {
        throw new RuntimeException('Missing YAML front matter: ' . $file->getPathname());
    }
    $meta = Symfony\Component\Yaml\Yaml::parse($match[1]);
    if (!is_array($meta) || !is_string($meta['Title'] ?? null) || !is_string($meta['Description'] ?? null)
        || trim($meta['Title']) === '' || trim($meta['Description']) === '') {
        throw new RuntimeException('Every real manual page needs Title and Description: ' . $file->getPathname());
    }
    $relative = str_replace('\\', '/', substr($file->getPathname(), strlen($root . '/content/')));
    $result['pages'][$relative] = $meta;
    preg_match_all('/^```(?:yaml|yml)[ \t]*\R(.*?)^```[ \t]*$/ms', $raw, $examples);
    foreach ($examples[1] as $example) {
        Symfony\Component\Yaml\Yaml::parse($example);
        $result['yaml_examples']++;
    }
    preg_match_all('/^```(?:markdown|md)[ \t]*\R(.*?)^```[ \t]*$/ms', $raw, $markdownExamples);
    foreach ($markdownExamples[1] as $example) {
        if (preg_match('/\A---\R(.*?)\R---(?:\R|$)/s', $example, $frontmatter)) {
            Symfony\Component\Yaml\Yaml::parse($frontmatter[1]);
            $result['frontmatter_examples']++;
        }
    }
}
ksort($result['pages']);
echo json_encode($result, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE);
'''
    completed = subprocess.run([php, "-r", code, str(site)], text=True, encoding="utf-8", capture_output=True)
    if completed.returncode:
        raise RuntimeError("Symfony YAML validation failed:\n" + completed.stdout + completed.stderr)
    return json.loads(completed.stdout)


def assert_public_external(url):
    parsed = urlsplit(url)
    if parsed.scheme not in ("http", "https"):
        assert parsed.scheme in ("mailto", "tel"), ("Unexpected link protocol", url)
        return
    assert parsed.hostname and not parsed.username and not parsed.password, ("Invalid URL", url)
    host = parsed.hostname.lower()
    assert host not in ("localhost", "localhost.localdomain") and not host.endswith((".local", ".internal", ".localhost")), ("Private link", url)
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return
    assert address.is_global, ("Private/reserved address in link", url)


def check_mode(site, php, yaml, rewrite, temporary, theme):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    base = f"http://127.0.0.1:{port}/"
    expected_scripts = [base + "themes/cabros/appearance.js"] if theme == "cabros" else []
    config = site / "config/config.yml"
    original_config = config.read_bytes()
    config_text = re.sub(r"(?m)^base_url:.*$", "base_url: " + base, original_config.decode())
    config_text = re.sub(r"(?m)^rewrite_url:.*$", "rewrite_url: " + str(rewrite).lower(), config_text)
    config.write_text(config_text, encoding="utf-8", newline="\n")
    mode = "rewrite" if rewrite else "query"
    log_path = temporary / (mode + "-server.log")
    calls = 0
    cache = {}
    with log_path.open("w+", encoding="utf-8") as log:
        server = subprocess.Popen([php, "-S", f"127.0.0.1:{port}", "-t", str(site), str(ROOT / "scripts/preview.php")], stdout=log, stderr=log)
        try:
            def request(url, expected=200, cached=True):
                nonlocal calls
                url = urldefrag(url)[0]
                if cached and url in cache:
                    status, body, content_type = cache[url]
                else:
                    try:
                        response = urllib.request.urlopen(url, timeout=15)
                    except urllib.error.HTTPError as error:
                        response = error
                    with response:
                        status, body, content_type = response.status, response.read(), response.headers.get("Content-Type", "")
                    calls += 1
                    if cached:
                        cache[url] = (status, body, content_type)
                assert status == expected, (mode, url, status, expected, body[:500])
                assert not any(term in body for term in (b"Fatal error:", b"Warning:", b"Deprecated:")), (url, body[:500])
                return body, content_type

            for attempt in range(80):
                if server.poll() is not None:
                    raise RuntimeError(log_path.read_text())
                try:
                    request(base)
                    break
                except (OSError, urllib.error.URLError):
                    time.sleep(.1)
            else:
                raise RuntimeError("Loopback preview did not start")

            def page_url(name):
                page = name.removesuffix(".md")
                if page == "index":
                    return base
                page = page.removesuffix("/index")
                return base + ("" if rewrite else "?") + page

            pages = {}
            for name, meta in yaml["pages"].items():
                if Path(name).name == "404.md":
                    continue
                url = page_url(name)
                expected = 404 if any(part.startswith("_") for part in Path(name).parts) else 200
                body, content_type = request(url, expected)
                assert "text/html" in content_type, (url, content_type)
                document = Document(body.decode("utf-8"))
                assert document.h1 == 1, (url, "Expected one h1", document.h1)
                assert document.title == meta["Title"] + " · " + yaml["config"]["site_title"], (url, document.title)
                assert document.meta.get("description") == meta["Description"], (url, "description", document.meta.get("description"), meta["Description"])
                if meta.get("Robots"):
                    assert document.meta.get("robots") == meta["Robots"], (url, "robots")
                assert document.scripts == expected_scripts and not document.unsafe, (url, document.scripts, document.unsafe)
                assert len(document.canonical) == 1, (url, "Expected exactly one lab canonical", document.canonical)
                assert [unquote(value) for value in document.canonical] == [unquote(url)], (url, document.canonical)
                pages[url] = document
            assert pages, "No actual manual pages were rendered"

            documents = dict(pages)
            missing = base + ("" if rewrite else "?") + "manual-no-existe"
            direct404 = base + ("" if rewrite else "?") + "404"
            for missing_url in (missing, direct404):
                missing_body, _ = request(missing_url, 404)
                missing_document = Document(missing_body.decode("utf-8"))
                assert missing_document.h1 == 1
                assert missing_document.title == yaml["pages"]["404.md"]["Title"] + " · " + yaml["config"]["site_title"]
                assert missing_document.meta.get("description") == yaml["pages"]["404.md"]["Description"]
                assert "noindex" in {value.strip().lower() for value in missing_document.meta.get("robots", "").split(",")}, "404 must declare noindex"
                assert not missing_document.canonical, "404 must not advertise a valid canonical"
                assert not missing_document.current, "404 must not mark a current page"
                assert missing_document.scripts == expected_scripts and not missing_document.unsafe
                documents[missing_url] = missing_document

            internal_links = external_links = resources = fragments = 0
            for url, document in documents.items():
                for href in document.links:
                    assert "%base_url%" not in href and "%assets_url%" not in href, (url, "Unexpanded Pico placeholder", href)
                    destination = urljoin(url, href)
                    parsed = urlsplit(destination)
                    if parsed.netloc == urlsplit(base).netloc:
                        internal_links += 1
                        expected_status = 404 if urldefrag(destination)[0] in (missing, direct404) else 200
                        body, content_type = request(destination, expected_status)
                        if parsed.fragment:
                            fragments += 1
                            target = Document(body.decode("utf-8"))
                            assert unquote(parsed.fragment) in target.ids, (url, "Missing fragment", destination)
                    else:
                        external_links += 1
                        assert_public_external(destination)
                for resource in document.resources:
                    destination = urljoin(url, resource)
                    assert urlsplit(destination).netloc == urlsplit(base).netloc, (url, "Remote resource", destination)
                    data, content_type = request(destination)
                    assert data, (url, "Empty resource", destination)
                    resources += 1
                    if "text/css" in content_type:
                        css = data.decode("utf-8")
                        assert not re.search(r"@import\b", css), (destination, "CSS imports are not needed")
                        for item in re.findall(r"url\(\s*['\"]?([^)'\"]+)", css):
                            resource_url = urljoin(destination, item.strip())
                            assert urlsplit(resource_url).netloc == urlsplit(base).netloc, (destination, "Remote CSS resource", item)
                            request(resource_url)
            private = ("content/index.md", "config/config.yml", "vendor/autoload.php", "lib/Pico.php",
                       "themes/lab/index.twig", "composer.json", ".git/config")
            for name in private:
                request(base + name, 403)
            # Real publication/edit/withdrawal/restore in this extracted test copy.
            fixture = site / "content/manual-publicacion.md"
            hidden = site / "content/manual-oculta.md"
            underscored = site / "content/_manual-no-publica.md"
            dated = site / "content/manual-fecha.md"
            try:
                fixture.write_text('---\nTitle: "Prueba <em> & texto"\nDescription: \'Una "prueba" & texto\'\n---\n\n# Publicación de prueba\n\n**Guardado.**\n', encoding="utf-8", newline="\n")
                fixture_url = base + ("" if rewrite else "?") + "manual-publicacion"
                body, _ = request(fixture_url, cached=False)
                assert b"<strong>Guardado.</strong>" in body and b"Prueba &lt;em&gt; &amp; texto" in body
                fixture.write_text(fixture.read_text(encoding="utf-8").replace("Guardado.", "Editado."), encoding="utf-8", newline="\n")
                body, _ = request(fixture_url, cached=False)
                assert b"<strong>Editado.</strong>" in body
                hidden.write_text('---\nTitle: Oculta verificable\nDescription: Prueba de navegación\nHidden: true\n---\n\n# Oculta verificable\n', encoding="utf-8", newline="\n")
                hidden_url = base + ("" if rewrite else "?") + "manual-oculta"
                request(hidden_url, cached=False)
                home, _ = request(base, cached=False)
                assert hidden_url not in Document(home.decode("utf-8")).links, "Hidden page leaked into navigation"
                underscored.write_text('---\nTitle: Reservada\nDescription: Prueba de archivo reservado\n---\n\n# Reservada\n', encoding="utf-8", newline="\n")
                body, _ = request(base + ("" if rewrite else "?") + "_manual-no-publica", 404, cached=False)
                hidden404 = Document(body.decode("utf-8"))
                assert not hidden404.canonical and "noindex" in hidden404.meta.get("robots", "").split(", ")
                dated_url = base + ("" if rewrite else "?") + "manual-fecha"
                dated.write_text("---\nTitle: Fecha didáctica\nDescription: Caso de metadatos\nFormatted Date: '0'\n---\n\n# Fecha didáctica\n", encoding="utf-8", newline="\n")
                body, _ = request(dated_url, cached=False)
                date_document = Document(body.decode("utf-8"))
                assert date_document.page_meta_text.strip() == "0", "Formatted Date:'0' must remain visible"
                assert not date_document.times, "Formatted-only text must not fabricate a machine timestamp"
                dated.write_text("---\nTitle: Fecha didáctica\nDescription: Caso de metadatos\nTime: 0\nFormatted Date: '0'\n---\n\n# Fecha didáctica\n", encoding="utf-8", newline="\n")
                body, _ = request(dated_url, cached=False)
                date_document = Document(body.decode("utf-8"))
                assert date_document.page_meta_text.strip() == "0", "Explicit display zero must remain visible with Time:0"
                assert len(date_document.times) == 1 and date_document.times[0]["datetime"]
                assert datetime.fromisoformat(date_document.times[0]["datetime"]).timestamp() == 0, "Time:0 must mean Unix epoch"
                fixture.unlink()
                request(fixture_url, 404, cached=False)
            finally:
                for path in (fixture, hidden, underscored, dated):
                    path.unlink(missing_ok=True)
            return {"mode": mode, "pages": len(pages), "http_requests": calls,
                    "internal_link_occurrences": internal_links, "external_link_occurrences": external_links,
                    "resource_occurrences": resources, "fragment_occurrences": fragments,
                    "private_path_denials": len(private), "publishing_edit_withdrawal": True,
                    "hidden_vs_underscored": True, "date_zero_and_formatted_only": True}
        finally:
            server.terminate()
            server.wait(timeout=15)
            config.write_bytes(original_config)
            log_text = log_path.read_text(encoding="utf-8")
            assert not any(term in log_text for term in ("Fatal error:", "Warning:", "Deprecated:")), log_text


def check(args):
    php = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    with tempfile.TemporaryDirectory(prefix="pico-manual-test-") as temporary:
        root = Path(temporary)
        builder.inputs.unpack(Path(args.archive), root)
        manifest = json.loads((root / "lab-manifest.json").read_text(encoding="utf-8"))
        actual = builder.tree(root)
        assert set(actual) == set(manifest["files_sha256"]) | {"lab-manifest.json"}, "ZIP inventory differs from manifest"
        for name, expected in manifest["files_sha256"].items():
            assert actual[name] == expected, ("Lab file hash mismatch", name)
        native = json.loads((root / "candidate-build-manifest.json").read_text(encoding="utf-8"))
        assert native["source_commit"] == manifest["candidate_source_commit"]
        site = root / "pico"
        before = builder.tree(site)
        for name, expected in native["files_sha256"].items():
            if not name.startswith(("content/", "config/")):
                assert before[name] == expected, ("Native engine/default theme changed", name)
        assert not any((site / name).exists() for name in (".git", ".tools", "tests", ".github", "deploy"))
        assert not (site / "build-manifest.json").exists(), "Stale native manifest must live outside the altered webroot"
        yaml = read_yaml(site, php)
        modes = [check_mode(site, php, yaml, rewrite, root, manifest["selected_theme"]) for rewrite in (False, True)]
        assert before == builder.tree(site), "Evaluation changed extracted site bytes after rollback"
        result = {"status": "pass", "lab_archive_sha256": builder.digest(Path(args.archive).read_bytes()),
                  "candidate_source_commit": manifest["candidate_source_commit"],
                  "demo_source_commit": manifest["demo_source_commit"],
                  "candidate_source_dirty": manifest["candidate_source_dirty"],
                  "demo_source_dirty": manifest["demo_source_dirty"],
                  "builder_source_commit": manifest["builder_source_commit"],
                  "builder_source_dirty": manifest["builder_source_dirty"],
                  "yaml_pages": len(yaml["pages"]), "valid_yaml_examples": yaml["yaml_examples"],
                  "valid_frontmatter_examples": yaml["frontmatter_examples"],
                  "native_engine_hashes_preserved": True, "rollback_restores_site_hashes": True,
                  "modes": modes,
                  "limits": ["Loopback development router only; not a hosting/server protection acceptance",
                             "Root-domain query/rewrite routes only; no subdirectory hosting claim",
                             "External links checked for public addresses, not fetched",
                             "No human usability, actual browser zoom or GKS installation result"]}
        output = Path(args.output).resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        builder.write_json(output, result)
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True)
    parser.add_argument("--php", default="php")
    parser.add_argument("--output", default=str(ROOT / "artifacts/manual-site.json"))
    check(parser.parse_args())
