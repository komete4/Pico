#!/usr/bin/env python3
"""Prepare a fresh owner-editable Compose installation from an exact reviewed ZIP. MIT."""
import argparse
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import tempfile
from urllib.parse import urlsplit, urlunsplit
import zipfile

HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / "k4-lab"
spec = importlib.util.spec_from_file_location("pico_verified_archive", SHARED / "prepare.py")
archive_tools = importlib.util.module_from_spec(spec)
spec.loader.exec_module(archive_tools)
DATA_DIRS = ("content", "config", "assets", "themes")


def fail(message):
    raise SystemExit(message)


def safe_zip(archive):
    """The shared extractor writes regular bytes; reject links/special entries first."""
    if not zipfile.is_zipfile(archive):
        fail("Expected a prepared ZIP, not a source checkout or another archive format")
    seen = set()
    with zipfile.ZipFile(archive) as source:
        for entry in source.infolist():
            name = entry.filename
            path = PurePosixPath(name)
            normalized = path.as_posix()
            if (not name or path.is_absolute() or ".." in path.parts or "\\" in name
                    or ":" in name or normalized in seen or name.rstrip("/") != normalized):
                fail("Unsafe or duplicate ZIP path: " + name)
            seen.add(normalized)
            mode = (entry.external_attr >> 16) & 0xFFFF
            kind = stat.S_IFMT(mode)
            if kind not in (0, stat.S_IFDIR, stat.S_IFREG):
                fail("ZIP links and special files are not installation inputs")


def inventory(directory, manifest, excluded):
    actual = archive_tools.tree(directory)
    expected = manifest.get("files_sha256")
    if not isinstance(expected, dict) or set(actual) != set(expected) | set(excluded):
        fail("Archive file inventory differs from its manifest")
    for name, value in expected.items():
        if actual[name] != value:
            fail("Archive file hash mismatch: " + name)


def clean_source(manifest, prefix=""):
    commit = manifest.get(prefix + "source_commit", "")
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        fail("Manifest needs a full source commit: " + prefix)
    if manifest.get(prefix + "source_dirty") is not False:
        fail("Installation requires clean committed inputs: " + prefix)
    return commit


def base_url(value):
    parsed = urlsplit(value)
    try:
        parsed.port
    except ValueError:
        fail("Invalid --base-url port")
    if (parsed.scheme not in ("http", "https") or not parsed.hostname
            or parsed.username or parsed.password or parsed.query or parsed.fragment
            or parsed.path not in ("", "/") or not value.isascii()
            or any(character.isspace() or character in "'\"\\" for character in value)):
        fail("--base-url must be an explicit HTTP(S) root URL without credentials, query or fragment")
    return urlunsplit((parsed.scheme, parsed.netloc, "/", "", ""))


def coolify_variant(local_compose, port):
    """Render from the same service definition; never duplicate its security policy."""
    substitutions = {
        "context: ./context": "context: ${PICO_INSTALLATION_DIR:?required}/context",
        f'    ports:\n      - "127.0.0.1:{port}:8080"\n': '    expose:\n      - "8080"\n',
    }
    result = local_compose
    for before, after in substitutions.items():
        if result.count(before) != 1:
            fail("Compose template no longer matches the reviewed variant structure")
        result = result.replace(before, after)
    if result.count("source: ./data/") != len(DATA_DIRS):
        fail("Compose template no longer has the four reviewed owner-data mounts")
    return result.replace("source: ./data/", "source: ${PICO_INSTALLATION_DIR:?required}/data/")


def prepare(args):
    archive = Path(args.archive).resolve()
    artifact_sha = archive_tools.digest(archive.read_bytes())
    if artifact_sha != args.artifact_sha256.lower():
        fail("ZIP SHA256 differs from --artifact-sha256")
    output = Path(args.output).absolute()
    # Refuse even a dangling link; never replace any existing owner directory.
    if os.path.lexists(output):
        fail("Choose a fresh output directory; existing paths are never overwritten")
    url = base_url(args.base_url)
    if not 1 <= args.port <= 65535:
        fail("--port must be between 1 and 65535")
    safe_zip(archive)
    with tempfile.TemporaryDirectory(prefix="pico-compose-prepare-") as temporary:
        stage = Path(temporary)
        unpacked = stage / "unpacked"
        unpacked.mkdir()
        archive_tools.unpack(archive, unpacked)
        site = unpacked / "pico"
        if (unpacked / "lab-manifest.json").is_file():
            profile = "manual"
            package = json.loads((unpacked / "lab-manifest.json").read_text(encoding="utf-8"))
            inventory(unpacked, package, {"lab-manifest.json"})
            source_commit = clean_source(package, "candidate_")
            clean_source(package, "builder_")
            clean_source(package, "demo_")
            native = json.loads((unpacked / "candidate-build-manifest.json").read_text(encoding="utf-8"))
            if source_commit != clean_source(native):
                fail("Manual and native source identities differ")
            # The manual profile may add themes/assets, but cannot alter the engine.
            actual = archive_tools.tree(site)
            for name, value in native["files_sha256"].items():
                if not name.startswith(("content/", "config/")) and actual.get(name) != value:
                    fail("Manual package changed a native engine file: " + name)
        else:
            profile = "native"
            if sorted(p.name for p in unpacked.iterdir()) != ["pico"]:
                fail("Native ZIP must contain only pico/")
            package = json.loads((site / "build-manifest.json").read_text(encoding="utf-8"))
            inventory(site, package, {"build-manifest.json"})
            native = package
            source_commit = clean_source(native)
        required = (".htaccess", "index.php", "vendor/autoload.php", "lib/Pico.php",
                    "content/index.md", "content/404.md", "config/config.yml", "themes/default/index.twig")
        if not all((site / name).is_file() for name in required):
            fail("Prepared ZIP lacks required Pico runtime/site files")
        lock = json.loads((site / "composer.lock").read_text(encoding="utf-8"))
        if len(lock["packages"]) != 7 or len(native.get("dependencies", [])) != 7:
            fail("This profile requires the reviewed seven-library runtime")
        prepared = stage / "installation"
        context = prepared / "context"
        runtime = context / "pico"
        shutil.copytree(site, runtime)
        (runtime / "build-manifest.json").unlink(missing_ok=True)
        (prepared / "data").mkdir()
        for name in DATA_DIRS:
            target = prepared / "data" / name
            if (runtime / name).exists():
                shutil.move(str(runtime / name), target)
            else:
                target.mkdir(parents=True)
            (runtime / name).mkdir()
        config = prepared / "data/config/config.yml"
        original_config = config.read_bytes()
        text = original_config.decode("utf-8")
        text, count = re.subn(r"(?m)^base_url:.*$", "base_url: '" + url + "'", text)
        if count != 1:
            fail("Config must contain exactly one top-level base_url setting")
        # Apache always enables mod_rewrite. Query-only mode would otherwise
        # ignore unknown pretty paths and incorrectly serve the home page (200).
        text, count = re.subn(r"(?m)^rewrite_url:.*$", "rewrite_url: true", text)
        if count != 1:
            fail("Config must contain exactly one top-level rewrite_url setting")
        config.write_text(text, encoding="utf-8", newline="\n")
        initial_data = archive_tools.tree(prepared / "data")
        site_sha = archive_tools.digest(json.dumps(initial_data, sort_keys=True, separators=(",", ":")).encode())
        shared_files = {}
        for name in ("Dockerfile", "apache.conf", "php.ini", "healthcheck.php"):
            content = (SHARED / name).read_bytes().replace(b"\r\n", b"\n")
            shared_files[name] = archive_tools.digest(content)
            # Keep the tested K4 protections, without carrying its destination name.
            content = content.replace(b"pico.gks.es", b"localhost")
            if name == "Dockerfile":
                content = content.replace(b"K4 LAB candidate", b"local Compose candidate")
            (context / name).write_bytes(content)
        provenance = {
            "status": "prepared Compose installation; execution and deployment are separate actions",
            "distribution_version": native.get("distribution_version"),
            "profile": profile, "candidate_source_commit": source_commit,
            "candidate_archive": archive.name, "candidate_archive_sha256": artifact_sha,
            "base_image": archive_tools.BASE_IMAGE, "base_url": url,
            "config_override": {"base_url": url, "rewrite_url": True,
                                "source_sha256": archive_tools.digest(original_config),
                                "installed_sha256": archive_tools.digest(config.read_bytes())},
            "initial_data_sha256": site_sha, "initial_data_files_sha256": initial_data,
            "engine_files_sha256": archive_tools.tree(runtime),
            "shared_runtime_templates_sha256": shared_files,
            "preparation_sources_sha256": {
                path.relative_to(HERE.parent.parent).as_posix(): archive_tools.digest(
                    path.read_bytes().replace(b"\r\n", b"\n"))
                for path in (Path(__file__), HERE / "compose.yaml", SHARED / "prepare.py")},
            "runtime_packages": [{"name": p["name"], "version": p["version"]} for p in lock["packages"]],
            "policy": {"user": "33:33", "root_read_only": True, "data_bind_read_only": True,
                       "data_directories": list(DATA_DIRS), "published_address": "127.0.0.1",
                       "host_port": args.port, "internal_port": 8080},
            "coolify_contract": {"installation_directory_variable": "PICO_INSTALLATION_DIR",
                                 "directory_on_daemon_host": "required approved absolute path",
                                 "host_ports": [], "expose": [8080],
                                 "verification_scope": "local Compose contract, not a Coolify panel deployment"},
        }
        archive_tools.write_json(context / "candidate-build-manifest.json", native)
        archive_tools.write_json(context / "provenance.json", provenance)
        archive_tools.write_json(prepared / "installation.json", provenance)
        template = (HERE / "compose.yaml").read_text(encoding="utf-8")
        for key, value in {"REVIEWED_SOURCE_SHA": source_commit, "REVIEWED_ARCHIVE_SHA": artifact_sha,
                           "REVIEWED_SITE_SHA": site_sha, "HTTP_PORT": str(args.port)}.items():
            template = template.replace(key, value)
        (prepared / "compose.yaml").write_text(template, encoding="utf-8", newline="\n")
        (prepared / "coolify-compose.yaml").write_text(coolify_variant(template, args.port),
                                                       encoding="utf-8", newline="\n")
        (context / ".dockerignore").write_text("**/.git\n**/Thumbs.db\n**/.DS_Store\n", encoding="utf-8")
        # Host owner retains write access; the web UID only sees read-only binds.
        for path in prepared.rglob("*"):
            path.chmod(0o755 if path.is_dir() else 0o644)
        prepared.chmod(0o755)
        output.parent.mkdir(parents=True, exist_ok=True)
        # copytree(exist_ok=False) handles a concurrent output creation safely too.
        shutil.copytree(prepared, output)
    print(json.dumps({"output": str(output), "profile": profile, "source_commit": source_commit,
                      "archive_sha256": artifact_sha, "base_url": url,
                      "next": "cd OUTPUT && docker compose up --build --detach --wait"}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, help="Exact prepared native/manual ZIP; never a GitHub source ZIP")
    parser.add_argument("--artifact-sha256", required=True, help="Reviewed SHA256 of the entire ZIP")
    parser.add_argument("--base-url", required=True, help="Complete public root URL, e.g. http://127.0.0.1:8080/")
    parser.add_argument("--output", required=True, help="Fresh installation directory; never an existing site")
    parser.add_argument("--port", type=int, default=8080, help="Host loopback port (container always uses 8080)")
    prepare(parser.parse_args())
