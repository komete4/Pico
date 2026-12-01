#!/usr/bin/env python3
"""Exercise the documented one-line installer on disposable LOCAL Linux Docker. MIT."""
import argparse
import hashlib
import http.client as http_client
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0-beta.1"
ASSET = "pico-compose-native-" + VERSION + ".zip"
RELEASE = "https://github.com/komete4/Pico/releases/download/revival-v" + VERSION + "/"
EXPECTED = "a361144a1f2f08efd085c9f8add39ac8c5e4ef085c2c93176389264edc18d78a"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def tree(directory):
    result = {}
    for path in sorted(directory.rglob("*")):
        assert not path.is_symlink(), ("Unexpected fixture symlink", path)
        if path.is_file():
            result[path.relative_to(directory).as_posix()] = sha(path.read_bytes())
    return result


def command(arguments, **kwargs):
    return subprocess.check_output(arguments, text=True, **kwargs).strip()


def documented_line(path):
    text = path.read_text(encoding="utf-8")
    block = re.search(r"```(?:sh|bash)\s*\n([^\n]+)\n```", text)
    assert block, ("Missing single-line shell block", path)
    line = block[1].strip()
    assert "IMMUTABLE_SCRIPT_REF" not in line, "Pin the actual installer commit before this acceptance test"
    urls = re.findall(r"https://raw\.githubusercontent\.com/komete4/Pico/[0-9a-f]{40}/scripts/install-native\.sh", line)
    assert len(urls) == 1, ("Use one immutable installer URL", path)
    assert "mktemp" in line and "&&" in line and "bash" in line and "| bash" not in line
    return line, urls[0]


def test(args):
    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    report = {"status": "running", "version": VERSION, "published_asset": RELEASE + ASSET,
              "published_asset_sha256": EXPECTED, "cases": [], "http_checks": [],
              "limits": ["Disposable Linux runner and synthetic owner files only",
                         "No production host, upstream or published asset changed",
                         "No human beginner, graphical editor, Windows or macOS acceptance"]}
    base_env = dict(os.environ)
    for key in tuple(base_env):
        if key.startswith("COMPOSE_"):
            base_env.pop(key)
    assert sys.platform.startswith("linux"), "Run only on disposable Linux"
    assert os.geteuid() != 0, "Acceptance must run as an unprivileged user, without sudo"
    assert not base_env.get("DOCKER_HOST"), "Unset DOCKER_HOST: remote daemons are forbidden"
    endpoint = json.loads(command(["docker", "context", "inspect", "--format", "{{json .Endpoints.docker.Host}}"], env=base_env))
    assert endpoint.startswith("unix://"), ("Local Unix-socket daemon required", endpoint)
    command(["docker", "info", "--format", "{{.OSType}}"], env=base_env)
    assert command(["docker", "info", "--format", "{{.OSType}}"], env=base_env) == "linux"
    command(["docker", "compose", "version"], env=base_env)
    for utility in ("bash", "curl", "unzip", "sha256sum", "docker"):
        assert shutil.which(utility), ("Missing test prerequisite", utility)
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 8132))
    line, installer_url = documented_line(ROOT / "docs/revival/ONE-COMMAND.md")
    assert line == documented_line(ROOT / "docs/revival/UN-COMANDO.md")[0], "EN/ES must publish the same exact line"
    fetched = urllib.request.urlopen(installer_url, timeout=60).read()
    assert fetched == (ROOT / "scripts/install-native.sh").read_bytes().replace(b"\r\n", b"\n"), "Pinned installer URL differs from the tested source"
    report.update({"command": line, "installer_url": installer_url, "installer_sha256": sha(fetched),
                   "uid": os.geteuid(), "docker_endpoint": endpoint,
                   "source_commit": command(["git", "rev-parse", "HEAD"], cwd=ROOT),
                   "docker_version": command(["docker", "version", "--format", "{{.Server.Version}}"], env=base_env),
                   "compose_version": command(["docker", "compose", "version", "--short"], env=base_env)})
    installations = []

    with tempfile.TemporaryDirectory(prefix="pico-installer-acceptance-") as temporary:
        stage = Path(temporary).resolve()
        fixture = stage / "downloads"
        fixture.mkdir()
        archive = fixture / ASSET
        sums = fixture / "SHA256SUMS"
        archive.write_bytes(urllib.request.urlopen(RELEASE + ASSET, timeout=90).read())
        sums.write_bytes(urllib.request.urlopen(RELEASE + "SHA256SUMS", timeout=60).read())
        assert sha(archive.read_bytes()) == EXPECTED
        matching = [row.split()[0] for row in sums.read_text().splitlines() if row.split()[1:] == [ASSET]]
        assert matching == [EXPECTED]
        corrupted = fixture / "corrupt.zip"
        payload = bytearray(archive.read_bytes())
        payload[0] ^= 1
        corrupted.write_bytes(payload)
        real_curl, real_docker, real_unzip = [shutil.which(name) for name in ("curl", "docker", "unzip")]

        def installation(parent):
            target = parent / "pico"
            project = "pico-" + sha(str(target.resolve()).encode("utf-8"))[:12]
            entry = (target, project)
            if entry not in installations:
                installations.append(entry)
            return entry

        def compose(entry):
            target, project = entry
            assert target.resolve().is_relative_to(stage)
            return [real_docker, "compose", "--project-directory", str(target), "-f", str(target / "compose.yaml"), "-p", project]

        def stop(entry):
            target, _ = entry
            if (target / "compose.yaml").is_file():
                result = subprocess.run(compose(entry) + ["down"], env=base_env, capture_output=True, text=True, timeout=120)
                assert result.returncode == 0, result.stdout + result.stderr

        def http(path, status, marker=None):
            connection = http_client.HTTPConnection("127.0.0.1", 8132, timeout=15)
            connection.request("GET", path)
            response = connection.getresponse()
            data = response.read()
            headers = dict(response.getheaders())
            connection.close()
            body = data.decode("utf-8", errors="replace")
            assert response.status == status, (path, response.status, body[:300])
            if marker:
                assert marker in body, (path, marker, body[:300])
            assert not any(term in body for term in ("Fatal error:", "Deprecated:", "Stack trace:", "<?php")), path
            report["http_checks"].append({"path": path, "status": response.status, "bytes": len(data), "sha256": sha(data)})
            return body, headers

        def policy(entry):
            cid = command(compose(entry) + ["ps", "-q", "pico"], env=base_env)
            assert cid and "\n" not in cid
            record = json.loads(command([real_docker, "inspect", cid], env=base_env))[0]
            assert record["Config"]["Labels"]["com.docker.compose.project"] == entry[1]
            assert record["Config"]["User"] == "33:33"
            assert record["HostConfig"]["ReadonlyRootfs"] is True
            assert "ALL" in record["HostConfig"]["CapDrop"]
            assert any(item.startswith("no-new-privileges") for item in record["HostConfig"]["SecurityOpt"])
            assert record["State"]["Health"]["Status"] == "healthy"
            binds = [mount for mount in record["Mounts"] if mount["Type"] == "bind"]
            expected = {"/var/www/html/" + name: str(entry[0] / "data" / name) for name in ("content", "config", "assets", "themes")}
            assert {mount["Destination"]: mount["Source"] for mount in binds} == expected
            assert all(mount["RW"] is False for mount in binds)
            assert command(compose(entry) + ["port", "pico", "8080"], env=base_env) == "127.0.0.1:8132"
            return cid

        def execute(name, parent, environment=None, success=True):
            parent.mkdir(exist_ok=True)
            entry = installation(parent)
            started = time.monotonic()
            result = subprocess.run(["bash", "-c", line], cwd=parent, env=environment or base_env,
                                    capture_output=True, text=True, timeout=900)
            (output / (name + ".log")).write_text(result.stdout + "\nSTDERR:\n" + result.stderr, encoding="utf-8", newline="\n")
            if success:
                assert result.returncode == 0, (name, result.returncode, result.stdout[-3000:], result.stderr[-3000:])
                assert "http://127.0.0.1:8132/" in result.stdout
                assert str(entry[0] / "data/content/index.md") in result.stdout, (name, result.stdout)
            else:
                assert result.returncode != 0, (name, "Failure incorrectly returned success", result.stdout)
                assert not re.search(r"(?m)^(?:URL:|Pico is ready:)\s*http://127\.0\.0\.1:8132", result.stdout), (name, "Failure printed a success URL")
            report["cases"].append({"name": name, "status": "pass", "installer_exit_code": result.returncode,
                                    "seconds": round(time.monotonic() - started, 3)})
            print("PASS " + name, flush=True)
            return entry

        def fault_environment(name, kind):
            bindir = stage / ("shim-" + name)
            bindir.mkdir()
            if kind == "checksum":
                code = f'''#!/usr/bin/env python3
import os, shutil, sys
args = sys.argv[1:]
url = next((arg for arg in args if arg.startswith(("https://", "http://"))), "")
if url == {RELEASE + ASSET!r}:
    flag = "--output" if "--output" in args else "-o"
    shutil.copyfile({str(corrupted)!r}, args[args.index(flag) + 1])
    raise SystemExit(0)
os.execv({real_curl!r}, [{real_curl!r}, *args])
'''
                (bindir / "curl").write_text(code, encoding="utf-8")
                (bindir / "curl").chmod(0o755)
                spy = output / "bad-checksum-unzip-called"
                (bindir / "unzip").write_text(f'''#!/usr/bin/env python3
from pathlib import Path
import os, sys
Path({str(spy)!r}).write_text("unexpected extraction")
os.execv({real_unzip!r}, [{real_unzip!r}, *sys.argv[1:]])
''', encoding="utf-8")
                (bindir / "unzip").chmod(0o755)
            else:
                (bindir / "docker").write_text(f'''#!/usr/bin/env python3
import os, sys
args = sys.argv[1:]
if "compose" in args and "up" in args and "--help" not in args:
    print("Injected Compose startup failure", file=sys.stderr)
    raise SystemExit(42)
os.execv({real_docker!r}, [{real_docker!r}, *args])
''', encoding="utf-8")
                (bindir / "docker").chmod(0o755)
            return dict(base_env, PATH=str(bindir) + os.pathsep + base_env["PATH"])

        try:
            bad = stage / "bad checksum"
            execute("bad-checksum", bad, fault_environment("checksum", "checksum"), success=False)
            assert not (bad / "pico").exists(), "Bad checksum published an installation"
            assert not (output / "bad-checksum-unzip-called").exists(), "ZIP extracted before checksum verification"

            clean = stage / "empty site con acento á"
            clean.mkdir()
            assert not list(clean.iterdir())
            current = execute("clean-exact-one-line", clean)
            cid = policy(current)
            assert (current[0] / ".env").read_text() == "COMPOSE_PROJECT_NAME=" + current[1] + "\n"
            assert (current[0] / "data/content/index.md").stat().st_uid == os.geteuid()
            http("/", 200, "A small home for your words.")
            _, headers = http("/robots.txt", 200, "User-agent: *")
            assert headers.get("Content-Type", "").split(";")[0] == "text/plain"
            for path in ("/content/index.md", "/config/config.yml", "/vendor/autoload.php", "/lib/Pico.php", "/themes/default/index.twig"):
                http(path, 403)
            http("/missing-installer-page-50dc", 404)

            original = tree(current[0])
            occupied = stage / "occupied port different project"
            second = execute("occupied-port", occupied, success=False)
            assert second[1] != current[1]
            assert policy(current) == cid, "Occupied-port install replaced the first installation's container"
            assert tree(current[0]) == original, "Occupied-port install changed the first installation"
            http("/", 200, "A small home for your words.")
            stop(second)
            assert policy(current) == cid, "Stopping the failed second project affected the first"

            content = current[0] / "data/content/index.md"
            content.write_text("---\nTitle: Owner retained page\n---\n\n# Installer owner edit\n\nThese Markdown words must survive.\n", encoding="utf-8")
            config = current[0] / "data/config/config.yml"
            changed, replacements = re.subn(r"(?m)^site_title:.*$", "site_title: Retained configuration title", config.read_text(encoding="utf-8"))
            assert replacements == 1
            config.write_text(changed, encoding="utf-8")
            owner_note = current[0] / "data/content/owner-note.md"
            owner_note.write_text("---\nTitle: Retained note\n---\n\n# Retained owner note\n", encoding="utf-8")
            edited = tree(current[0])
            inherited_compose = dict(base_env, COMPOSE_FILE=str(stage / "unrelated-compose.yaml"),
                                     COMPOSE_PROJECT_NAME="unrelated-pico-project")
            execute("rerun-owner-edits", clean, inherited_compose)
            policy(current)
            assert tree(current[0]) == edited, "Rerun overwrote content, configuration or installation files"
            body, _ = http("/", 200, "Installer owner edit")
            assert "Retained configuration title" in body
            http("/owner-note", 200, "Retained owner note")

            stop(current)
            backup = stage / "whole-installation-backup.tar.gz"
            subprocess.run(["tar", "-czf", str(backup), "-C", str(clean), "pico"], check=True)
            backup_sum = backup.with_suffix(backup.suffix + ".sha256")
            backup_sum.write_text(sha(backup.read_bytes()) + "  " + backup.name + "\n", encoding="utf-8")
            subprocess.run(["sha256sum", "-c", backup_sum.name], cwd=stage, check=True)
            content.write_text("Destroyed synthetic fixture\n", encoding="utf-8")
            config.write_text("Invalid synthetic fixture\n", encoding="utf-8")
            assert current[0].resolve().is_relative_to(stage) and current[0].resolve() != stage
            current[0].rename(clean / "pico-before-restore")
            subprocess.run(["tar", "-xzf", str(backup), "-C", str(clean)], check=True)
            assert tree(current[0]) == edited
            execute("backup-restore-original-path", clean)
            policy(current)
            assert tree(current[0]) == edited
            http("/", 200, "Installer owner edit")
            stop(current)

            failed = stage / "injected startup failure"
            failed_entry = execute("startup-failure", failed, fault_environment("startup", "startup"), success=False)
            assert (failed_entry[0] / "data/content/index.md").is_file(), "Startup failure removed staged data"
            failed_before = tree(failed_entry[0])
            execute("startup-failure-recovery", failed)
            policy(failed_entry)
            assert tree(failed_entry[0]) == failed_before, "Startup recovery replaced existing files"
            http("/", 200, "A small home for your words.")
            stop(failed_entry)

            foreign = stage / "foreign existing folder"
            foreign_target = foreign / "pico"
            (foreign_target / "data/content").mkdir(parents=True)
            (foreign_target / "data/content/owner.md").write_text("User-owned data, never replace\n", encoding="utf-8")
            foreign_before = tree(foreign_target)
            execute("foreign-partial-target", foreign, success=False)
            assert tree(foreign_target) == foreign_before
            assert not (foreign_target / "compose.yaml").exists()

            report.update({"status": "pass", "unprivileged_linux": True, "exact_documented_one_line_executed": True,
                           "bad_checksum_rejected_before_extraction": True, "occupied_project_untouched": True,
                           "owner_content_config_and_all_files_preserved_on_rerun": True,
                           "whole_installation_backup_restore_hashes_equal": True,
                           "startup_failure_retained_files_and_recovered": True,
                           "foreign_partial_target_untouched": True,
                           "published_asset_modified": False, "production_accessed": False})
        except BaseException as error:
            report.update({"status": "failed", "failure": repr(error)})
            raise
        finally:
            for entry in reversed(installations):
                try:
                    stop(entry)
                except Exception as error:
                    report.setdefault("cleanup_errors", []).append(repr(error))
            if report.get("cleanup_errors"):
                report["status"] = "failed"
            (output / "summary.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    assert not report.get("cleanup_errors"), report.get("cleanup_errors")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(ROOT / "artifacts/install-native"), help="Local logs and JSON evidence directory")
    test(parser.parse_args())
