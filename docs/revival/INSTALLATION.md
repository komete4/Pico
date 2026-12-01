# Install the independent Pico candidate

This is an experimental independent recovery of Pico, under its original MIT
license and authorship. It is not an official successor or a stable release.
Use a prepared candidate ZIP and record its full source commit and SHA256.
An installation does not require a database, administration panel, AI service
or Composer at runtime.

For Linux with Docker and Compose already available, use the fixed-release
[one-command native installer](ONE-COMMAND.md) / [instalador nativo con un
comando, en español](UN-COMANDO.md). Its quickstart includes stop, backup and
recovery instructions; the public-homepage command remains gated on its final
URL and exact-line verification.

## Choose the input and destination

| Input | What it contains | What to do |
| --- | --- | --- |
| `pico-revival-candidate.zip` | Engine, seven runtime libraries, native theme and starter Markdown | Install the extracted `pico/` directory, or use the Compose preparation below. |
| `pico-lab-manual.zip` | Same engine plus the separate project manual site and its theme | The installable site is `pico/`; preserve the manifests and instructions outside the HTTP root. Compose accepts this ZIP too. |
| GitHub **Source code (zip)** or a repository checkout | Development sources; not a prepared runtime | Follow [the source build guide](BUILD.md) with PHP/Composer. Build a prepared ZIP first. |

An existing PHP host can serve the extracted prepared site using
[the Apache/Nginx deployment guide](DEPLOYMENT.md). PHP's development server is
only a [local preview](../../distribution/site/INSTALL.md), never a public server.
The Compose profile below is a single PHP 8.4 + Apache container for a local
Linux Docker Engine or Docker Desktop using Linux containers, with Compose v2.
Python 3.12+ prepares files; host PHP and Composer are not needed for this step.
Read the exact scripts from the same reviewed source revision as this guide.

## Prepare once, then start with Compose

Run the preparation on the same local machine that owns the site files and
the Docker daemon. These instructions do not use a remote Docker context.
Obtain the expected ZIP hash from reviewed build evidence; calculating a hash
from an untrusted download alone does not establish its identity.

```sh
python3 deploy/compose/prepare.py \
  --archive /path/to/pico-revival-candidate.zip \
  --artifact-sha256 EXPECTED_64_HEX_SHA256 \
  --base-url http://127.0.0.1:8080/ \
  --output /path/to/pico-site
cd /path/to/pico-site
docker compose up --build --detach --wait
```

On Windows, use `python` instead of `python3`, quoted Windows paths, and
PowerShell backticks instead of the shell continuation `\` (or one line).
Then visit `http://127.0.0.1:8080/`. There is no separate image build or load
step. The first start downloads the pinned official PHP base image if needed
and builds the application locally; it does not fetch or publish a Pico image.
The source build still needs Composer, but container startup does not.

The preparer accepts only an exact clean native or manual ZIP whose inventory
and file hashes match its manifest. It rejects dirty builds, archive links,
unsafe paths and existing output directories. It never overlays an existing
installation. `--port 8081` changes the loopback host port; also use
`--base-url http://127.0.0.1:8081/` for that preview. This profile serves a root
URL; a subdirectory install needs a separately tested web-server configuration.

The generated layout is:

```text
pico-site/
  compose.yaml
  coolify-compose.yaml     # same policy; no published host port
  installation.json        # input identity and initial hashes; outside HTTP
  context/                 # engine, pinned runtime templates and manifests
  data/
    content/               # Markdown pages
    config/                # config.yml, including the explicit base_url
    assets/                # images and public downloads
    themes/                # native theme and any supplied manual theme
```

Keep `context/` immutable. The Docker build context contains no site Markdown,
configuration values, assets or theme bodies: these live in `data/` and are
mounted at runtime. `installation.json` describes the initial data only; normal
owner edits will change those hashes. No preparation command runs automatically
on startup and no container operation regenerates the owner's data.

## Publish by editing files you own

Edit `data/content/index.md` in your editor and refresh the browser. Create a
page as `data/content/example.md`; its route is `/example`, and the older
`/?example` query URL still works. Preparation sets `rewrite_url: true` because
this Apache profile enables rewriting: unknown paths must produce a 404 rather
than accidentally return the home page. It records both this override and the
explicit `base_url` in `installation.json`, with original/installed config hashes.
Configuration and theme changes are also ordinary host file edits. Keep the
explicit `base_url` equal to the full final public URL, with its trailing slash.
Avoid secrets in public assets. Themes/plugins are executable trusted code;
review them before installation. This profile keeps plugins in the immutable
engine context: adding or changing one requires a reviewed rebuild.

The host owner can write the data files. Apache/PHP runs as UID/GID `33:33` and
sees all four bind mounts read-only. The container root filesystem is read-only,
capabilities are dropped, and only temporary Apache/PHP paths use `tmpfs`.
Generated data files use `0644` and directories `0755`, not `0777`; no ownership
transfer to the web user is needed. Docker Desktop maps host permissions
differently; the read-only container mounts still apply. Keep the installation's
parent directory private to its owner if configuration contains sensitive data.

Recreating the container retains the host data:

```sh
docker compose up --detach --force-recreate --wait
docker compose logs --tail 50 pico
docker compose down
```

`down` stops this Compose project; it does not delete `data/`. Logs go to Docker's
bounded log storage, outside HTTP. Twig caching and uploads are disabled by the
supplied profile; enabling a writable feature requires a separate design.

## Hosting and TLS

The generated mapping listens on **127.0.0.1 only**. It is an intentional local
preview default. For hosting, the administrator must choose the isolated
destination, domain, TLS termination and existing proxy connection, then review
the resulting configuration. For a proxy on the same host, the loopback port
can be its backend; another container needs an explicitly reviewed network
connection to port `8080`. Do not assume its network name or expose Docker's
socket. Set `data/config/config.yml` to the final HTTPS `base_url` first.
Do not treat this local profile as an authorization to change production,
Coolify, K4 LAB, GKS, DNS or registry settings.

Bind mounts refer to paths on the Docker daemon's host, not a remote client's
machine. This is why the preparer/test workflow uses a local daemon.
[Docker's bind-mount reference](https://docs.docker.com/engine/storage/bind-mounts/)
describes their host coupling and read-only option;
[the Compose service reference](https://docs.docker.com/reference/compose-file/services/)
defines the mount and runtime settings used here.

## Use the prepared directory with Coolify

For the tested Coolify **4.7.10** panel procedure, use
[the English recipe](COOLIFY.md) / [la receta en español](COOLIFY-ES.md).
The isolated #31 pilot reused the published native beta, preserved edited data
across panel replacement, and restored a verified backup in a second resource.
Those guides record the exact paths, Compose, checks and limits.

The generated `coolify-compose.yaml` reuses the same service/security template.
It replaces the loopback publication with `expose: ["8080"]` and resolves the
build context and four data mounts under `${PICO_INSTALLATION_DIR:?required}`.
It has no image registry reference, host port, assumed network or server path.

1. Approve an isolated destination, public domain and **absolute directory on
   its Docker host**. Prepare a fresh installation using the final HTTPS
   `--base-url`, then copy its entire directory there using an approved method.
   Preserve `context/` and owner-editable `data/`; do not recreate starter data
   on each deployment.
2. Follow the [tested recipe](COOLIFY.md) to render the five
   `${PICO_INSTALLATION_DIR:?required}` references as the approved absolute
   Linux installation path. Create **Docker Compose Empty** and paste that
   rendered definition into its editor. This is the literal-path variant tested
   in the real panel; resource-variable interpolation was not tested there.
   Do not paste a local Windows path when the daemon runs on a Linux server.
3. Assign the selected domain to service `pico`, targeting internal port `8080`.
   Coolify 4.7.10 uses separate protocol, hostname and internal-port fields;
   older versions may use `https://YOUR_APPROVED_DOMAIN:8080` notation. The site's `base_url` remains
   `https://YOUR_APPROVED_DOMAIN/`, with normal public HTTPS on port 443.
4. Review the rendered definition: the build context must be the copied
   `context/`, all four binds must point at that installation's `data/`, and
   read-only mounts, UID 33 and all restrictions must remain present. Before
   an approved deployment, retain the previous image identity and complete data
   backup. Then use that resource's deploy action, inspect its build/runtime
   logs and validate HTTP content, private-file denial and missing-page status.

The administrator owns frontend routing, proxy/TLS, permissions and the actual
host change. This recipe does not authorize or modify them. Coolify documents
[the Empty service path and internal-port domain notation](https://coolify.io/docs/applications/builds/docker-compose)
and [required Compose variables](https://coolify.io/docs/applications/configuration/environment-variables).
Its [proxy documentation](https://coolify.io/docs/core/networking/proxy/traefik/overview)
describes generated routing and HTTPS certificates. The current upstream
[service starter](https://github.com/coollabsio/coolify/blob/main/app/Actions/Service/StartService.php)
invokes Compose with `up --build`. The #31 panel test confirmed that the
build-only service accepts absolute host paths without weakening its policy.
Other panel versions and hosts still need their own path and routing checks.

## Backup, restore, upgrade and rollback

Before a change, stop the project and copy **all four** `data/` directories,
`compose.yaml`, `installation.json`, the exact original ZIP and its expected
SHA256 to a location outside HTTP. Also retain the reviewed scripts/context
needed to rebuild the previous engine. Record the image ID/digest, source commit
and selected configuration; do not rely on an unrecorded mutable tag. Protect
and test the backup using the same account that owns the files. A Docker image
alone is not a content backup.

To restore, stop the project, preserve the current data under a new name, and
restore the complete backed-up `data/` to the original path with readable files
for UID 33. Start it again and verify the home page, navigation, assets, missing
page status and private-file protection before restoring traffic. Restore only
from a trusted backup; configuration, themes and plugins can execute code.

For an upgrade, prepare a **new sibling directory** from the newly reviewed ZIP.
Keep its new engine `context/`; replace only its starter `data/` with a copy of
your backed-up data, including your old theme/config. Reconcile documented
configuration/API changes, compare the shipped theme with your preserved one,
and test the copy on another loopback port with its own explicit preview URL.
The old theme is preserved as data; compatibility with every historical plugin
or custom theme is not promised. See [the tested migration scope](MIGRATION.md).
Switch traffic only after validation and authorization for the actual host.
Keep the old directory and matching backup intact for rollback: stop the new
project and restart the old one with its own backed-up data/configuration.
If content changed after the backup, reconcile those edits before switching.

The earlier [immutable K4 bundle](K4-LAB.md) remains an alternative for a frozen
site with edits followed by a rebuild/load. This Compose profile avoids that
extra step for owner Markdown/config/theme edits; it does not migrate or replace
an existing K4 deployment.

## Evidence and a possible prebuilt image

`tests/compose-inputs.py` exercises clean native/manual inputs, repeatability,
exact hashes, dirty/tampered/link/path rejection and existing-output protection.
`tests/compose.py` builds and starts the actual container on a local daemon,
edits host Markdown, recreates the container, restores all four directories,
checks hashes, tests HTTP 403/404 and proves UID 33 cannot write engine or data.
It also resolves `coolify-compose.yaml` with an absolute temporary directory,
rejects an unset directory variable, compares both variants' policies and runs
the Coolify variant with a temporary loopback-only test port override.
With `--previous-archive PREVIOUS_NATIVE_ZIP`, it starts the previous artifact,
publishes owner edits, backs up all data, starts the current artifact against a
copy of that backup, and rolls back to the exact previous image plus backup.
It records both ZIP hashes, source commits and distinct image IDs, verifies
data hashes and checks content/URLs/private/missing paths at each phase.
CI builds the previous ZIP from clean commit
`bad311bcf73d342f2733b90733d90fd2253c3e85` in a detached temporary worktree using
the existing builder. This is a same-family compatibility fixture, not evidence
of a production upgrade or compatibility with every older Pico release.
The [installation workflow](../../.github/workflows/install-container.yml) runs
these checks on disposable Ubuntu with a read-only token and pinned actions.
Docker is unavailable on WIN11-WORK: local input checks do not by themselves
prove container startup. Read the actual CI run and its JSON evidence before
claiming a verified installation. No human beginner session is implied.

A future prebuilt option would remove the local build step. **It is a proposal,
not an image published by this work.** A possible repository-scoped name is
`ghcr.io/komete4/pico`, with immutable source tags such as `sha-FULL_COMMIT` and
an explicit version tag only after release approval. Consumers should pin the
OCI digest, not `latest`; registry documentation supports
[pulling by digest](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry#pulling-container-images).
Before publication, an explicitly named maintainer must own PHP base digest
updates, dependency/security review, rebuild cadence and rollback retention.
Require per-platform smoke tests for `linux/amd64` and `linux/arm64`, an OCI
multi-platform digest, exact source/artifact identities, retained MIT/dependency
licenses, SBOM, build provenance and signed/attested build evidence. Agree the
supported architectures, maintenance owner and visibility before requesting
registry-write authorization. This workflow has no registry login or push.
