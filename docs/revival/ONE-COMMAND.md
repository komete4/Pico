# Install native Pico with one terminal line

[Español](UN-COMANDO.md) · [Complete installation guide](INSTALLATION.md)

This experimental Linux installer downloads the published native Compose kit
for **Pico Revival 0.1.0-beta.1**. It keeps Pico's native theme. Original Pico
authorship and MIT licensing remain; this is an independent fork, not a stable
release or an official successor.

## Before starting

Use a Linux machine with Bash, `curl`, `unzip`, `sha256sum`, standard coreutils,
Docker Engine and Docker Compose v2 already installed. Your account must be able
to run `docker info` and `docker compose version` **without sudo**. The installer
does not install Docker, change socket permissions or grant group membership.
It accepts a local Docker daemon, not a remote Docker context: the Markdown
files and the daemon must be on the same machine.

Start in an empty directory you own. Internet access and disk space for the PHP
container build are needed on first start. Docker downloads the pinned base
image and build prerequisites; the kit is not a prebuilt Pico image. No host
PHP, Composer, Git or Python is required. The HTTP port **8132 must be free**.
The service listens only on `127.0.0.1`, not publicly on the network.

## Install

Paste this single line in that directory. It downloads the complete installer
to a temporary file before running Bash:

```sh
( pico_installer=$(mktemp) && trap 'rm -f -- "$pico_installer"' EXIT && curl -fsSL 'https://raw.githubusercontent.com/komete4/Pico/0174bdbc90532a99f8f8ef6168cbbd28129179c9/scripts/install-native.sh' -o "$pico_installer" && bash "$pico_installer" )
```

The immutable installer reference above must be resolved and its exact line
tested before this command is promoted to the public homepage. The linked PR
records candidate execution; a candidate command is not a published deployment.

The installer creates `pico/` inside your current directory. Before extracting,
it compares the package with both the exact entry in the published
[`SHA256SUMS`](https://github.com/komete4/Pico/releases/download/revival-v0.1.0-beta.1/SHA256SUMS)
and this pinned SHA-256:

```text
a361144a1f2f08efd085c9f8add39ac8c5e4ef085c2c93176389264edc18d78a
```

Once its own container is healthy and HTTP responds with 200, it prints
**http://127.0.0.1:8132/** and your exact Markdown directory. Open that URL and
edit `pico/data/content/index.md`, save, then refresh. Create more pages in
`pico/data/content/`; images belong in `pico/data/assets/`. Configuration is
`pico/data/config/config.yml`; themes are in `pico/data/themes/`.

Run the same line again from the same parent directory to start an existing
installation. It reuses the recognized installation and preserves its content,
configuration and other files. It does not overlay a fresh ZIP or perform an
upgrade. An unrelated or partial `pico/` directory is rejected. Keep the
installation marker and `.env` file. Its Compose project name identifies this
installation; moving it to a new absolute path needs a deliberate migration.

## Stop and start

Enter the exact `pico/` directory printed by the installer, then run:

```sh
cd "/your/full/path/pico"
project=$(sed -n 's/^COMPOSE_PROJECT_NAME=//p' .env)
docker compose --project-directory "$PWD" -f "$PWD/compose.yaml" -p "$project" down
```

`down` stops this project and preserves all host files. To start it again, run
the installer line from its parent directory, or use the same explicit project:

```sh
docker compose --project-directory "$PWD" -f "$PWD/compose.yaml" -p "$project" up --build --detach --wait
```

The explicit file and project options avoid selecting a different project from
inherited Compose environment variables. Keep the host files owner-writable;
the web process sees its data mounts read-only. No `0777` permissions or transfer
of ownership to the web user is needed.

## Back up and recover

1. Stop the project as above. From the parent of `pico/`, save the **whole**
   installation, including `.env`, the installer marker, `context/`, Compose
   files and all four `data/` directories:

   ```sh
   backup="pico-backup-$(date +%Y%m%d-%H%M%S).tar.gz"
   tar -czf "$backup" pico
   sha256sum "$backup" > "$backup.sha256"
   ```

2. Keep the archive and checksum outside the site and copy them somewhere safe.
   Retain the matching Docker image if exact image rollback is required. An
   image alone is not a Markdown/configuration backup, and a new build is not
   promised to reproduce an image byte for byte.
3. To restore, stop this project first. From the same original parent directory,
   set `backup` to your real trusted archive name. The commands verify it,
   preserve the current `pico/` under another name and extract the saved copy:

   ```sh
   backup="pico-backup-TIMESTAMP.tar.gz"
   sha256sum -c "$backup.sha256" &&
   mv -T -- pico "pico-before-restore-$(date +%Y%m%d-%H%M%S)" &&
   tar -xzf "$backup"
   ```

   Restore the original absolute path and readable permissions. If no current
   `pico/` exists, skip only the `mv` step after successful checksum verification.
4. Repeat the installer line from that parent. It recognizes the restored
   installation without replacing its files. Check your edited pages,
   configuration, images and a missing-page 404 before using it again.

If the checksum fails, extraction does not start. If port 8132 is occupied or
startup fails, the command returns an error; it does not kill the other service
or claim success. A prepared installation is retained for diagnosis and retry.
Resolve the cause, inspect the printed diagnostics or use the explicit Compose
command above with `logs --tail 50 pico`, then repeat the installer.

Hosting, TLS and upgrades need the separate [installation/deployment
guidance](INSTALLATION.md). Report reproducible problems in
[komete4/Pico#30](https://github.com/komete4/Pico/issues/30). Automated disposable
Linux checks do not establish independent beginner usability or an installation
time guarantee.
