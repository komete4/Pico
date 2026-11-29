#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
mode="${1:-candidate}"
case "$mode" in
    candidate) direct_404=404 ;;
    baseline) direct_404=200 ;;
    *) echo "Unknown mode: $mode" >&2; exit 2 ;;
esac
port=8765
base="http://127.0.0.1:$port"
pid=""
cleanup() {
    if [ -n "$pid" ]; then kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true; fi
    rm -rf "$tmp"
}
trap cleanup EXIT
PICO_SMOKE_BASE_URL="$base/" php -S "127.0.0.1:$port" -t tests/fixtures/site >"$tmp/server.log" 2>&1 &
pid=$!
ready=0
for _ in {1..30}; do
    if ! kill -0 "$pid" 2>/dev/null; then cat "$tmp/server.log"; exit 1; fi
    if curl --silent --output /dev/null --max-time 2 "$base/"; then ready=1; break; fi
    sleep 0.2
done
if [ "$ready" -ne 1 ]; then cat "$tmp/server.log"; exit 1; fi

request() {
    local route="$1" expected="$2" needle="$3" status
    status="$(curl --silent --show-error --max-time 10 --output "$tmp/body" --write-out '%{http_code}' "$base/$route")"
    if [ "$status" != "$expected" ] || ! grep -Fq "$needle" "$tmp/body"; then
        echo "Unexpected result: /$route HTTP $status (expected $expected and $needle)" >&2
        cat "$tmp/body" "$tmp/server.log" >&2
        exit 1
    fi
    if grep -Fq 'Private draft' "$tmp/body"; then echo "Hidden draft leaked into fixture output" >&2; exit 1; fi
    echo "PASS /$route ($status)"
}

request "" 200 '<h1>Hola, Pico</h1>'
grep -Fq '<title>Home &amp; Café</title>' "$tmp/body"
grep -Fq 'Subpage' "$tmp/body"
request "?sub/page" 200 '<strong>Markdown</strong>'
request "?sub" 200 '<h1>Section index</h1>'
request "?missing" 404 '<h1>Root not found</h1>'
request "?sub/missing" 404 '<h1>Section not found</h1>'
request "?404" "$direct_404" '<h1>Root not found</h1>'
request "?sub/404" "$direct_404" '<h1>Section not found</h1>'
request "?_draft" 404 '<h1>Root not found</h1>'
echo "HTTP smoke checks passed"
