#!/usr/bin/env python3
"""Exercise a historical-site migration and directory-switch rollback. MIT.

The baseline and candidate inputs are read-only. Only copies in a fresh temporary
directory are configured. This local-only router is not a production server.
"""
import argparse
import hashlib
from html.parser import HTMLParser
import json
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

ROOT = Path(__file__).resolve().parents[1]
BASELINE_COMMIT = "da78ecc3177e9435191ff100a63aa298ad27c22d"
ROUTES = ("", "?docs", "?docs/page", "?caf%C3%A9", "?missing", "?docs/missing", "?_draft")
CONFIG = """site_title: Atelier Café
base_url: BASE_URL
rewrite_url: false
debug: false
timezone: Europe/Madrid
locale: C
theme: default
date_format: '%Y-%m-%d %H:%M'
pages_order_by: alpha
custom_setting:
    publisher: 'Éditeur & Equipo'
    preserve: true
theme_config:
    widescreen: true
twig_config:
    autoescape: html
    debug: false
    cache: false
"""
CONTENT = {
    "index.md": "---\nTitle: 'Inicio & Café'\nDescription: Un sitio con historia\nAuthor: Éditeur\nDate: '2024-02-29 12:34:56 +0100'\nCategory: Ensayo\nNested:\n    rank: 7\n---\n# Un sitio con historia\n\nTexto en español, 日本語 y **Markdown**.\n\n[Artículo](%base_url%?docs/page) · [Café](%base_url%?café)\n\n![Prueba](%assets_url%/mark.svg)\n",
    "docs/index.md": "---\nTitle: Documentación\n---\n# Documentación histórica\n\n[Leer artículo](%base_url%?docs/page)\n",
    "docs/page.md": "---\nTitle: Artículo anidado\nDescription: Metadatos conservados\nAuthor: Equipo\nDate: '2024-03-01 09:10:11 +0100'\nFormatted Date: '1 de marzo de 2024'\nNested:\n    tags: [uno, dos]\n---\n# Artículo anidado\n\nUn párrafo con [vuelta al inicio](%base_url%?).\n\n| Columna | Valor |\n| --- | --- |\n| Extra | Conservado |\n",
    "café.md": "---\nTitle: Café Unicode\nDate: '2024-10-27 12:00:00 +0100'\n---\n# Café Unicode\n\nContenido con ruta UTF-8.\n",
    "_draft.md": "---\nTitle: BORRADOR_NO_PUBLICAR\n---\nBORRADOR_NO_PUBLICAR\n",
    "_meta.md": "---\nTagline: Publicar con archivos\n---\n",
    "404.md": "---\nTitle: No encontrada\n---\n# Error histórico raíz\n",
    "docs/404.md": "---\nTitle: Sección no encontrada\n---\n# Error histórico sección\n",
}
PLUGIN = r'''<?php
declare(strict_types=1);
class MigrationProbe extends AbstractPicoPlugin
{
    public const API_VERSION = 4;
    public function onPageRendered(string &$output): void
    {
        $pico = $this->getPico();
        $pages = [];
        foreach ($pico->getPages() as $id => $page) {
            if (!$page['hidden']) {
                $pages[$id] = array_intersect_key($page, array_flip([
                    'id', 'url', 'title', 'description', 'author', 'time', 'date', 'date_formatted', 'meta'
                ]));
            }
        }
        $data = [
            'plugin_api' => self::API_VERSION,
            'theme_api' => $pico->getThemeApiVersion(),
            'adapter_enabled' => $pico->getPlugin('PicoDeprecated')->isEnabled(),
            'custom_setting' => $pico->getConfig('custom_setting'),
            'meta' => $pico->getFileMeta(),
            'pages' => $pages,
            'content' => $pico->getFileContent(),
            'is404' => $pico->is404Content(),
        ];
        $output .= '<script type="application/json" id="migration-probe">'
            . json_encode($data, JSON_HEX_TAG | JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR)
            . '</script>';
    }
}
'''
ROUTER = r'''<?php
// Local test only: a stable server follows the current directory junction/symlink.
clearstatcache(true);
$root = realpath(__DIR__ . '/current');
if ($root === false) { http_response_code(503); return; }
$path = rawurldecode(parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH));
if ($path !== '/' && $path !== '/index.php') {
    $file = realpath($root . $path);
    if (!$file || !str_starts_with($file, $root . DIRECTORY_SEPARATOR) || !is_file($file)
        || !preg_match('/\.(css|js|svg|png|woff2?|ttf)$/i', $file)) {
        http_response_code(404); return;
    }
    $types = ['css' => 'text/css', 'js' => 'application/javascript', 'svg' => 'image/svg+xml'];
    header('Content-Type: ' . ($types[strtolower(pathinfo($file, PATHINFO_EXTENSION))] ?? 'application/octet-stream'));
    readfile($file); return;
}
$_SERVER['SCRIPT_NAME'] = '/index.php';
$_SERVER['SCRIPT_FILENAME'] = $root . '/index.php';
require $root . '/index.php';
'''


def hashes(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file()}


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def switch(link, target):
    if link.exists() or link.is_symlink():
        assert link.parent == target.parent and link.name == "current"
        if os.name == "nt":
            assert link.is_junction(), "Refusing to remove a non-junction"
            os.rmdir(link)
        else:
            assert link.is_symlink(), "Refusing to remove a non-symlink"
            link.unlink()
    if os.name == "nt":
        environment = dict(os.environ, PICO_MIGRATION_LINK=str(link), PICO_MIGRATION_TARGET=str(target))
        subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                        "New-Item -ItemType Junction -Path $env:PICO_MIGRATION_LINK -Value $env:PICO_MIGRATION_TARGET | Out-Null"],
                       env=environment, check=True, capture_output=True, text=True)
    else:
        link.symlink_to(target, target_is_directory=True)
    assert link.resolve() == target.resolve()


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])


def request(url, route, expected):
    try:
        response = urllib.request.urlopen(url + route, timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        body = response.read().decode("utf-8")
        assert response.status == expected, (route, response.status, body[:500])
    assert not any(term in body for term in ("Fatal error:", "Warning:", "Deprecated:", "BORRADOR_NO_PUBLICAR")), route
    match = re.search(r'<script type="application/json" id="migration-probe">(.*?)</script>', body, re.S)
    assert match, (route, "API 4 plugin did not execute")
    snapshot = json.loads(match.group(1))
    assert snapshot["plugin_api"] == 4 and snapshot["theme_api"] == 3 and snapshot["adapter_enabled"]
    assert snapshot["custom_setting"] == {"publisher": "Éditeur & Equipo", "preserve": True}
    markers = {"": "<h1>Un sitio con historia</h1>", "?docs": "<h1>Documentación histórica</h1>",
               "?docs/page": "<h1>Artículo anidado</h1>", "?caf%C3%A9": "<h1>Café Unicode</h1>",
               "?missing": "<h1>Error histórico raíz</h1>", "?docs/missing": "<h1>Error histórico sección</h1>",
               "?_draft": "<h1>Error histórico raíz</h1>", "?404": "<h1>Error histórico raíz</h1>",
               "?docs/404": "<h1>Error histórico sección</h1>"}
    assert markers[route] in body, (route, "rendered content missing")
    links = Links()
    links.feed(body)
    return {"status": expected, "snapshot": snapshot, "links": links.links,
            "html_sha256": hashlib.sha256(body.encode()).hexdigest()}


def exercise(args):
    baseline = Path(args.baseline).resolve()
    candidate = Path(args.candidate).resolve()
    php = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    composer = [php, str(Path(args.composer).resolve())] if args.composer.endswith(".phar") else [args.composer]
    baseline_input = hashes(baseline)
    candidate_input = hashes(candidate)
    assert (baseline / "vendor/picocms/pico/lib/Pico.php").is_file()
    assert (candidate / "lib/Pico.php").is_file()
    for source in ("Pico.php", "PicoTwigExtension.php", "PicoPluginInterface.php", "AbstractPicoPlugin.php"):
        expected = subprocess.check_output(["git", "show", BASELINE_COMMIT + ":lib/" + source], cwd=ROOT)
        actual = (baseline / "vendor/picocms/pico/lib" / source).read_bytes()
        assert actual.replace(b"\r\n", b"\n") == expected.replace(b"\r\n", b"\n"), source
    build_root = ROOT / ".build"
    build_root.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="migration-", dir=build_root) as temporary:
        temporary = Path(temporary).resolve()
        old = temporary / "release-old"
        new = temporary / "release-new"
        current = temporary / "current"
        shutil.copytree(baseline, old)
        shutil.copytree(candidate, new)
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        url = f"http://127.0.0.1:{port}/"
        (old / "config/config.yml").write_text(CONFIG.replace("BASE_URL", url), encoding="utf-8", newline="\n")
        for relative, text in CONTENT.items():
            path = old / "content" / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
        (old / "assets/mark.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"><title>Migration asset</title></svg>', encoding="utf-8")
        plugin = old / "plugins/MigrationProbe"
        plugin.mkdir()
        (plugin / "MigrationProbe.php").write_text(PLUGIN, encoding="utf-8", newline="\n")
        old_before = hashes(old)
        # Site-owned files move to a separate fresh candidate. Inputs stay untouched.
        for name in ("content", "config", "themes", "plugins", "assets"):
            destination = new / name
            assert destination.resolve().parent == new.resolve() and new.parent == temporary
            if destination.exists():
                shutil.rmtree(destination)
            shutil.copytree(old / name, destination)
        config = new / "config/config.yml"
        config.write_text(config.read_text(encoding="utf-8").replace(
            "date_format: '%Y-%m-%d %H:%M'", "date_format: 'php:Y-m-d H:i'"), encoding="utf-8", newline="\n")
        # The optional historical adapter needs its published Composer autoload rules.
        manifest = json.loads((new / "composer.json").read_text(encoding="utf-8"))
        manifest.setdefault("autoload", {}).setdefault("psr-4", {}).update({
            "picocms\\PicoDeprecated\\Plugin\\": "plugins/PicoDeprecated/plugins/",
            "picocms\\PicoDeprecated\\": "plugins/PicoDeprecated/lib/",
        })
        (new / "composer.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
        subprocess.run(composer + ["dump-autoload", "--no-dev", "--optimize", "--no-plugins", "--no-scripts"], cwd=new, check=True)
        for name in ("content", "themes", "plugins", "assets"):
            assert hashes(old / name) == hashes(new / name), name
        expected_config = (old / "config/config.yml").read_text(encoding="utf-8").replace(
            "date_format: '%Y-%m-%d %H:%M'", "date_format: 'php:Y-m-d H:i'")
        assert (new / "config/config.yml").read_text(encoding="utf-8") == expected_config
        old_config, new_config = hashes(old / "config"), hashes(new / "config")
        assert set(old_config) == set(new_config)
        assert [name for name in old_config if old_config[name] != new_config[name]] == ["config.yml"]
        (temporary / "router.php").write_text(ROUTER, encoding="utf-8", newline="\n")
        switch(current, old)
        with (temporary / "server.log").open("w+", encoding="utf-8") as log:
            server = subprocess.Popen([php, "-S", f"127.0.0.1:{port}", str(temporary / "router.php")],
                                      cwd=temporary, stdout=log, stderr=log)
            try:
                for _ in range(50):
                    if server.poll() is not None:
                        raise RuntimeError("Migration server stopped")
                    try:
                        request(url, "", 200)
                        break
                    except OSError:
                        time.sleep(.1)
                else:
                    raise RuntimeError("Migration server did not start")
                snapshots = {}
                for phase, release in (("historical", old), ("candidate", new), ("rollback", old)):
                    switch(current, release)
                    snapshots[phase] = {}
                    for route in ROUTES:
                        expected = 404 if route in ("?missing", "?docs/missing", "?_draft") else 200
                        snapshots[phase][route] = request(url, route, expected)
                        print(f"PASS {phase} /{route} HTTP {expected}")
                    for asset in ("assets/mark.svg", "themes/default/css/style.css", "themes/default/js/pico.js"):
                        with urllib.request.urlopen(url + asset, timeout=10) as response:
                            assert response.status == 200
                            assert hashlib.sha256(response.read()).hexdigest() == hashlib.sha256((release / asset).read_bytes()).hexdigest()
                    direct = 404 if phase == "candidate" else 200
                    request(url, "?404", direct)
                    request(url, "?docs/404", direct)
                    print(f"PASS {phase} assets, historical theme and direct root/nested 404 HTTP {direct}")
                for route in ROUTES:
                    assert snapshots["historical"][route] == snapshots["rollback"][route], ("rollback HTML/metadata changed", route)
                    before = snapshots["historical"][route]
                    after = snapshots["candidate"][route]
                    assert before["snapshot"] == after["snapshot"], ("migration semantics changed", route, before, after)
                    assert before["links"] == after["links"], ("migration links/navigation changed", route)
                home = snapshots["candidate"][""]["snapshot"]
                assert home["meta"]["date_formatted"] == "2024-02-29 12:34"
                assert home["meta"]["Nested"] == {"rank": 7}
                assert "日本語" in home["content"] and "<strong>Markdown</strong>" in home["content"]
                assert home["pages"]["docs/page"]["date_formatted"] == "1 de marzo de 2024"
                assert "<table>" in snapshots["candidate"]["?docs/page"]["snapshot"]["content"]
                assert snapshots["candidate"]["?caf%C3%A9"]["snapshot"]["meta"]["title"] == "Café Unicode"
            finally:
                server.terminate()
                server.wait(timeout=10)
                # Remove only the verified junction/symlink; target directories remain.
                if current.exists():
                    assert current.resolve() == old.resolve() or current.resolve() == new.resolve()
                    os.rmdir(current) if os.name == "nt" else current.unlink()
        old_after = hashes(old)
        assert old_before == old_after, "Rollback release files changed"
        assert baseline_input == hashes(baseline) and candidate_input == hashes(candidate), "Input modified"
        evidence = {
            "status": "passed representative historical migration and directory-switch rollback",
            "baseline_core_commit": BASELINE_COMMIT,
            "baseline_source_check": "All four core files match pinned Git blobs after CRLF/LF normalization; actual input bytes hashed unchanged",
            "historical_components": {"theme": "fbee9f7eb7400d2e04428ae38c24027d094e1e80",
                                      "deprecated": "0edf3854590adb264635b61aa758968351a9e273"},
            "candidate_source_commit": json.loads((candidate / "build-manifest.json").read_text())["source_commit"],
            "candidate_source_dirty": json.loads((candidate / "build-manifest.json").read_text()).get("source_dirty"),
            "runtime": subprocess.check_output([php, "-r", "echo PHP_VERSION;"], text=True),
            "switch": "Windows directory junction" if os.name == "nt" else "POSIX directory symlink",
            "requests": 37, "release_old_files": len(old_before),
            "release_old_tree_sha256_before": digest(old_before), "release_old_tree_sha256_after": digest(old_after),
            "baseline_input_tree_sha256": digest(baseline_input), "candidate_input_tree_sha256": digest(candidate_input),
            "preserved_file_trees": ["content", "themes", "plugins", "assets"],
            "explicit_changes": ["date_format: %Y-%m-%d %H:%M -> php:Y-m-d H:i",
                                 "Composer autoload rules registered for optional historical PicoDeprecated adapter"],
            "intentional_behavior_change": "Direct /?404 and /?docs/404 return 404 in candidate, historical returns 200; missing-page routes remain 404",
            "snapshots": snapshots,
            "limits": ["Synthetic representative site using real pinned historical theme/adapter/core and actual candidate libraries",
                       "Stable local PHP server, directory switch while idle; no atomic or zero-downtime claim",
                       "No production proxy/TLS/cache, third-party plugin ecosystem, content ambiguity or all historic versions covered"],
        }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"PASS migration and directory rollback; {len(old_before)} original release files unchanged; evidence {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", default=str(ROOT / ".tools/baseline-dist/pico"))
    parser.add_argument("--candidate", default=str(ROOT / "dist/pico"))
    parser.add_argument("--php", default="php")
    parser.add_argument("--composer", default="composer")
    parser.add_argument("--output", default=str(ROOT / "artifacts/migration.json"))
    exercise(parser.parse_args())
