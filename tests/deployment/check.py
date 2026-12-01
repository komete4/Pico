"""Real requests against an installed, read-only Pico distribution."""
import http.client
import sys
import urllib.robotparser

port = int(sys.argv[1])
checks = 0


def request(path, expected, needle=None, headers=None, content_type=None):
    global checks
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    connection.request("GET", path, headers=headers or {})
    response = connection.getresponse()
    body = response.read().decode("utf-8", errors="replace")
    connection.close()
    assert response.status in expected, (port, path, response.status, expected, body[:500])
    if content_type:
        assert response.headers.get('Content-Type', '').split(';', 1)[0].strip().lower() == content_type, (port, path, response.headers)
    if needle:
        assert needle in body, (port, path, "missing rendered marker", body[:500])
    assert "PICO_PRIVATE_SENTINEL" not in body, (port, path, "private file disclosed")
    for error in ("Stack trace:", "Fatal error:", "Uncaught ", "<?php"):
        assert error not in body, (port, path, "source or debug disclosure", error)
    checks += 1
    print(f"PASS :{port}{path} HTTP {response.status}")
    return body


def crawler_documents():
    robots = request("/robots.txt", {200}, "User-agent: *", content_type="text/plain")
    policy = urllib.robotparser.RobotFileParser()
    policy.parse(robots.splitlines())
    assert policy.can_fetch("Googlebot", "https://publish.example.test/?sub/page")
    request("/llms.txt", {404})
    request("/sitemap.xml", {404})


if len(sys.argv) > 2 and sys.argv[2] == "error":
    request("/", {500})
    print(f"PASS no public error details on port {port}")
    sys.exit(0)

if len(sys.argv) > 2 and sys.argv[2] == "query":
    request("/", {200}, "PICO_DEPLOYMENT_HOME")
    request("/?sub/page", {200}, "PICO_DEPLOYMENT_PAGE")
    request("/?missing", {404}, "PICO_DEPLOYMENT_404")
    crawler_documents()
    request("/config/config.yml", {403})
    request("/content/index.md", {403})
    print(f"{checks} query-mode deployment checks passed on port {port}")
    sys.exit(0)


request("/", {200}, "PICO_DEPLOYMENT_HOME")
request("/sub/page", {200}, "PICO_DEPLOYMENT_PAGE")
request("/?sub/page", {200}, "PICO_DEPLOYMENT_PAGE")
request("/missing", {404}, "PICO_DEPLOYMENT_404")
request("/404", {404}, "PICO_DEPLOYMENT_404")
request("/_secret", {404}, "PICO_DEPLOYMENT_404")
request("/assets/probe.txt", {200}, "PICO_PUBLIC_ASSET")
request("/themes/default/probe.css", {200}, "PICO_PUBLIC_ASSET")
request("/plugins/DeploymentProbe/probe.css", {200}, "PICO_PUBLIC_ASSET")
crawler_documents()

for path in (
    "/config/config.yml", "/content/index.md", "/content/_secret.md",
    "/content-sample/index.md", "/vendor/autoload.php", "/lib/Pico.php",
    "/composer.json", "/composer.lock", "/.env", "/.git/config",
    "/themes/default/index.twig", "/themes/default/pico-theme.yml",
    "/themes/default/probe.php", "/themes/default/probe.PHP",
    "/plugins/DeploymentProbe/probe.php", "/plugins/DeploymentProbe/probe.php/extra", "/plugins/DeploymentProbe/index.php",
    "/assets/probe.php", "/index.php.dist", "/tests/probe.txt",
    "/content%2findex.md", "/config//config.yml", "/CONTENT/index.md",
    "/assets/../config/config.yml", "/assets/%2e%2e/config/config.yml",
):
    request(path, {400, 403, 404})

body = request("/", {200}, "PICO_DEPLOYMENT_HOME", {
    "Host": "attacker.invalid",
    "X-Forwarded-Host": "attacker.invalid",
    "X-Forwarded-Proto": "http",
    "X-Forwarded-Port": "12345",
})
assert "attacker.invalid" not in body
assert "https://publish.example.test/" in body, "explicit public base_url missing"
print(f"{checks} deployment checks passed on port {port}")
