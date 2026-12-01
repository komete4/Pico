#!/usr/bin/env python3
"""Exercise owner-editable persistence, backups and HTTP on LOCAL Docker only. MIT."""
import argparse
import hashlib
import http.client
import importlib.util
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("pico_compose_prepare", ROOT / "deploy/compose/prepare.py")
prepare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prepare)


def command(args, **kwargs):
    return subprocess.check_output(args, text=True, **kwargs).strip()


def smoke(args):
    assert not os.environ.get("DOCKER_HOST"), "Unset DOCKER_HOST: remote daemons are forbidden"
    endpoint = json.loads(command(["docker", "context", "inspect", "--format", "{{json .Endpoints.docker.Host}}"] ))
    assert endpoint.startswith(("unix://", "npipe://")), ("Remote Docker context refused", endpoint)
    archive = Path(args.archive).resolve()
    sha = hashlib.sha256(archive.read_bytes()).hexdigest()
    project = "pico-compose-" + uuid.uuid4().hex[:10]
    requests = []
    with tempfile.TemporaryDirectory(prefix="pico-compose-smoke-") as temporary:
        stage = Path(temporary)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        installation = stage / "site"
        kit_sha = None
        if args.kit:
            kit = Path(args.kit).resolve()
            kit_sha = hashlib.sha256(kit.read_bytes()).hexdigest()
            prepare.safe_zip(kit)
            extracted = stage / "release-kit"
            prepare.archive_tools.unpack(kit, extracted)
            manifests = list(extracted.glob("*/kit-manifest.json"))
            assert len(manifests) == 1, "Expected one complete release kit"
            installation = manifests[0].parent
            manifest = json.loads(manifests[0].read_text(encoding="utf-8"))
            prepare.inventory(installation, manifest, {"kit-manifest.json"})
            assert manifest["input_archive_sha256"] == sha and manifest["source_dirty"] is False
            metadata = json.loads((installation / "installation.json").read_text(encoding="utf-8"))
            assert metadata["candidate_archive_sha256"] == sha
            assert metadata["candidate_source_commit"] == manifest["source_commit"]
            port = metadata["policy"]["host_port"]
            assert metadata["base_url"] == f"http://127.0.0.1:{port}/"
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", port))
        else:
            subprocess.run([sys.executable, str(ROOT / "deploy/compose/prepare.py"), "--archive", str(archive),
                            "--artifact-sha256", sha, "--base-url", f"http://127.0.0.1:{port}/",
                            "--port", str(port), "--output", str(installation)], check=True)
        compose = ["docker", "compose", "--project-directory", str(installation), "-p", project,
                   "-f", str(installation / "compose.yaml")]
        data = installation / "data"
        original_data = prepare.archive_tools.tree(data)
        original_engine = prepare.archive_tools.tree(installation / "context")
        owner_uid = (data / "content/index.md").stat().st_uid
        assert all(not (path.stat().st_mode & 0o002) for path in data.rglob("*")), "World-writable data"
        subprocess.run(compose + ["config", "--quiet"], check=True)

        def request(path, expected, marker=None, selected_port=None, phase="persistent-install"):
            connection = http.client.HTTPConnection("127.0.0.1", selected_port or port, timeout=10)
            connection.request("GET", path)
            response = connection.getresponse()
            body = response.read().decode("utf-8", errors="replace")
            connection.close()
            assert response.status == expected, (path, response.status, expected, body[:500])
            assert not any(word in body for word in ("Fatal error:", "Warning:", "Deprecated:", "Stack trace:", "<?php")), path
            assert response.getheader("X-Powered-By") is None
            if marker:
                assert marker in body, (path, marker)
            requests.append({"path": path, "status": response.status, "marker": marker, "phase": phase})
            return body

        def policy(selected=None, environment=None):
            selected = selected or compose
            container = command(selected + ["ps", "-q", "pico"], env=environment)
            inspected = json.loads(command(["docker", "inspect", container]))[0]
            assert inspected["HostConfig"]["ReadonlyRootfs"] is True
            assert inspected["Config"]["User"] == "33:33"
            assert "ALL" in inspected["HostConfig"]["CapDrop"]
            assert any(item.startswith("no-new-privileges") for item in inspected["HostConfig"]["SecurityOpt"])
            assert inspected["State"]["Health"]["Status"] == "healthy"
            binds = [mount for mount in inspected["Mounts"] if mount["Type"] == "bind"]
            assert {mount["Destination"] for mount in binds} == {"/var/www/html/" + name for name in prepare.DATA_DIRS}
            assert all(mount["RW"] is False for mount in binds)
            runtime = r'''$paths = ['lib/Pico.php', 'vendor/autoload.php', 'content/index.md', 'config/config.yml', 'assets', 'themes'];
foreach ($paths as $path) {
    if (!is_readable($path) || is_writable($path)) { throw new RuntimeException($path); }
    $target = is_dir($path) ? $path . '/compose-write-probe.txt' : $path;
    if (@file_put_contents($target, 'forbidden') !== false) { throw new RuntimeException('Unexpected write: ' . $target); }
}
if (@file_put_contents('/var/www/html/compose-write-probe.txt', 'forbidden') !== false) { throw new RuntimeException('Writable root'); }
echo json_encode(['php' => PHP_VERSION, 'uid' => posix_geteuid(), 'dom' => extension_loaded('dom'),
'mbstring' => extension_loaded('mbstring'), 'packages' => count(json_decode(file_get_contents('composer.lock'), true)['packages'])]);'''
            value = json.loads(command(selected + ["exec", "-T", "pico", "php", "-r", runtime], env=environment))
            assert value == {"php": "8.4.28", "uid": 33, "dom": True, "mbstring": True, "packages": 7}
            return inspected, value

        def coolify_contract():
            environment = dict(os.environ, PICO_INSTALLATION_DIR=str(installation))
            variant = ["docker", "compose", "--project-directory", str(installation), "-p", project + "-coolify",
                       "-f", str(installation / "coolify-compose.yaml")]
            missing = dict(os.environ)
            missing.pop("PICO_INSTALLATION_DIR", None)
            rejected = subprocess.run(variant + ["config", "--quiet"], env=missing, capture_output=True, text=True)
            assert rejected.returncode != 0 and "required" in rejected.stderr
            model = json.loads(command(variant + ["config", "--format", "json"], env=environment))["services"]["pico"]
            local = json.loads(command(compose + ["config", "--format", "json"]))["services"]["pico"]
            assert not model.get("ports") and model["expose"] == ["8080"]
            assert Path(model["build"]["context"]).resolve() == (installation / "context").resolve()
            for name in ("user", "read_only", "cap_drop", "security_opt", "tmpfs", "mem_limit", "pids_limit", "logging"):
                assert model[name] == local[name], name
            assert model["build"]["args"] == local["build"]["args"]
            assert len(model["volumes"]) == 4
            for mount in model["volumes"]:
                name = Path(mount["target"]).name
                assert name in prepare.DATA_DIRS and mount["read_only"] is True
                assert Path(mount["source"]).resolve() == (data / name).resolve()
                assert mount.get("bind", {}).get("create_host_path", False) is False
            # A temporary loopback-only test override is never part of the panel recipe.
            override = stage / "coolify-local-test.yaml"
            override.write_text('services:\n  pico:\n    ports:\n      - "127.0.0.1::8080"\n', encoding="utf-8")
            local_variant = variant + ["-f", str(override)]
            try:
                subprocess.run(local_variant + ["up", "--build", "--detach", "--wait", "--wait-timeout", "90"],
                               env=environment, check=True)
                inspected, _ = policy(local_variant, environment)
                address = command(local_variant + ["port", "pico", "8080"], env=environment)
                address_host, address_port = address.rsplit(":", 1)
                assert address_host == "127.0.0.1"
                request("/", 200, "Persistent owner edit", int(address_port), "coolify-local-contract")
                request("/content/index.md", 403, selected_port=int(address_port), phase="coolify-local-contract")
                request("/compose-missing-page-9e8c", 404, selected_port=int(address_port), phase="coolify-local-contract")
                assert prepare.archive_tools.tree(data) == edited_data
                return {"status": "passed on local Docker, not a Coolify panel",
                        "missing_installation_directory_rejected": True,
                        "definition_has_no_host_ports": True, "internal_port": 8080,
                        "four_absolute_read_only_binds": True, "same_security_policy": True,
                        "image_id": inspected["Image"], "temporary_loopback_override_only": True}
            finally:
                subprocess.run(local_variant + ["logs", "--no-color", "--tail", "20"], env=environment, check=False)
                subprocess.run(local_variant + ["down", "--remove-orphans"], env=environment, check=False)

        def artifact_upgrade_rollback():
            previous = Path(args.previous_archive).resolve()
            previous_sha = hashlib.sha256(previous.read_bytes()).hexdigest()
            assert previous_sha != sha, "Upgrade fixture needs two distinct reviewed artifacts"
            installations = {}
            for name, source, source_sha in (("previous", previous, previous_sha), ("current", archive, sha)):
                directory = stage / ("upgrade-" + name)
                subprocess.run([sys.executable, str(ROOT / "deploy/compose/prepare.py"), "--archive", str(source),
                                "--artifact-sha256", source_sha, "--base-url", f"http://127.0.0.1:{port}/",
                                "--port", str(port), "--output", str(directory)], check=True)
                metadata = json.loads((directory / "installation.json").read_text(encoding="utf-8"))
                assert metadata["profile"] == "native", "Artifact upgrade fixture accepts native ZIPs only"
                installations[name] = {"directory": directory, "metadata": metadata,
                                       "compose": ["docker", "compose", "--project-directory", str(directory),
                                                   "-p", project + "-upgrade-" + name, "-f", str(directory / "compose.yaml")]}
            old = installations["previous"]
            new = installations["current"]
            assert old["metadata"]["candidate_source_commit"] != new["metadata"]["candidate_source_commit"]
            old_data = old["directory"] / "data"
            with (old_data / "content/index.md").open("a", encoding="utf-8", newline="\n") as page:
                page.write("\n\nOwner edit before artifact upgrade — café.\n")
            (old_data / "content/upgrade-note.md").write_text(
                "---\nTitle: Owner upgrade note\nDescription: Persistent owner page\n---\n\n# Owner upgrade note\n\nRetained across artifact switch.\n",
                encoding="utf-8", newline="\n")
            (old_data / "assets/upgrade-note.txt").write_text("Owner asset retained.\n", encoding="utf-8")
            with (old_data / "config/config.yml").open("a", encoding="utf-8", newline="\n") as config:
                config.write("\ninstallation_probe: retained\n")
            with (old_data / "themes/default/index.twig").open("a", encoding="utf-8", newline="\n") as theme:
                theme.write("\n{# Owner-maintained theme retained by the upgrade backup #}\n")
            expected_data = prepare.archive_tools.tree(old_data)
            backup = stage / "artifact-upgrade-backup"
            contexts = {name: prepare.archive_tools.tree(item["directory"] / "context")
                        for name, item in installations.items()}

            def pages(phase):
                body = request("/", 200, "Owner edit before artifact upgrade", phase=phase)
                assert f"http://127.0.0.1:{port}/" in body
                assert f"http://127.0.0.1:{port}/upgrade-note" in body and "Owner upgrade note" in body
                body = request("/upgrade-note", 200, "Retained across artifact switch", phase=phase)
                assert f"http://127.0.0.1:{port}/" in body
                body = request("/?upgrade-note", 200, "Retained across artifact switch", phase=phase)
                assert f"http://127.0.0.1:{port}/upgrade-note" in body
                request("/assets/upgrade-note.txt", 200, "Owner asset retained", phase=phase)
                request("/config/config.yml", 403, phase=phase)
                request("/content/upgrade-note.md", 403, phase=phase)
                request("/compose-upgrade-missing", 404, phase=phase)

            def no_php_errors(selected):
                logs = command(selected + ["logs", "--no-color"])
                assert not any(marker in logs for marker in ("PHP Fatal error:", "PHP Warning:", "PHP Deprecated:")), logs

            def restore(source, target, directory):
                assert target.resolve().parent == directory.resolve() and directory.parent == stage
                shutil.rmtree(target)  # Only fresh upgrade fixture data in this temporary directory.
                shutil.copytree(source, target)
                assert prepare.archive_tools.tree(target) == expected_data

            try:
                subprocess.run(old["compose"] + ["up", "--build", "--detach", "--wait", "--wait-timeout", "90"], check=True)
                old_container, _ = policy(old["compose"])
                pages("previous-artifact")
                no_php_errors(old["compose"])
                assert prepare.archive_tools.tree(old_data) == expected_data
                subprocess.run(old["compose"] + ["down", "--remove-orphans"], check=True)
                shutil.copytree(old_data, backup)
                assert prepare.archive_tools.tree(backup) == expected_data
                restore(backup, new["directory"] / "data", new["directory"])
                subprocess.run(new["compose"] + ["up", "--build", "--detach", "--wait", "--wait-timeout", "90"], check=True)
                new_container, _ = policy(new["compose"])
                assert new_container["Image"] != old_container["Image"], "The artifact image did not change"
                pages("current-artifact-with-owner-backup")
                no_php_errors(new["compose"])
                assert prepare.archive_tools.tree(new["directory"] / "data") == expected_data
                subprocess.run(new["compose"] + ["down", "--remove-orphans"], check=True)
                restore(backup, old_data, old["directory"])
                # Reuse the previous built image, not a rebuild of today's source.
                subprocess.run(old["compose"] + ["up", "--detach", "--wait", "--wait-timeout", "90"], check=True)
                rolled_back, _ = policy(old["compose"])
                assert rolled_back["Image"] == old_container["Image"]
                pages("rolled-back-previous-image-and-backup")
                no_php_errors(old["compose"])
                assert prepare.archive_tools.tree(old_data) == expected_data
                for name, item in installations.items():
                    assert prepare.archive_tools.tree(item["directory"] / "context") == contexts[name]
                identities = {}
                for name, item, container in (("previous", old, old_container), ("current", new, new_container)):
                    image = json.loads(command(["docker", "image", "inspect", container["Image"]]))[0]
                    labels = image["Config"]["Labels"]
                    assert labels["org.opencontainers.image.revision"] == item["metadata"]["candidate_source_commit"]
                    assert labels["io.github.komete4.pico.artifact-sha256"] == item["metadata"]["candidate_archive_sha256"]
                    identities[name] = {"source_commit": item["metadata"]["candidate_source_commit"],
                                        "archive_sha256": item["metadata"]["candidate_archive_sha256"], "image_id": image["Id"]}
                return {"status": "passed on local Docker with two distinct native artifacts",
                        "scope": "same-family compatibility fixture, not a production upgrade",
                        "artifacts": identities, "image_changed": True, "rollback_used_exact_previous_image": True,
                        "four_owner_data_directories_hashes_preserved": True,
                        "backup_data_files_sha256": expected_data, "configured_base_url": f"http://127.0.0.1:{port}/",
                        "http_content_assets_private_and_missing_checked_each_phase": True}
            finally:
                for item in installations.values():
                    subprocess.run(item["compose"] + ["logs", "--no-color", "--tail", "20"], check=False)
                    subprocess.run(item["compose"] + ["down", "--remove-orphans"], check=False)

        try:
            # This is the documented first start: no preceding docker build/load.
            subprocess.run(compose + ["up", "--build", "--detach", "--wait", "--wait-timeout", "90"], check=True)
            initial_container, runtime = policy()
            request("/", 200)
            for path in ("/content/index.md", "/config/config.yml", "/vendor/autoload.php", "/lib/Pico.php",
                         "/composer.json", "/composer.lock", "/.env", "/.git/config", "/.htaccess",
                         "/themes/default/index.twig", "/plugins/probe.php", "/assets/probe.php"):
                request(path, 403)
            for path in ("/compose-missing-page-9e8c", "/content%2findex.md", "/provenance.json", "/installation.json"):
                request(path, 404)
            # The normal host owner edits Markdown without entering the container.
            home = data / "content/index.md"
            with home.open("a", encoding="utf-8", newline="\n") as page:
                page.write("\n\nPersistent owner edit — UTF-8 café.\n")
            assert home.stat().st_uid == owner_uid
            request("/", 200, "Persistent owner edit")
            edited_data = prepare.archive_tools.tree(data)
            backup = stage / "owner-backup"
            shutil.copytree(data, backup)
            subprocess.run(compose + ["up", "--detach", "--force-recreate", "--wait", "--wait-timeout", "90"], check=True)
            recreated, _ = policy()
            assert recreated["Id"] != initial_container["Id"]
            request("/", 200, "Persistent owner edit")
            assert prepare.archive_tools.tree(data) == edited_data
            # Rehearse a stop/restore/start with all four data directories, not one page.
            subprocess.run(compose + ["down", "--remove-orphans"], check=True)
            home.write_text(home.read_text(encoding="utf-8") + "\nTemporary change before restore.\n", encoding="utf-8")
            (data / "assets/remove-after-restore.txt").write_text("temporary", encoding="utf-8")
            assert prepare.archive_tools.tree(data) != edited_data
            assert data.resolve().parent == installation.resolve() and installation.resolve().is_relative_to(stage.resolve())
            shutil.rmtree(data)  # Only the freshly prepared test fixture, never an existing owner site.
            shutil.copytree(backup, data)
            subprocess.run(compose + ["up", "--detach", "--wait", "--wait-timeout", "90"], check=True)
            final_container, _ = policy()
            body = request("/", 200, "Persistent owner edit")
            assert "Temporary change before restore" not in body
            request("/assets/remove-after-restore.txt", 404)
            assert prepare.archive_tools.tree(data) == edited_data
            assert prepare.archive_tools.tree(installation / "context") == original_engine
            assert edited_data != original_data
            logs = command(compose + ["logs", "--no-color"])
            assert not any(marker in logs for marker in ("PHP Fatal error:", "PHP Warning:", "PHP Deprecated:")), logs
            image = json.loads(command(["docker", "image", "inspect", final_container["Image"]]))[0]
            provenance = json.loads((installation / "installation.json").read_text(encoding="utf-8"))
            assert image["Config"]["Labels"]["org.opencontainers.image.revision"] == provenance["candidate_source_commit"]
            assert image["Config"]["Labels"]["io.github.komete4.pico.artifact-sha256"] == sha
            coolify_evidence = coolify_contract()
            subprocess.run(compose + ["down", "--remove-orphans"], check=True)
            upgrade_evidence = artifact_upgrade_rollback() if args.previous_archive else {"status": "not requested"}
            evidence = {"status": "passed on disposable local Docker; no registry push or remote host",
                        "profile": provenance["profile"], "source_commit": provenance["candidate_source_commit"],
                        "archive_sha256": sha, "release_kit_sha256": kit_sha, "base_image": provenance["base_image"],
                        "image_id": image["Id"], "image_platform": image["Os"] + "/" + image["Architecture"],
                        "image_bytes": image["Size"], "runtime": runtime, "requests": requests,
                        "first_start": "docker compose up --build --detach --wait",
                        "owner_edit_visible": True, "force_recreate_preserved_data": True,
                        "all_data_backup_restore_hashes_equal": True, "engine_unchanged": True,
                        "read_only_root_and_four_binds": True,
                        "coolify_local_contract": coolify_evidence,
                        "artifact_upgrade_rollback": upgrade_evidence,
                        "original_data_tree_sha256": prepare.archive_tools.digest(json.dumps(original_data, sort_keys=True).encode()),
                        "restored_data_tree_sha256": prepare.archive_tools.digest(json.dumps(edited_data, sort_keys=True).encode())}
            output = Path(args.output)
            output.parent.mkdir(parents=True, exist_ok=True)
            prepare.archive_tools.write_json(output, evidence)
            print(json.dumps(evidence, indent=2))
        finally:
            subprocess.run(compose + ["logs", "--no-color", "--tail", "40"], check=False)
            subprocess.run(compose + ["down", "--remove-orphans"], check=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True)
    parser.add_argument("--kit", help="Test the exact assembled release ZIP instead of regenerating its installation")
    parser.add_argument("--previous-archive", help="Distinct clean native ZIP for the artifact upgrade/rollback fixture")
    parser.add_argument("--output", default="artifacts/compose-smoke.json")
    smoke(parser.parse_args())
