#!/usr/bin/env bash
# Install the published native Pico Compose kit without replacing owner files. MIT.
# Requires Linux, Bash, curl, unzip, sha256sum and a local Docker/Compose daemon.
set -euo pipefail

pico_parent=''
pico_stage=''
pico_lock=''
pico_lock_owned=0

pico_fail() {
    printf 'Pico: %s\n' "$*" >&2
    exit 1
}

pico_cleanup() {
    if [[ -n "$pico_stage" && -d "$pico_stage" && ! -L "$pico_stage" \
          && "$pico_stage" == "${pico_parent%/}/.pico-install."* ]]; then
        rm -rf -- "$pico_stage"
    fi
    if [[ "$pico_lock_owned" == 1 ]]; then
        rmdir -- "$pico_lock" 2>/dev/null || true
    fi
}

pico_main() {
    [[ $# == 0 ]] || pico_fail 'Run without arguments from the directory where you want ./pico.'
    [[ $(uname -s) == Linux ]] || pico_fail 'This experimental installer requires Linux.'
    local requirement
    for requirement in curl unzip sha256sum docker mkdir mktemp mv rm rmdir; do
        command -v "$requirement" >/dev/null 2>&1 || pico_fail "Missing requirement: $requirement. Install it separately, then retry."
    done

    # Both explicit overrides and the selected context must be local. No SSH/TCP
    # daemon: its bind sources would not be the Markdown directory printed here.
    [[ -z ${DOCKER_HOST:-} || ${DOCKER_HOST} == unix://* ]] || pico_fail 'Use a local unix:// Docker daemon; remote DOCKER_HOST is unsupported.'
    local docker_context docker_endpoint docker_os compose_help
    docker_context=$(docker context show) || pico_fail 'Cannot determine the Docker context.'
    docker_endpoint=$(docker context inspect "$docker_context" --format '{{.Endpoints.docker.Host}}') || pico_fail 'Cannot inspect the Docker context.'
    [[ "$docker_endpoint" == unix://* ]] || pico_fail 'Select a local unix:// Docker context before installing.'
    docker_os=$(docker info --format '{{.OSType}}') || pico_fail 'Docker must already run and be accessible to your account without sudo.'
    [[ "$docker_os" == linux ]] || pico_fail 'The local Docker daemon must run Linux containers.'
    docker compose version >/dev/null || pico_fail 'Docker Compose v2 is required; install it separately.'
    compose_help=$(docker compose up --help) || pico_fail 'Cannot inspect Docker Compose.'
    [[ "$compose_help" == *'--wait-timeout'* ]] || pico_fail 'Docker Compose must support up --wait and --wait-timeout.'

    local version='0.1.0-beta.1'
    local archive='pico-compose-native-0.1.0-beta.1.zip'
    local expected_sha='a361144a1f2f08efd085c9f8add39ac8c5e4ef085c2c93176389264edc18d78a'
    local release='https://github.com/komete4/Pico/releases/download/revival-v0.1.0-beta.1'
    local url='http://127.0.0.1:8132/'
    pico_parent=$(pwd -P)
    local target="${pico_parent%/}/pico"
    local path_sha project marker expected_marker expected_env
    path_sha=$(printf '%s' "$target" | sha256sum)
    project="pico-${path_sha:0:12}"
    marker="$target/.pico-native-install"
    expected_marker=$(printf 'version=%s\narchive_sha256=%s\nproject=%s\npath=%s\n' "$version" "$expected_sha" "$project" "$target")
    expected_env="COMPOSE_PROJECT_NAME=$project"

    pico_lock="${pico_parent%/}/.pico-install.lock"
    mkdir -- "$pico_lock" 2>/dev/null || pico_fail "Cannot acquire $pico_lock. Check directory permissions or another installer; do not remove a lock while it is running."
    pico_lock_owned=1
    trap pico_cleanup EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM

    if [[ -e "$target" || -L "$target" ]]; then
        [[ -d "$target" && ! -L "$target" && -f "$marker" && ! -L "$marker" ]] || pico_fail "$target is not a recognized installer directory; existing files were not changed. Use a fresh parent directory."
        [[ $(<"$marker") == "$expected_marker" ]] || pico_fail 'The existing installation has another version, project or path. Restore its original location or use a fresh parent directory; no existing files were changed.'
        [[ -f "$target/.env" && ! -L "$target/.env" && $(<"$target/.env") == "$expected_env" ]] || pico_fail 'The existing .env project identity differs. Restore it from backup; existing files were not changed.'
        printf 'Reusing Pico %s; existing content and configuration are retained.\n' "$version"
    else
        pico_stage=$(mktemp -d -- "${pico_parent%/}/.pico-install.XXXXXXXX") || pico_fail 'Cannot create a temporary installation directory.'
        printf 'Downloading and verifying Pico %s.\n' "$version"
        local checksum name extra published_sha='' matches=0 actual_sha
        curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
            --connect-timeout 10 --max-time 180 --retry 2 --output "$pico_stage/SHA256SUMS" \
            "$release/SHA256SUMS" || pico_fail 'Cannot download the published SHA256SUMS; nothing was installed.'
        while read -r checksum name extra; do
            if [[ "$name" == "$archive" ]]; then
                [[ -z "$extra" ]] || pico_fail 'Malformed package checksum entry.'
                published_sha="$checksum"
                matches=$((matches + 1))
            fi
        done < "$pico_stage/SHA256SUMS"
        [[ "$matches" == 1 && "$published_sha" == "$expected_sha" ]] || pico_fail 'Published package checksum differs from this pinned installer; nothing was extracted.'
        curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
            --connect-timeout 10 --max-time 180 --retry 2 --output "$pico_stage/$archive" \
            "$release/$archive" || pico_fail 'Cannot download the native kit; nothing was installed.'
        actual_sha=$(sha256sum < "$pico_stage/$archive")
        [[ ${actual_sha%% *} == "$expected_sha" ]] || pico_fail 'Package SHA-256 checksum mismatch; nothing was extracted.'

        # Extraction is only reached after both the published and pinned hashes
        # match. The existing kit supplies the engine, policy and four data binds.
        (umask 022; unzip -q "$pico_stage/$archive" -d "$pico_stage/unpacked") || pico_fail 'Cannot extract the verified native kit.'
        local prepared="$pico_stage/unpacked/pico-compose-native"
        [[ -d "$prepared" && ! -L "$prepared" && -f "$prepared/kit-manifest.json" \
           && -f "$prepared/compose.yaml" && -f "$prepared/context/Dockerfile" ]] || pico_fail 'The verified kit does not contain its expected installation tree.'
        [[ ! -e "$prepared/.env" && ! -L "$prepared/.env" && ! -e "$prepared/.pico-native-install" ]] || pico_fail 'The kit unexpectedly contains installer state.'
        printf '%s\n' "$expected_marker" > "$prepared/.pico-native-install"
        printf '%s\n' "$expected_env" > "$prepared/.env"
        # A concurrent creator must not turn mv into a copy inside an owner tree.
        [[ ! -e "$target" && ! -L "$target" ]] || pico_fail 'The destination appeared during preparation; it was not changed.'
        mv -T -n -- "$prepared" "$target"
        [[ ! -e "$prepared" && -d "$target" ]] || pico_fail 'The destination appeared during preparation; it was not changed.'
    fi

    local required
    for required in compose.yaml context/Dockerfile installation.json kit-manifest.json \
                    data/content/index.md data/config/config.yml; do
        [[ -f "$target/$required" && ! -L "$target/$required" ]] || pico_fail "Missing installation file: $required. Restore from backup; existing files were not replaced."
    done
    for required in content config assets themes; do
        [[ -d "$target/data/$required" ]] || pico_fail "Missing data/$required. Restore from backup; existing files were not replaced."
    done

    # An explicit path-derived identity keeps another installation's containers
    # safe, even if COMPOSE_FILE/COMPOSE_PROJECT_NAME are set in the environment.
    local -a compose=(docker compose --project-directory "$target" -f "$target/compose.yaml" -p "$project")
    if ! "${compose[@]}" up --build --detach --wait --wait-timeout 120; then
        printf 'Pico could not start. Files are retained in %s. Free port 8132 or inspect this project, then rerun the installer.\n' "$target" >&2
        printf 'Diagnostics: docker compose --project-directory %q -f %q -p %q logs --tail 50\n' "$target" "$target/compose.yaml" "$project" >&2
        exit 1
    fi
    local container state address http_status
    container=$("${compose[@]}" ps --quiet pico) || pico_fail 'Cannot identify this installation container; files are retained.'
    [[ -n "$container" && "$container" != *$'\n'* ]] || pico_fail 'Expected one container for this installation; files are retained.'
    state=$(docker inspect --format '{{.State.Running}} {{.State.Health.Status}}' "$container") || pico_fail 'Cannot inspect this installation health; files are retained.'
    [[ "$state" == 'true healthy' ]] || pico_fail 'This installation is not healthy; files are retained.'
    address=$("${compose[@]}" port pico 8080) || pico_fail 'Cannot verify this installation port; files are retained.'
    [[ "$address" == '127.0.0.1:8132' ]] || pico_fail 'The installation no longer publishes the expected loopback port 8132; files are retained.'
    http_status=$(curl --silent --show-error --noproxy '*' --connect-timeout 3 --max-time 10 \
        --output /dev/null --write-out '%{http_code}' "$url") || pico_fail 'Pico did not respond over loopback HTTP; files are retained.'
    [[ "$http_status" == 200 ]] || pico_fail "Pico returned HTTP $http_status; files are retained."

    printf '\nPico is ready: %s\nMarkdown directory: %s\nEdit: %s\n' "$url" "$target/data/content" "$target/data/content/index.md"
    printf 'Stop: docker compose --project-directory %q -f %q -p %q down\n' "$target" "$target/compose.yaml" "$project"
}

# Keep the call last so a truncated streamed download cannot start preparation.
pico_main "$@"
