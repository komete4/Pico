#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
baseline=da78ecc3177e9435191ff100a63aa298ad27c22d
git cat-file -e "$baseline^{commit}"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
# Use the same resolved dependencies and fixtures as the candidate, but exact upstream source.
git archive "$baseline" lib | tar -x -C "$tmp"
cp -a vendor tests "$tmp/"
cd "$tmp"
php tests/baseline-red.php
bash tests/http-smoke.sh baseline
echo 'REPRODUCED F04 root and nested error-file routes return HTTP 200 on upstream'
