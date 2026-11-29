#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root="$PWD"
mkdir -p .build
tmp="$(mktemp -d "$PWD/.build/legacy.XXXXXX")"
cleanup() {
    # Resolve and constrain this generated directory before recursive removal.
    case "$(cd "$tmp" && pwd -P)" in
        "$(cd "$root/.build" && pwd -P)"/legacy.*) rm -rf -- "$tmp" ;;
        *) echo "Refusing cleanup outside workspace .build" >&2; return 1 ;;
    esac
}
trap cleanup EXIT
composer_run() {
    if [ -n "${COMPOSER_PHAR:-}" ]; then php "$COMPOSER_PHAR" "$@"; else composer "$@"; fi
}

# Read-only clones, pinned independently from moving upstream branches.
git clone --quiet --branch pico-3.0 https://github.com/picocms/pico-theme.git "$tmp/pico-theme"
git -C "$tmp/pico-theme" checkout --quiet --detach fbee9f7eb7400d2e04428ae38c24027d094e1e80
git clone --quiet --branch pico-3.0 https://github.com/picocms/pico-deprecated.git "$tmp/pico-deprecated"
git -C "$tmp/pico-deprecated" checkout --quiet --detach 0edf3854590adb264635b61aa758968351a9e273

# Only the actual core library is mirrored, avoiding vendor and local tools.
mkdir -p "$tmp/core" "$tmp/project/config"
cp composer.json LICENSE.md "$tmp/core/"
cp -R lib "$tmp/core/lib"
cp -R tests/fixtures/site/content "$tmp/project/content"
cp tests/fixtures/site/config/config.yml "$tmp/project/config/config.yml"
cat > "$tmp/project/composer.json" <<'JSON'
{
    "name": "komete4/pico-legacy-test",
    "type": "project",
    "license": "MIT",
    "repositories": [
        {"type":"path","url":"../core","options":{"symlink":false,"versions":{"picocms/pico":"3.0.x-dev"}}},
        {"type":"path","url":"../pico-theme","options":{"symlink":false,"versions":{"picocms/pico-theme":"3.0.x-dev"}}},
        {"type":"path","url":"../pico-deprecated","options":{"symlink":false,"versions":{"picocms/pico-deprecated":"3.0.x-dev"}}}
    ],
    "require": {
        "picocms/pico": "3.0.x-dev",
        "picocms/pico-theme": "3.0.x-dev",
        "picocms/pico-deprecated": "3.0.x-dev",
        "picocms/composer-installer": "2.0.1"
    },
    "minimum-stability": "dev",
    "prefer-stable": true,
    "config": {"allow-plugins":{"picocms/composer-installer":true}}
}
JSON
# Installer's post-autoload-dump hook creates vendor/pico-plugin.php. This
# isolated profile intentionally exercises that hook, unlike the minimal build.
composer_run --working-dir="$tmp/project" install --no-interaction --prefer-dist --no-progress
composer_run --working-dir="$tmp/project" check-platform-reqs
composer_run --working-dir="$tmp/project" audit --locked
php tests/legacy-profile.php "$tmp/project" ''
php tests/legacy-profile.php "$tmp/project" 'sub/page'
php tests/legacy-profile.php "$tmp/project" 'missing'
