# K4 LAB / Coolify deployment proposal

Status, 2026-11-30: preparation and review only. Coolify is the confirmed deployment platform; `pico.gks.es` is the preferred proposed domain. No connection to K4 LAB, DNS query/change, Coolify resource change, image push or deployment has been made by this work. The selected server, architecture, project/environment, resource identity and transfer/build location remain unverified.

## Reviewed shape

One container runs PHP 8.4.28 and Apache from the [official PHP image](https://hub.docker.com/_/php), pinned to the multi-platform OCI index:

```text
php:8.4.28-apache-bookworm@sha256:4920870fe522bc33b79781364545992d5a2c7f2a80ae06ff3ac657c486f2b8fb
```

The public Docker registry response was checked against its own `Docker-Content-Digest` header and a computed SHA256; [`base-image.json`](../../deploy/k4-lab/base-image.json) records the available architectures. Recheck with `python deploy/k4-lab/verify-base-image.py`. An index pin can select the target's supported architecture; it does not establish K4's architecture. [Docker documents pinning digests](https://docs.docker.com/build/building/best-practices/#pin-base-image-versions).

The Dockerfile copies the reviewed Pico distribution and the independently editable `demo-site/` files. It runs no Composer install, OS package manager, database, second web server or additional service. It asserts native DOM and mbstring support already present in this official image. The seven locked Composer libraries and all runtime/license bytes remain unchanged. The container image includes the operating system, Apache and PHP; its size is measured separately from Pico's distribution size.

The prepared site has explicit `base_url: https://pico.gks.es/`, URL rewriting enabled, the native API 4 `lab` theme and no debug or writable Twig cache. Its Spanish theme reuses the candidate's `themes/default/style.css`; preparation preserves that default theme, replaces sample content/configuration and overlays `themes/lab`. Code, dependencies, configuration and content are root-owned, readable but not writable by UID/GID 33. Compose also makes the root filesystem read-only and drops all capabilities. Apache listens on unprivileged internal port 8080. Only small tmpfs paths for `/tmp` and Apache PID/lock files are writable; they contain no publication data. Logs go to stdout/stderr outside HTTP. There are no host port mappings, host bind mounts, persistent volumes or prescribed external network names.

Coolify's existing proxy should terminate TLS and route this one service. No new proxy configuration or shared-proxy restart is proposed. In Coolify's domain setting, `https://pico.gks.es:8080` selects internal port 8080; visitors and Pico's canonical URL still use `https://pico.gks.es/`. This follows [Coolify's Compose domain/port convention](https://coolify.io/docs/applications/builds/docker-compose). Actual DNS, certificate readiness, proxy type and resource network connection must be inspected only after authorization.

## Local preparation and verification

The generator requires the SHA256 of the exact candidate ZIP/tar and checks every candidate file against its original build manifest. It rejects dirty candidates and uncommitted demo files by default. The demo must live inside this repository: clean inputs are read from versioned HEAD blobs, while ignored files never enter the overlay. Symlinks, junctions and submodules are rejected. Explicit `--allow-dirty` development mode can include tracked changes and non-ignored untracked files; it records `demo_source_dirty: true` and is not an approval-ready input. The demo's source commit/status are recorded separately from the candidate's source commit/status.

Preparation verifies the public URL and theme through the real YAML library, checks all seven libraries, then hashes the final web root. The original candidate manifest is retained outside HTTP; `provenance.json` describes the site overlay and `review.json` binds the complete context archive. Text in the demo overlay is normalized from CRLF to LF for portable inputs. No generated output is automatically published. `tests/k4-lab-inputs.py` checks these boundaries in an isolated fixture Git repository: an ignored `assets/Thumbs.db` sentinel leaves the entire archive byte-identical, an edited demo is rejected without output, development mode marks its source dirty and tracked symlink modes are blocked.

```sh
python deploy/k4-lab/prepare.py --archive dist/pico-revival-candidate.zip --artifact-sha256 REVIEWED_ARCHIVE_SHA256 --demo demo-site --php php --output artifacts/k4-lab
python tests/k4-lab.py --context artifacts/k4-lab/context --output artifacts/k4-lab-smoke.json
```

The test refuses remote Docker contexts and `DOCKER_HOST`. On a local disposable Docker runner it executes the exact generated `build-command.json`, starts the prepared Compose definition with only a temporary loopback port for testing, exercises rendered demo pages/query links/404s/assets/private paths/forged forwarding headers, and verifies health, worker identity, read-only files and all seven libraries. It records the image ID, image architecture, image size and a container memory snapshot. It neither pushes an image nor contacts K4. An optional `--image-archive artifacts/pico-k4-lab-image.tar` exports the tested image locally and records its SHA256; exporting is not required for CI review.

Docker is unavailable on the current Windows workstation. The dedicated [CI job at clean `0393634`](https://github.com/komete4/Pico/actions/runs/46322393478) built and ran the image on a disposable local linux/amd64 daemon: 29 HTTP checks, health, read-only UID 33 and all seven libraries passed. Its [evidence](metrics/mission003/k4-container.json) records a 514,543,307-byte image (PHP/Apache/Debian included) and a single 23.39 MiB post-smoke memory snapshot, not a load maximum. The Windows/Linux context tar.gz is byte-identical for that commit. Use the selected final source's own CI evidence and frozen `review.json` for approval, not an earlier development context. No K4 execution is implied.

## Coolify handoff after future authorization

The prepared Compose definition is runtime-only, with a unique local image tag derived from source/artifact/demo hashes and `pull_policy: never`. The verified image must be present on the **same Docker host used by the selected Coolify destination**. Loading an amd64 export onto an unverified ARM destination is not an accepted handoff.

This avoids pretending that a Git checkout contains the generated `pico/` artifact. Coolify's [Dockerfile without Git has no repository build context](https://coolify.io/docs/applications/builds/dockerfile), so pasting this Dockerfile alone cannot supply its `COPY` inputs. The intended handoff is a new isolated **Docker Compose Empty** resource, using the prepared runtime Compose after the exact image has been built from the verified context or loaded from a verified matching-architecture export. Coolify supports this resource type without Git automation. The image/local tag must be checked against the recorded image ID and file hashes before starting the resource.

Using a preloaded local image with Compose Empty is an **inference from the documented Compose resource and image policy**, not a tested Coolify deployment: the [primary Compose specification](https://github.com/compose-spec/compose-spec/blob/main/container_spec.md#pull_policy) defines `never` as using the platform's cached image and failing if it is absent. Coolify's [current service starter](https://github.com/coollabsio/coolify/blob/f55221789d0f39a1157de2e4728b5538cb916d33/app/Actions/Service/StartService.php) invokes a separate pull only when its pull-latest option is requested. **Do not use Pull latest for this local-image profile.** After future authorization, verify the installed Coolify/Compose versions and rendered definition preserve `pull_policy: never` before relying on this handoff.

The following are proposed actions only; none has been executed on K4:

1. Inspect the authorized Coolify destination, its Docker architecture and its existing resource/domain inventory. Select a new isolated resource; confirm `pico.gks.es` will not replace an existing application. Record the actual project/environment and destination identifiers. Do not guess a host, network or filesystem path.
2. Preserve the reviewed source commit, candidate archive, demo files, context archive and their SHA256 values. Retain any previous approved Pico image/Compose configuration as a rollback target. The first installation has no existing Pico state assumed by this plan.
3. Transfer the verified context or optional image export to the approved destination/location. If building there, run the exact `build-command.json` from that context and record the resulting image ID; if importing an export, verify its SHA256 and load it into that same Docker daemon. Recheck the image's source/artifact/demo labels and smoke behavior. A build on another architecture needs runtime acceptance for that architecture.
4. Create only the approved new Coolify Compose resource, review its rendered definition and preserve `read_only`, UID 33, capability restrictions, tmpfs paths and image identity. Keep automatic deployments disabled. Configure the existing proxy's domain mapping for service `pico`, internal port 8080, and let Coolify manage TLS. Any DNS work, resource creation, upload, image load/build or deployment requires the future authorization; it is not implied by preparation.
5. Deploy only after that authorization. Verify health, the public HTTPS domain, the demo's publishing flow, content/navigation/dates, CSS, 404 responses, denied source/config paths and application logs. If Coolify rewrites away the tested runtime restrictions, stop and resolve that difference before continuing.

The generated `build-command.json` is a command argument array for a local Docker build, not a shell script containing credentials. Future image import, if selected, uses `docker image load --input APPROVED_VERIFIED_IMAGE_ARCHIVE`; no server address or transfer path is supplied here because those have not been approved or inspected.

## Backup and rollback

All site files are in the immutable image; there is no database or persistent content mount to migrate. Retain the previous approved image **and its runtime Compose/settings**, plus the corresponding candidate/context/demo archives. To roll back an update, select that exact image/settings and verify the site again. Do not assume Coolify's application rollback UI covers a Docker Compose Empty service; [Coolify's rollback documentation](https://coolify.io/docs/applications/deployments/rollbacks) describes image retention and current-setting caveats. For the first isolated pilot, rollback means stopping only the newly created Pico resource and removing only its newly approved domain routing, leaving other resources untouched. No deletion of existing resources is proposed.

Publishing new Markdown means preparing and testing a new image from the same file contract, then approving its rollout; the HTTP worker never edits publication files. Keep the source files and prior content image so rollback cannot silently discard editorial work.

## Approval record required before real deployment

- Exact isolated Coolify destination/project/environment/resource and verified target architecture.
- Proposed public domain `pico.gks.es`, existing-domain conflict check, and any explicitly approved DNS/TLS actions.
- Frozen candidate and demo source commits, both dirty flags false, candidate artifact SHA256, demo tree SHA256, context archive SHA256 and base image digest from final `review.json`.
- Green image/runtime evidence for the target architecture; exact image ID and optional image-export SHA256.
- Reviewed one-service Compose, internal 8080 routing, no host ports or persistence, read-only worker and external logs.
- Minimal action list: approved transfer/load or build, new resource creation, domain mapping and one deployment; no other service or proxy changes.
- Retained backup/rollback image/settings and the stop/revert procedure for that isolated resource.

These items form a concrete review record for a later deployment decision. This document does not request or assume deployment approval now.
