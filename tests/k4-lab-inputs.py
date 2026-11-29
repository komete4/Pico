#!/usr/bin/env python3
"""Regress Git-bound K4 packaging inputs in an isolated fixture repository. MIT."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def git(repository, *args, input=None):
    return subprocess.check_output(["git", "-C", str(repository), *args], input=input).strip()


def regression(args):
    archive = Path(args.archive).resolve()
    artifact_sha = hashlib.sha256(archive.read_bytes()).hexdigest()
    php = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    build_root = ROOT / ".build"
    build_root.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="k4-inputs-", dir=build_root) as temporary:
        repository = Path(temporary).resolve()
        assert repository.parent == build_root.resolve() and repository.name.startswith("k4-inputs-")
        # Only this fixture's index/history are changed; the real repository is read-only.
        shutil.copytree(ROOT / "deploy/k4-lab", repository / "deploy/k4-lab")
        names = git(ROOT, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "demo-site").split(b"\0")
        for raw_name in names:
            if not raw_name:
                continue
            name = raw_name.decode()
            source = ROOT / name
            assert source.is_file() and not source.is_symlink()
            target = repository / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
        (repository / ".gitignore").write_text("Thumbs.db\n", encoding="utf-8")
        git(repository, "init", "--quiet")
        git(repository, "config", "core.autocrlf", "false")
        git(repository, "config", "core.symlinks", "false")
        git(repository, "add", "demo-site", ".gitignore")
        git(repository, "-c", "user.name=Pico input regression", "-c", "user.email=pico-input-regression@example.invalid",
            "commit", "--quiet", "-m", "Fixture publication files")
        fixture_commit = git(repository, "rev-parse", "HEAD").decode()
        command = [sys.executable, str(repository / "deploy/k4-lab/prepare.py"), "--archive", str(archive),
                   "--artifact-sha256", artifact_sha, "--demo", str(repository / "demo-site"), "--php", php]

        def prepare(name, extra=(), expected_error=None):
            output = repository / name
            result = subprocess.run(command + ["--output", str(output), *extra], capture_output=True, text=True)
            if expected_error:
                assert result.returncode != 0 and expected_error in result.stderr, result.stdout + result.stderr
                assert not output.exists(), "Rejected inputs left a reviewable-looking output"
                return None
            assert result.returncode == 0, result.stdout + result.stderr
            return output

        clean = prepare("clean")
        clean_review = json.loads((clean / "review.json").read_text())
        assert clean_review["demo_source_commit"] == fixture_commit and clean_review["demo_source_dirty"] is False
        sentinel = b"PICO_IGNORED_THUMBS_SENTINEL_DO_NOT_PACKAGE"
        ignored = repository / "demo-site/assets/Thumbs.db"
        ignored.parent.mkdir(parents=True, exist_ok=True)
        ignored.write_bytes(sentinel)
        ignored_output = prepare("ignored")
        assert (clean / "pico-k4-lab-context.tar.gz").read_bytes() == (ignored_output / "pico-k4-lab-context.tar.gz").read_bytes()
        assert not (ignored_output / "context/pico/assets/Thumbs.db").exists()
        assert not any(sentinel in file.read_bytes() for file in (ignored_output / "context").rglob("*") if file.is_file())
        print("PASS ignored assets/Thumbs.db excluded; entire context archive unchanged")

        home = repository / "demo-site/content/index.md"
        original_home = home.read_bytes()
        home.write_bytes(original_home + b"\nLocal publication edit.\n")
        prepare("dirty-rejected", expected_error="Demo source has uncommitted changes")
        print("PASS edited tracked demo rejected by default without output")
        untracked = repository / "demo-site/assets/local.txt"
        untracked.write_text("Non-ignored development publication file\n", encoding="utf-8")
        dirty = prepare("dirty-development", extra=("--allow-dirty",))
        dirty_review = json.loads((dirty / "review.json").read_text())
        assert dirty_review["demo_source_dirty"] is True and dirty_review["demo_source_commit"] == fixture_commit
        assert (dirty / "context/pico/assets/local.txt").read_bytes() == untracked.read_bytes().replace(b"\r\n", b"\n")
        assert b"Local publication edit." in (dirty / "context/pico/content/index.md").read_bytes()
        assert not (dirty / "context/pico/assets/Thumbs.db").exists()
        print("PASS explicit development mode includes non-ignored edits and records dirty demo source")

        home.write_bytes(original_home)
        untracked.unlink()
        link_blob = git(repository, "hash-object", "-w", "--stdin", input=b"../config/config.yml").decode()
        link_name = "demo-site/assets/source-link"
        git(repository, "update-index", "--add", "--cacheinfo", "120000," + link_blob + "," + link_name)
        git(repository, "-c", "user.name=Pico input regression", "-c", "user.email=pico-input-regression@example.invalid",
            "commit", "--quiet", "-m", "Fixture unsupported source symlink")
        git(repository, "checkout", "--", link_name)
        assert not git(repository, "status", "--porcelain", "--", "demo-site")
        prepare("symlink-rejected", expected_error="Demo symlinks/submodules are not supported")
        print("PASS tracked symlink mode rejected, including emulated Windows symlinks")
        evidence = {"status": "passed in isolated fixture Git repository; real index/history/demo unchanged",
                    "candidate_archive_sha256": artifact_sha, "fixture_source_commit": fixture_commit,
                    "ignored_file": "assets/Thumbs.db", "ignored_context_sha256": clean_review["context_archive_sha256"],
                    "checks": ["clean demo read from HEAD with separate source commit",
                               "ignored sentinel excluded and entire context byte-identical",
                               "edited demo rejected by default without output",
                               "explicit development mode captures tracked/non-ignored untracked files and marks dirty",
                               "tracked symlink mode rejected"]}
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("PASS K4 input provenance regressions; evidence " + str(output))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True)
    parser.add_argument("--php", default="php")
    parser.add_argument("--output", default="artifacts/k4-lab-inputs.json")
    regression(parser.parse_args())
