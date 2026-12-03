#!/usr/bin/env python3
"""Rehearse a bounded, offline old/new/old bilingual copy proposal. MIT.

This test operates on actual archives and synthetic owner files in disposable
directories. It is not an installer and accepts no live site/server path.
"""
import argparse
from contextlib import contextmanager
import importlib.util
import json
from pathlib import Path
import re
import shutil
import socket
import subprocess
import tempfile
import time
from urllib.parse import quote
import urllib.error
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("upgrade_bilingual", ROOT / "tests/bilingual-site.py")
bilingual = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bilingual)
manual = bilingual.manual


class ManualResolution(RuntimeError):
    pass


def tree(path):
    return manual.builder.tree(path)


def extract_manual(archive, destination):
    manual.builder.inputs.unpack(archive, destination)
    manifest = json.loads((destination / "lab-manifest.json").read_text(encoding="utf-8"))
    actual = tree(destination)
    assert set(actual) == set(manifest["files_sha256"]) | {"lab-manifest.json"}, "Manual archive inventory differs"
    assert all(actual[name] == value for name, value in manifest["files_sha256"].items()), "Manual archive checksum differs"
    native = json.loads((destination / "candidate-build-manifest.json").read_text(encoding="utf-8"))
    for name in ("candidate_source_commit", "builder_source_commit", "demo_source_commit"):
        assert re.fullmatch(r"[0-9a-f]{40}", manifest.get(name, "")), ("Full source identity required", name)
    for name in ("candidate_source_dirty", "builder_source_dirty", "demo_source_dirty"):
        assert manifest.get(name) is False, ("Use a clean reviewed archive", name)
    assert re.fullmatch(r"[0-9a-f]{40}", native.get("source_commit", "")) and native.get("source_dirty") is False
    assert native["source_commit"] == manifest["candidate_source_commit"]
    site = destination / "pico"
    files = tree(site)
    assert all(files.get(name) == digest for name, digest in native["files_sha256"].items()
               if not name.startswith(("content/", "config/"))), "Native engine/default theme differs"
    assert len(native["dependencies"]) == 7
    return site, manifest


def install_previous_theme(archive, site):
    with zipfile.ZipFile(archive) as source:
        names = source.namelist()
        assert len(names) == len(set(names)), "Duplicate optional-theme archive entry"
        manifest = json.loads(source.read("cabros-manifest.json"))
        assert manifest["theme"] == "cabros" and manifest["api_version"] == 4
        assert re.fullmatch(r"[0-9a-f]{40}", manifest.get("source_commit", "")) and manifest.get("source_dirty") is False
        assert set(names) == set(manifest["files_sha256"]) | {"cabros-manifest.json"}
        for name, expected in manifest["files_sha256"].items():
            assert name.startswith("themes/cabros/") and ".." not in Path(name).parts and "\\" not in name
            data = source.read(name)
            assert manual.builder.digest(data) == expected, ("Previous theme checksum differs", name)
            target = site / name
            assert not target.exists(), ("Previous theme would replace a baseline file", name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    return manifest


def read_config(site, php):
    code = r'''require $argv[1] . '/vendor/autoload.php';
echo json_encode(Symfony\Component\Yaml\Yaml::parseFile($argv[1] . '/config/config.yml'), JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE);'''
    result = subprocess.run([php, "-r", code, str(site)], check=True, capture_output=True, text=True, encoding="utf-8")
    return json.loads(result.stdout)


def dump_config(site, php, value):
    # Real Symfony YAML parses/dumps only this fixture's explicit proposal.
    with tempfile.TemporaryDirectory(prefix="pico-upgrade-yaml-") as temporary:
        payload = Path(temporary) / "proposal.json"
        payload.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
        code = r'''require $argv[1] . '/vendor/autoload.php';
echo Symfony\Component\Yaml\Yaml::dump(json_decode(file_get_contents($argv[2]), true, 512, JSON_THROW_ON_ERROR), 16, 4);'''
        result = subprocess.run([php, "-r", code, str(site), str(payload)], check=True,
                                capture_output=True, text=True, encoding="utf-8")
        return result.stdout.encode("utf-8")


def engine_files(files):
    return {name: digest for name, digest in files.items()
            if name.startswith(("lib/", "vendor/", "themes/default/"))
            or name in ("index.php", ".htaccess", "composer.json", "composer.lock")}


def classify(old, previous_files, candidate):
    current, incoming = tree(old), tree(candidate)
    modified = [name for name, digest in previous_files.items()
                if name != "config/config.yml" and current.get(name) != digest]
    if modified:
        raise ManualResolution("modified-known-source: " + ", ".join(sorted(modified)))
    extra = sorted(set(current) - set(previous_files))
    for collection in (current, incoming):
        folded = [name.casefold() for name in collection]
        if len(folded) != len(set(folded)):
            raise ManualResolution("case-insensitive filename collision")
    incoming_folded = [name.casefold() for name in incoming]
    collisions = [name for name in extra if any(
        name.casefold() == target or name.casefold().startswith(target + "/")
        or target.startswith(name.casefold() + "/") for target in incoming_folded)]
    if collisions:
        raise ManualResolution("owner-path-collision: " + ", ".join(collisions))
    return extra


def config_proposal(old, candidate, php):
    owner, proposed = read_config(old, php), read_config(candidate, php)
    if owner.get("language") != "es":
        raise ManualResolution("This reviewed fixture requires the Spanish unmarked-content fallback")
    if owner.get("theme") not in ("lab", "cabros"):
        raise ManualResolution("A different owner theme requires separate acceptance")
    if not (candidate / ("themes/" + owner["theme"] + "/index.twig")).is_file():
        raise ManualResolution("The new artifact lacks the owner's selected theme")
    owner_labels = owner.get("cabros", {})
    new_labels = proposed.get("cabros", {})
    if not isinstance(owner_labels, dict) or not isinstance(new_labels, dict):
        raise ManualResolution("Unexpected cabros configuration shape")
    result = json.loads(json.dumps(owner))
    result.setdefault("cabros", {})
    for name in ("languages", "locales"):
        addition = new_labels.get(name)
        if not isinstance(addition, dict) or set(addition) != {"en", "es"}:
            raise ManualResolution("Candidate lacks the reviewed EN/ES " + name)
        if name in owner_labels and owner_labels[name] != addition:
            raise ManualResolution("owner-config-collision: cabros." + name)
        result["cabros"][name] = json.loads(json.dumps(addition))
    if "top_links" in owner_labels and any(owner_labels["top_links"] != values.get("top_links")
                                          for values in result["cabros"]["locales"].values()):
        raise ManualResolution("owner-config-collision: cabros.top_links requires manual translation choices")
    # Explicit reviewed preservation, never guessed translations of owner copy.
    for name in ("brand", "footer", "tagline"):
        if name in owner_labels:
            if not isinstance(owner_labels[name], str):
                raise ManualResolution("Owner branding needs a manual proposal: " + name)
            for values in result["cabros"]["locales"].values():
                values[name] = owner_labels[name]
    return owner, result


def propose_copy(old, previous_files, candidate, destination, php):
    assert not destination.exists(), "A proposal must use a fresh directory"
    extras = classify(old, previous_files, candidate)
    original_config, proposed_config = config_proposal(old, candidate, php)
    encoded_config = dump_config(old, php, proposed_config)
    # Every collision/configuration check above precedes the first output write.
    shutil.copytree(candidate, destination)
    for name in extras:
        target = destination / name
        assert not target.exists()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((old / name).read_bytes())
    (destination / "config/config.yml").write_bytes(encoded_config)
    actual = read_config(destination, php)
    old_without_additions = json.loads(json.dumps(original_config))
    new_without_additions = json.loads(json.dumps(actual))
    for data in (old_without_additions, new_without_additions):
        for name in ("languages", "locales"):
            data.get("cabros", {}).pop(name, None)
    assert old_without_additions == new_without_additions, "Configuration proposal changed unrelated owner values"
    assert actual == proposed_config, "Symfony YAML proposal did not round-trip"
    assert all(tree(destination)[name] == tree(old)[name] for name in extras), "Owner bytes changed"
    assert engine_files(tree(destination)) == engine_files(tree(candidate)), "Copy changed the candidate engine"
    return extras


@contextmanager
def server(site, php, port, log_path):
    with log_path.open("w+", encoding="utf-8") as log:
        process = subprocess.Popen([php, "-S", f"127.0.0.1:{port}", "-t", str(site), str(ROOT / "scripts/preview.php")],
                                   stdout=log, stderr=log)
        try:
            for attempt in range(80):
                if process.poll() is not None:
                    raise RuntimeError(log_path.read_text(encoding="utf-8"))
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=2) as response:
                        assert response.status == 200
                    break
                except (OSError, urllib.error.URLError):
                    time.sleep(.1)
            else:
                raise RuntimeError("Local upgrade server did not start")
            yield
        finally:
            process.terminate()
            process.wait(timeout=15)
            text = log_path.read_text(encoding="utf-8")
            assert not any(term in text for term in ("Fatal error:", "Warning:", "Deprecated:")), text


class Presentation(bilingual.Document):
    def __init__(self, body):
        self.brand_text = ""
        self.footer_text = ""
        self.in_brand = self.in_footer = False
        super().__init__(body)

    def handle_starttag(self, tag, values):
        super().handle_starttag(tag, values)
        attrs = dict(values)
        if tag == "a" and "brand" in attrs.get("class", "").split():
            self.in_brand = True
        if tag == "footer" and "site-footer" in attrs.get("class", "").split():
            self.in_footer = True

    def handle_endtag(self, tag):
        super().handle_endtag(tag)
        if tag == "a":
            self.in_brand = False
        if tag == "footer":
            self.in_footer = False

    def handle_data(self, data):
        super().handle_data(data)
        if self.in_brand:
            self.brand_text += data
        if self.in_footer:
            self.footer_text += data


def exercise_http(base, upgraded, contract, owner_asset, cabros_branding=False):
    snapshots = {}

    def request(route, status=200, language=None, error=False):
        try:
            response = urllib.request.urlopen(base + route, timeout=15)
        except urllib.error.HTTPError as failure:
            response = failure
        with response:
            body = response.read()
            assert response.status == status, (route, response.status, status, body[:300])
        assert not any(term in body for term in (b"Fatal error:", b"Warning:", b"Deprecated:")), route
        snapshots[route] = {"status": status, "body_sha256": manual.builder.digest(body)}
        if language:
            document = Presentation(body.decode("utf-8"))
            assert document.language == language and document.h1 == 1, (route, document.language, language)
            if cabros_branding:
                assert document.brand_text.strip().startswith("Owner notebook"), "Visible owner brand changed"
                assert "Owner footer" in document.footer_text and "Owner words" in document.footer_text, "Visible owner footer/tagline changed"
            if error:
                assert "noindex" in {item.strip().lower() for item in document.meta.get("robots", "").split(",")}
                assert not document.canonical and not document.alternates and not document.current
            else:
                assert len(document.canonical) == 1 and bilingual.same_url(document.canonical[0], base + route)
            return document
        return body

    request("", language="en" if upgraded else "es")
    chapters = ("instalar", "publicar", "aprender/markdown", "referencia/seo")
    for identifier in chapters:
        request("?" + identifier, language="es")
    request("?aprender%2Fmarkdown", language="es")
    owner = request("?hola", language="es")
    assert not owner.alternates, "The unpaired owner fixture invents translations"
    assert request("assets/owner-upgrade-mark.svg") == owner_asset
    for route in ("config/config.yml", "config/owner-upgrade.yml", "content/hola.md", "vendor/autoload.php"):
        request(route, 403)
    request("?missing-upgrade", 404, "en" if upgraded else "es", True)
    if upgraded:
        request("?es", language="es")
        for identifier in chapters:
            entry = next(item for item in contract["routes"] if item["previous_es"] == identifier)
            request("?" + quote(bilingual.route_id(entry["en"]), safe="/"), language="en")
        request("?en/missing-upgrade", 404, "en", True)
        request("?es/missing-upgrade", 404, "es", True)
        bilingual.switch_check(owner, "es", base, True)
    return snapshots


def negative_case(stage, label, old, previous_files, candidate, php, mutate, reason):
    fixture = stage / ("negative-" + label)
    shutil.copytree(old, fixture)
    mutate(fixture)
    before_old, before_candidate = tree(fixture), tree(candidate)
    destination = stage / ("blocked-" + label)
    try:
        propose_copy(fixture, previous_files, candidate, destination, php)
    except ManualResolution as expected:
        assert reason in str(expected), (label, str(expected))
    else:
        raise AssertionError("Unsafe proposal was not blocked: " + label)
    assert not destination.exists(), "A blocked proposal wrote a destination"
    assert tree(fixture) == before_old and tree(candidate) == before_candidate, "Blocked proposal changed input bytes"
    return {"case": label, "blocked_before_output": True, "input_bytes_preserved": True}


def check(args):
    php = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    previous_archive, archive = Path(args.previous_archive).resolve(), Path(args.archive).resolve()
    inputs_before = {str(path): manual.builder.digest(path.read_bytes())
                     for path in (previous_archive, archive, *([Path(args.previous_theme).resolve()] if args.previous_theme else []))}
    contract = json.loads((ROOT / "docs/revival/i18n-routes.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="pico-bilingual-upgrade-") as temporary:
        stage = Path(temporary)
        old, old_manifest = extract_manual(previous_archive, stage / "previous-archive")
        candidate, new_manifest = extract_manual(archive, stage / "candidate-archive")
        assert old_manifest["demo_source_commit"] == contract["base_source"], "Use the exact reviewed pre-bilingual fixture"
        legacy_routes = [entry for entry in contract["routes"] if entry["previous_es"] is not None]
        assert len(list((old / "content").rglob("*.md"))) == len(legacy_routes), "Previous fixture is not the 29-page manual"
        old_engine, new_engine = engine_files(tree(old)), engine_files(tree(candidate))
        server_rules = {"previous_sha256": old_engine.pop(".htaccess"),
                        "candidate_sha256": new_engine.pop(".htaccess")}
        # Only the reviewed crawler routing transition (including the optional
        # XML-only plugin adapter) may differ. The
        # PHP engine, default theme and seven-library lock must stay identical.
        assert server_rules["previous_sha256"] == "af5791f2ecfa39a390deab801f752c7ff8b52f89c7eb07e471e3db240c70e00b"
        assert server_rules["candidate_sha256"] == "5a7f57ddb97d3598e18268afc3169e09d875153ac209e15bf4caed7c297cfd62" == manual.builder.digest(
            (ROOT / ".htaccess").read_bytes().replace(b"\r\n", b"\n"))
        assert old_engine == new_engine, "This rehearsal requires the same compatible engine/default theme/seven-library lock"
        previous_theme = install_previous_theme(Path(args.previous_theme), old) if args.previous_theme else None
        previous_files = tree(old)
        candidate_before = tree(candidate)
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        base = f"http://127.0.0.1:{port}/"
        owner_config = read_config(old, php)
        owner_config.update({"base_url": base, "site_title": "Owner notebook · café", "timezone": "Atlantic/Canary",
                             "language": "es", "rewrite_url": False,
                             "theme": "cabros" if previous_theme else owner_config["theme"],
                             "owner_keep": {"text": "café & 雪", "zero": 0, "quoted_zero": "0", "enabled": True}})
        owner_config.setdefault("cabros", {}).update({"brand": "Owner notebook", "footer": "Owner footer", "tagline": "Owner words"})
        (old / "config/config.yml").write_bytes(dump_config(old, php, owner_config))
        owner_files = {
            "content/hola.md": ('---\r\nTitle: Owner hola\r\nDescription: Synthetic owner page, not live content\r\n'
                                '---\r\n\r\n# Mis palabras\r\n\r\nCafé, 雪 y **Markdown**.\r\n'
                                '\r\n![Owner fixture](%assets_url%/owner-upgrade-mark.svg)\r\n').encode("utf-8"),
            "assets/owner-upgrade-mark.svg": '<svg xmlns="http://www.w3.org/2000/svg"><title>Owner café</title><path d="M0 0h8v8H0z"/></svg>\r\n'.encode("utf-8"),
            "config/owner-upgrade.yml": "owner_extra_config: {keep: true, note: 'café, no secrets'}\r\n".encode("utf-8"),
        }
        for name, data in owner_files.items():
            assert not (old / name).exists(), ("Fixture would overwrite actual previous content", name)
            (old / name).parent.mkdir(parents=True, exist_ok=True)
            (old / name).write_bytes(data)
        old_before = tree(old)
        old_config_bytes = (old / "config/config.yml").read_bytes()

        def modify_source(site):
            path = site / "content/publicar.md"
            path.write_bytes(path.read_bytes() + b"\nOwner changed this shipped chapter.\n")

        def collide_owner(site):
            path = site / "content/en/history.md"
            assert not path.exists()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"OWNER_COLLISION_BYTES\r\n")

        def modify_server_rules(site):
            path = site / ".htaccess"
            path.write_bytes(path.read_bytes() + b"\n# Owner hosting rule\n")

        def collide_config(site):
            config = read_config(site, php)
            config["cabros"]["languages"] = {"en": {"name": "Owner customization", "home": "owner-home"}}
            (site / "config/config.yml").write_bytes(dump_config(site, php, config))

        def collide_links(site):
            config = read_config(site, php)
            config["cabros"]["top_links"] = [{"page": "hola", "label": "Owner custom link"}]
            (site / "config/config.yml").write_bytes(dump_config(site, php, config))

        negatives = [negative_case(stage, "modified-source", old, previous_files, candidate, php, modify_source, "modified-known-source"),
                     negative_case(stage, "modified-server-rules", old, previous_files, candidate, php, modify_server_rules, "modified-known-source"),
                     negative_case(stage, "owner-new-markdown-collision", old, previous_files, candidate, php, collide_owner, "owner-path-collision"),
                     negative_case(stage, "owner-language-config-collision", old, previous_files, candidate, php, collide_config, "owner-config-collision"),
                     negative_case(stage, "owner-top-links-collision", old, previous_files, candidate, php, collide_links, "owner-config-collision")]
        proposed = stage / "proposed-new"
        extras = propose_copy(old, previous_files, candidate, proposed, php)
        assert set(extras) == set(owner_files), ("Unexpected extra owner files", extras)
        owner_hashes = {name: manual.builder.digest(data) for name, data in owner_files.items()}
        assert all(tree(proposed)[name] == digest for name, digest in owner_hashes.items())
        with server(old, php, port, stage / "old.log"):
            original_html = exercise_http(base, False, contract, owner_files["assets/owner-upgrade-mark.svg"], bool(previous_theme))
        with server(proposed, php, port, stage / "new.log"):
            new_html = exercise_http(base, True, contract, owner_files["assets/owner-upgrade-mark.svg"], bool(previous_theme))
        with server(old, php, port, stage / "rollback.log"):
            restored_html = exercise_http(base, False, contract, owner_files["assets/owner-upgrade-mark.svg"], bool(previous_theme))
        assert original_html == restored_html, "Old HTML/status/asset bytes did not return after rollback"
        assert tree(old) == old_before and (old / "config/config.yml").read_bytes() == old_config_bytes
        assert tree(candidate) == candidate_before, "Read-only candidate copy changed"
        assert all((proposed / name).read_bytes() == data and (old / name).read_bytes() == data for name, data in owner_files.items())
        assert inputs_before == {name: manual.builder.digest(Path(name).read_bytes()) for name in inputs_before}, "Input archive changed"
        version = subprocess.check_output([php, "-r", "echo PHP_VERSION;"], text=True).strip()
        report = {"status": "pass", "scope": "offline synthetic owner fixture; no live-site equivalence or deployment",
                  "previous_source_commit": old_manifest["demo_source_commit"], "candidate_source_commit": new_manifest["demo_source_commit"],
                  "previous_identity": {name: old_manifest[name] for name in ("candidate_source_commit", "builder_source_commit", "demo_source_commit", "candidate_source_dirty", "builder_source_dirty", "demo_source_dirty")},
                  "candidate_identity": {name: new_manifest[name] for name in ("candidate_source_commit", "builder_source_commit", "demo_source_commit", "candidate_source_dirty", "builder_source_dirty", "demo_source_dirty")},
                  "previous_archive_sha256": inputs_before[str(previous_archive)], "archive_sha256": inputs_before[str(archive)],
                  "previous_theme": {"archive_sha256": inputs_before[str(Path(args.previous_theme).resolve())],
                                     "source_commit": previous_theme["source_commit"]} if previous_theme else None,
                  "php": version, "theme_preserved": owner_config["theme"], "runtime_libraries": 7,
                  "same_compatible_engine": True, "config_merge": "Symfony YAML; only cabros.languages/locales added, with owner brand/footer/tagline copied verbatim into both proposed locales",
                  "server_rules_transition": server_rules,
                  "cabros_owner_branding_visibly_preserved": bool(previous_theme),
                  "owner_settings_preserved": ["base_url", "site_title", "timezone", "language", "rewrite_url", "theme", "owner_keep", "cabros.brand", "cabros.footer", "cabros.tagline"],
                  "owner_files_sha256": owner_hashes, "negative_cases": negatives,
                  "stages": [{"name": name, "checks": len(values), "html_and_status_sha256": values}
                             for name, values in (("old", original_html), ("new", new_html), ("old-restored", restored_html))],
                  "rollback_original_html_identical": True, "rollback_all_old_files_identical": True,
                  "owner_extra_bytes_preserved": True, "input_archives_unchanged": True,
                  "human_usability_completed": False, "gks_accessed": False,
                  "limits": ["Pre-bilingual 29-page CI manual is a fixture, not an inventory of the live site",
                             "Only the explicit fixture/configuration proposal is checked; not arbitrary sites/plugins/hosts",
                             "Own loopback PHP processes restarted between idle old/new/old requests; no atomicity or uptime claim",
                             "Deployed commit/hash/PHP are not verified; no SSH or installation performed"]}
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    manual.builder.write_json(output, report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous-archive", required=True, help="Exact pre-bilingual 29-page manual ZIP")
    parser.add_argument("--archive", required=True, help="New bilingual manual ZIP with the selected updated theme")
    parser.add_argument("--previous-theme", help="Optional verified old CabrOS theme ZIP for that previous profile")
    parser.add_argument("--php", default="php")
    parser.add_argument("--output", required=True)
    check(parser.parse_args())
