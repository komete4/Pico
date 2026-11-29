#!/usr/bin/env python3
"""Build and smoke-test the prepared bundle on a LOCAL Docker daemon only. MIT."""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import subprocess
import tempfile
import urllib.parse
import uuid


def command(args, **kwargs):
    return subprocess.check_output(args, text=True, **kwargs).strip()


def smoke(args):
    context = Path(args.context).resolve()
    provenance = json.loads((context / "provenance.json").read_text(encoding="utf-8"))
    actual = {p.relative_to(context / "pico").as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in (context / "pico").rglob("*") if p.is_file()}
    assert actual == provenance["webroot_files_sha256"], "Prepared context changed"
    # Never let inherited CLI configuration send test actions to K4 or another host.
    assert not os.environ.get("DOCKER_HOST"), "Unset DOCKER_HOST; remote Docker is not permitted"
    endpoint = json.loads(command(["docker", "context", "inspect", "--format", "{{json .Endpoints.docker.Host}}"] ))
    assert endpoint.startswith(("unix://", "npipe://")), ("Remote Docker context refused", endpoint)
    project = "pico-k4-smoke-" + uuid.uuid4().hex[:10]
    requests = []
    with tempfile.TemporaryDirectory(prefix="pico-k4-smoke-") as temporary:
        override = Path(temporary) / "local-test.yaml"
        override.write_text('services:\n  pico:\n    ports:\n      - "127.0.0.1::8080"\n', encoding="utf-8")
        compose = ["docker", "compose", "--project-directory", str(context), "-p", project,
                   "-f", str(context / "compose.yaml"), "-f", str(override)]
        subprocess.run(compose + ["config", "--quiet"], check=True)
        try:
            build = json.loads((context / "build-command.json").read_text(encoding="utf-8"))
            assert build[:2] == ["docker", "build"] and build[-1] == "."
            subprocess.run(build, cwd=context, check=True)
            subprocess.run(compose + ["up", "--detach", "--wait", "--wait-timeout", "90"], check=True)
            container = command(compose + ["ps", "-q", "pico"])
            inspected = json.loads(command(["docker", "inspect", container]))[0]
            assert inspected["HostConfig"]["ReadonlyRootfs"] is True
            assert inspected["Config"]["User"] == "33:33"
            assert "ALL" in inspected["HostConfig"]["CapDrop"]
            assert any(x.startswith("no-new-privileges") for x in inspected["HostConfig"]["SecurityOpt"])
            assert inspected["State"]["Health"]["Status"] == "healthy"
            address = command(compose + ["port", "pico", "8080"])
            host, port = address.rsplit(":", 1)
            assert host == "127.0.0.1"

            def request(path, expected, forged=False):
                connection = http.client.HTTPConnection(host, int(port), timeout=10)
                headers = {"Host": "pico.gks.es"}
                if forged:
                    headers = {"Host": "attacker.invalid", "X-Forwarded-Host": "attacker.invalid",
                               "X-Forwarded-Proto": "http", "X-Forwarded-Port": "12345"}
                connection.request("GET", path, headers=headers)
                response = connection.getresponse()
                body = response.read().decode("utf-8", errors="replace")
                connection.close()
                assert response.status == expected, (path, response.status, expected, body[:500])
                assert not any(word in body for word in ("Fatal error:", "Warning:", "Deprecated:", "Stack trace:", "<?php")), path
                assert response.getheader("X-Powered-By") is None
                if expected == 200 and not path.endswith(".css"):
                    assert "https://pico.gks.es/" in body and "<html" in body
                if forged:
                    assert "attacker.invalid" not in body
                requests.append({"path": path, "status": response.status, "forged_headers": forged})
                print(f"PASS K4 local container {path} HTTP {response.status}")

            request("/", 200)
            for page in sorted((context / "pico/content").rglob("*.md")):
                relative = page.relative_to(context / "pico/content")
                identifier = relative.with_suffix("").as_posix()
                hidden = any(part.startswith("_") for part in relative.parts)
                expected = 404 if hidden or page.stem == "404" else 200
                request("/" + urllib.parse.quote(identifier, safe="/"), expected)
                if expected == 200:
                    request("/?" + urllib.parse.quote(identifier, safe="/"), expected)
            request("/not-a-real-page-k4-smoke", 404)
            request("/themes/default/style.css", 200)
            for path in ("/content/index.md", "/config/config.yml", "/vendor/autoload.php", "/lib/Pico.php",
                         "/composer.json", "/composer.lock", "/.env", "/.git/config", "/.htaccess",
                         "/themes/lab/index.twig", "/themes/lab/pico-theme.yml", "/plugins/probe.php",
                         "/assets/probe.php", "/index.php/dist", "/content%2findex.md"):
                # Apache rejects encoded slashes before .htaccess with 404.
                request(path, 404 if "%2f" in path else 403)
            request("/provenance.json", 404)
            request("/", 200, forged=True)
            runtime_php = r'''$paths = ['lib/Pico.php', 'vendor/autoload.php', 'content/index.md', 'config/config.yml', 'themes/lab/index.twig'];
foreach ($paths as $path) { if (!is_readable($path) || is_writable($path)) { throw new RuntimeException($path); } }
echo json_encode(['php' => PHP_VERSION, 'dom' => extension_loaded('dom'), 'mbstring' => extension_loaded('mbstring'),
'packages' => count(json_decode(file_get_contents('composer.lock'), true)['packages'])]);'''
            runtime = json.loads(command(compose + ["exec", "-T", "pico", "php", "-r", runtime_php]))
            assert runtime == {"php": "8.4.28", "dom": True, "mbstring": True, "packages": 7}
            assert command(compose + ["exec", "-T", "pico", "id", "-u"]) == "33"
            image = json.loads(command(["docker", "image", "inspect", inspected["Image"]]))[0]
            logs = command(compose + ["logs", "--no-color"])
            assert not any(marker in logs for marker in ("PHP Fatal error:", "PHP Warning:", "PHP Deprecated:")), logs
            evidence = {"status": "passed on isolated local Docker; no K4 connection/deployment",
                        "candidate_source_commit": provenance["candidate_source_commit"],
                        "candidate_source_dirty": provenance["candidate_source_dirty"],
                        "demo_source_commit": provenance["demo_source_commit"],
                        "demo_source_dirty": provenance["demo_source_dirty"],
                        "candidate_archive_sha256": provenance["candidate_archive_sha256"],
                        "demo_tree_sha256": provenance["demo_tree_sha256"], "base_image": provenance["base_image"],
                        "image_id": inspected["Image"], "image_bytes": image["Size"],
                        "image_platform": image["Os"] + "/" + image["Architecture"],
                        "runtime": runtime, "requests": requests,
                        "read_only": True, "user": "33:33", "healthy": True,
                        "docker_stats": command(["docker", "stats", "--no-stream", "--format", "{{json .}}", container])}
            if args.image_archive:
                image_archive = Path(args.image_archive).resolve()
                image_archive.parent.mkdir(parents=True, exist_ok=True)
                subprocess.run(["docker", "image", "save", "--output", str(image_archive), image["RepoTags"][0]], check=True)
                evidence["image_archive"] = image_archive.name
                evidence["image_archive_sha256"] = hashlib.sha256(image_archive.read_bytes()).hexdigest()
            output = Path(args.output)
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8", newline="\n")
            print(f"PASS {len(requests)} HTTP checks, readonly worker, pinned PHP, seven libraries; evidence {output}")
        finally:
            subprocess.run(compose + ["down", "--remove-orphans"], check=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", default="artifacts/k4-lab/context")
    parser.add_argument("--output", default="artifacts/k4-lab-smoke.json")
    parser.add_argument("--image-archive", help="Optional local Docker image export; never pushes to a registry")
    smoke(parser.parse_args())
