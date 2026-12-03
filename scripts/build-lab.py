#!/usr/bin/env python3
"""Build a separate, reproducible manual-site ZIP from a verified native ZIP. MIT."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tempfile
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("pico_prepare_inputs", ROOT / "deploy/k4-lab/prepare.py")
inputs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inputs)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def tree(directory):
    return {p.relative_to(directory).as_posix(): digest(p.read_bytes())
            for p in sorted(directory.rglob("*"), key=lambda p: p.relative_to(directory).as_posix()) if p.is_file()}


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def build(args):
    editorial = getattr(args, "editorial", False)
    if editorial and args.theme != "cabros":
        raise SystemExit("--editorial requires --theme cabros")
    builder_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    builder_dirty = bool(subprocess.check_output(
        ["git", "status", "--porcelain=v1", "--untracked-files=all"], cwd=ROOT))
    if builder_dirty and not args.allow_dirty:
        raise SystemExit("Lab builder requires a clean committed checkout; --allow-dirty is development only")
    archive = Path(args.archive).resolve()
    archive_sha = digest(archive.read_bytes())
    if archive_sha != args.artifact_sha256.lower():
        raise SystemExit("Native archive SHA256 differs from --artifact-sha256")
    output = Path(args.output).resolve()
    if output.exists():
        raise SystemExit("Choose a fresh --output directory; existing paths are never removed")
    demo = Path(args.demo).absolute()
    source = inputs.demo_inputs(demo, args.allow_dirty)
    overlay_path = ROOT / "cabros-demo/manual"
    overlay = inputs.demo_inputs(overlay_path, args.allow_dirty) if editorial else None
    optional_theme = None
    theme_builder = None
    if args.theme == 'cabros':
        theme_spec = importlib.util.spec_from_file_location('pico_manual_cabros', ROOT / 'scripts/build-cabros.py')
        theme_builder = importlib.util.module_from_spec(theme_spec)
        theme_spec.loader.exec_module(theme_builder)
        optional_theme = theme_builder.theme_inputs(args.allow_dirty)
    php = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    with tempfile.TemporaryDirectory(prefix="pico-manual-build-") as temporary:
        stage = Path(temporary)
        inputs.unpack(archive, stage)
        if sorted(p.name for p in stage.iterdir()) != ["pico"]:
            raise SystemExit("Native archive must contain only its pico/ installation directory")
        site = stage / "pico"
        native = json.loads((site / "build-manifest.json").read_text(encoding="utf-8"))
        if not re.fullmatch(r"[0-9a-f]{40}", native.get("source_commit", "")):
            raise SystemExit("Native manifest needs a full source_commit")
        if native.get("source_dirty") and not args.allow_dirty:
            raise SystemExit("Native archive is dirty; --allow-dirty is for development only")
        actual = tree(site)
        if set(actual) != set(native["files_sha256"]) | {"build-manifest.json"}:
            raise SystemExit("Native file inventory differs from its manifest")
        for name, expected in native["files_sha256"].items():
            if actual[name] != expected:
                raise SystemExit("Native file hash mismatch: " + name)
        original_engine = {name: value for name, value in actual.items()
                           if not name.startswith(("content/", "config/")) and name != "build-manifest.json"}
        # Remove only staged starter data in a newly allocated temporary directory.
        for name in ("content", "config"):
            target = site / name
            assert target.resolve().parent == site.resolve() and site.parent == stage
            shutil.rmtree(target)
        normalized_demo = {}
        normalized_overlay = {}
        extensions = {"content": {".md"}, "config": {".yml", ".yaml"},
                      "themes": {".twig", ".yml", ".yaml", ".css"},
                      "assets": {".svg", ".png", ".jpg", ".jpeg", ".webp", ".avif", ".gif", ".ico", ".txt", ".pdf"}}
        content_sources = [(source, normalized_demo)]
        if overlay:
            content_sources.append((overlay, normalized_overlay))
        for content_source, normalized in content_sources:
            for name, data in sorted(content_source["files"].items()):
                relative = PurePosixPath(name)
                editorial_index = content_source is overlay and name == "llms.txt"
                if relative.parts[0] not in extensions and not editorial_index:
                    continue
                if not editorial_index and relative.suffix.lower() not in extensions[relative.parts[0]]:
                    raise SystemExit("Unsupported demo file type: " + name)
                if relative.parts[:2] == ("themes", "default") or name in original_engine:
                    raise SystemExit("Demo may not replace native engine or default theme: " + name)
                if any(part.startswith(".") for part in relative.parts):
                    raise SystemExit("Hidden files are not demo publication inputs: " + name)
                # Match the editorial preview composition: content/config/assets
                # from the manual followed by the overlay, and the CabrOS package.
                if editorial and relative.parts[0] == "themes":
                    if content_source is overlay:
                        raise SystemExit("Editorial overlay may not supply theme files: " + name)
                    continue
                data = data.replace(b"\r\n", b"\n") if relative.suffix.lower() in inputs.TEXT_SUFFIXES else data
                destination = site.joinpath(*relative.parts)
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(data)
                normalized[name] = digest(data)
        # Manual hosting evaluation starts with query routes and a visible URL
        # placeholder. The versioned demo/K4 source is never changed.
        if optional_theme:
            for name, data in optional_theme['files'].items():
                path = site / name
                if path.exists():
                    raise SystemExit('Optional theme may not replace an existing package file: ' + name)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
        config_path = site / "config/config.yml"
        config_text = config_path.read_text(encoding="utf-8")
        config_text, url_count = re.subn(r"(?m)^base_url:.*$", "base_url: https://example.com/", config_text)
        config_text, rewrite_count = re.subn(r"(?m)^rewrite_url:.*$", "rewrite_url: false", config_text)
        if (url_count, rewrite_count) != (1, 1):
            raise SystemExit("Demo config must have exactly one base_url and rewrite_url")
        config_text, theme_count = re.subn(r'(?m)^theme:.*$', 'theme: ' + args.theme, config_text)
        if theme_count != 1:
            raise SystemExit('Demo config must have exactly one theme')
        config_path.write_text(config_text, encoding="utf-8", newline="\n")
        config_override = {"base_url": "https://example.com/", "rewrite_url": False, "theme": args.theme,
                           "source_sha256": (normalized_overlay if overlay else normalized_demo)["config/config.yml"],
                           "installed_sha256": digest(config_path.read_bytes())}
        config_check = r'''
require $argv[1] . '/vendor/autoload.php';
$config = Symfony\Component\Yaml\Yaml::parseFile($argv[1] . '/config/config.yml');
$theme = Symfony\Component\Yaml\Yaml::parseFile($argv[1] . '/themes/' . $argv[2] . '/pico-theme.yml');
if (($config['theme'] ?? null) !== $argv[2] || ($config['debug'] ?? null) !== false
    || ($config['twig_config']['autoescape'] ?? null) !== 'html'
    || ($config['twig_config']['debug'] ?? null) !== false
    || (string) ($theme['api_version'] ?? '') !== '4') {
    throw new RuntimeException('Lab requires API 4, explicit debug:false and HTML escaping');
}
'''
        subprocess.run([php, "-r", config_check, str(site), args.theme], check=True)
        final_engine = tree(site)
        if any(final_engine.get(name) != value for name, value in original_engine.items()):
            raise SystemExit("Native engine/default theme bytes changed during overlay")
        (site / "build-manifest.json").unlink()
        write_json(stage / "candidate-build-manifest.json", native)
        instructions = source["files"].get("INSTALAR.md", source["files"].get("README.md"))
        if instructions is None:
            raise SystemExit("Demo needs INSTALAR.md or README.md installation instructions")
        (stage / "LEEME.md").write_bytes(instructions.replace(b"\r\n", b"\n"))
        if 'INSTALL.md' in source['files']:
            (stage / 'README.md').write_bytes(source['files']['INSTALL.md'].replace(b'\r\n', b'\n')
                                             .replace(b'](INSTALAR.md)', b'](LEEME.md)'))
        if optional_theme and theme_builder.theme_inputs(args.allow_dirty) != optional_theme:
            raise SystemExit('Optional theme changed during build')
        if source != inputs.demo_inputs(demo, args.allow_dirty):
            raise SystemExit("Demo inputs changed during build; retry once writing has finished")
        if overlay and overlay != inputs.demo_inputs(overlay_path, args.allow_dirty):
            raise SystemExit("Editorial overlay inputs changed during build; retry once writing has finished")
        if not args.allow_dirty and subprocess.check_output(
                ["git", "status", "--porcelain=v1", "--untracked-files=all"], cwd=ROOT):
            raise SystemExit("Checkout changed during lab preparation; retry from committed inputs")
        demo_epoch = int(subprocess.check_output(["git", "show", "-s", "--format=%ct", source["commit"]], cwd=ROOT, text=True))
        epoch = max(native["source_date_epoch"], demo_epoch)
        if overlay:
            overlay_epoch = int(subprocess.check_output(
                ["git", "show", "-s", "--format=%ct", overlay["commit"]], cwd=ROOT, text=True))
            epoch = max(epoch, overlay_epoch)
        manifest = {
            "status": "experimental independent manual-site distribution",
            "distribution_version": native.get("distribution_version"),
            "candidate_archive": archive.name, "candidate_archive_sha256": archive_sha,
            "candidate_source_commit": native["source_commit"],
            "candidate_source_dirty": bool(native.get("source_dirty")),
            "builder_source_commit": builder_commit, "builder_source_dirty": builder_dirty,
            "demo_source_commit": source["commit"], "demo_source_dirty": source["dirty"],
            "source_date_epoch": epoch,
            "demo_files_sha256": normalized_demo,
            "demo_tree_sha256": digest(json.dumps(normalized_demo, sort_keys=True, separators=(",", ":")).encode()),
            "manual_profile_config_override": config_override,
            "native_engine_preserved": True,
            "selected_theme": args.theme,
            "optional_theme_source": {"commit": optional_theme['commit'], "dirty": optional_theme['dirty'],
                                      "files_sha256": {n: digest(d) for n, d in optional_theme['files'].items()}}
                                     if optional_theme else None,
            "files_sha256": tree(stage),
        }
        editorial_provenance = {
            "selected_profile": "editorial",
            "overlay_source_commit": overlay["commit"], "overlay_source_dirty": overlay["dirty"],
            "overlay_files_sha256": normalized_overlay,
            "overlay_tree_sha256": digest(json.dumps(normalized_overlay, sort_keys=True, separators=(",", ":")).encode()),
        } if overlay else {}
        manifest.update(editorial_provenance)
        write_json(stage / "lab-manifest.json", manifest)
        output.mkdir(parents=True)
        shutil.copytree(stage, output / "unpacked")
        bundle = output / "pico-lab-manual.zip"
        with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as target:
            entries = sorted(stage.rglob("*"), key=lambda p: p.relative_to(stage).as_posix())
            for path in entries:
                name = path.relative_to(stage).as_posix() + ("/" if path.is_dir() else "")
                info = zipfile.ZipInfo(name, time.gmtime(max(epoch, 315532800))[:6])
                info.create_system = 3
                info.external_attr = (0o40755 if path.is_dir() else 0o100644) << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                target.writestr(info, b"" if path.is_dir() else path.read_bytes(), compresslevel=9)
        files = [p for p in stage.rglob("*") if p.is_file()]
        metrics = {"distribution_version": native.get("distribution_version"),
                   "archive": bundle.name, "archive_sha256": digest(bundle.read_bytes()),
                   "zip_bytes": bundle.stat().st_size, "files": len(files),
                   "extracted_bytes": sum(p.stat().st_size for p in files),
                   "markdown_pages": len(list((site / "content").rglob("*.md"))),
                   "runtime_dependencies": len(native["dependencies"]),
                   "candidate_source_commit": native["source_commit"],
                   "builder_source_commit": builder_commit, "builder_source_dirty": builder_dirty,
                   "demo_source_commit": source["commit"],
                   "candidate_source_dirty": manifest["candidate_source_dirty"],
                   "demo_source_dirty": source["dirty"]}
        metrics.update(editorial_provenance)
        write_json(output / "metrics.json", metrics)
        (output / "SHA256SUMS").write_text(f"{metrics['archive_sha256']}  {bundle.name}\n", encoding="utf-8", newline="\n")
        print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True)
    parser.add_argument("--artifact-sha256", required=True)
    parser.add_argument("--demo", default=str(ROOT / "demo-site"))
    parser.add_argument("--php", default="php")
    parser.add_argument('--theme', choices=['lab', 'cabros'], default='lab', help='Optional manual presentation; native starter is unaffected')
    parser.add_argument('--editorial', action='store_true', help='Overlay the bilingual editorial homes/hubs/specimens; requires --theme cabros')
    parser.add_argument("--output", default=str(ROOT / "artifacts/manual-lab"))
    parser.add_argument("--allow-dirty", action="store_true", help="Development inputs only; never a frozen review candidate")
    build(parser.parse_args())
