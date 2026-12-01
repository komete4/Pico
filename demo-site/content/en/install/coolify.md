---
Title: Install Pico on Coolify
Description: Deploy Pico on Coolify and keep your content across redeployments.
Nav: Coolify
Language: en
Translations:
    en: en/install/coolify
    es: instalar/coolify
---

# Native Pico in the Coolify panel

[Back to installation](%base_url%?en/install) · [#31](https://github.com/komete4/Pico/issues/31)

**Verified in the real Coolify panel:** deployment, replacement after Markdown
and configuration edits, and restoration in a separate resource. Ten HTTPS
checks passed in each of the initial, redeployed and restored phases: **30 in
total**. Both isolated resources remain running for evaluation with their own
HTTPS routes and Noindex enabled. No owner decision blocks this pilot; the
permanent domain, promotion and official catalogue (#32) are later work.

This path reuses the published native beta kit and its `coolify-compose.yaml`.
The tested resource type is **Docker Compose Empty**: the existing prepared
kit supplies the build context and persistent files on the Docker host. Coolify
4.7.10 accepted its build-only service with an absolute context. No `image` or
`pull_policy` adaptation was needed; only the five installation-path references
were replaced. Git would require changing that layout to fit a repository build
context. See [Coolify's Compose documentation](https://coolify.io/docs/applications/builds/docker-compose).

## Observed environment and acceptance record

| Item | Recorded value |
| --- | --- |
| Panel | Coolify **4.7.10**, `https://cool.cabral.es/` |
| Selected server | K4LAB, server `1`, destination `msoqn6rgqrc2vlwxs2nxupor` |
| Host | `komete4.com`, Linux x86_64 |
| Docker / Compose | **29.10.1 / 5.8.1** |
| Project / environment | K4 LAB / production; two new isolated resources |
| Kit | `revival-v0.1.0-beta.1`, native Compose ZIP |
| Kit SHA-256 | `a361144a1f2f08efd085c9f8add39ac8c5e4ef085c2c93176389264edc18d78a` |
| Frozen engine source | `1c9f353265ce14dcf42542e1afa43c612c9d66a1` |
| New pilot root | `/srv/pico-native-pilot-31` — absent at initial inspection |
| New restoration root | `/srv/pico-native-restore-31` — absent at initial inspection |
| Pilot resource | `Pico Native Pilot 31`, UUID `daqsrsdarcuozebixioehsyh` |
| Pilot public URL | [https://pico-native-31.187-33-149-20.nip.io/](https://pico-native-31.187-33-149-20.nip.io/) — DNS and TLS verified |
| Exact Source Compose | [Pilot](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/coolify-panel-2026-12-01/source-pilot.yaml) / [restoration](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/coolify-panel-2026-12-01/source-restore.yaml) |
| Generated Compose | Captured on the host; digests in [evidence.json](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/coolify-panel-2026-12-01/evidence.json) |
| Panel deployment | Stock build-only Compose accepted; official pinned PHP 8.4.28; healthy |
| Resource routing | Protocol `HTTPS`, own hostname, internal port `8080`; Force HTTPS and Noindex enabled per resource |
| Initial / replaced / resumed pilot CID | `11e4052f3910` → `07b4f73fbd5d` → `aedc1ef00d02` (full IDs in evidence) |
| Restoration resource | `Pico Native Restore 31`, UUID `xwn7rsdcw84x4ypvbjltjiyq` |
| Restoration public URL | [https://pico-restore-31.187-33-149-20.nip.io/](https://pico-restore-31.187-33-149-20.nip.io/) — DNS and TLS verified |
| Restoration CID / image | CID `7dc02e033f1a`; image `e1fbc5a89548` (full IDs in evidence) |
| Runtime | PHP **8.4.28**, DOM/native mbstring, seven runtime libraries, UID/GID `33:33` |
| Read-only checks | Both resources: read-only root and four read-only data binds; five new-file creation attempts as UID 33 denied |
| Public HTTPS checks | **30 passed**, ten per phase: home/links 200, stylesheet 200, robots 200 text/plain, missing page 404, five private paths 403, absent provenance 404 |
| Persistence / recovery | Edited files retained across panel replacement; **405 files** restored identically before copy-specific URL/path changes |
| Full receipt | [evidence.json](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/coolify-panel-2026-12-01/evidence.json) |

Other operators must select their own server, fresh absolute paths and hostnames.
Keep this pilot separate from existing resources and storage, including
`pico.gks.es`. The grouping name `production` does not make an existing resource
part of the experiment.

## 1. Prepare files on the selected Docker host

Use the terminal for **K4LAB**, not the server running the Coolify controller.
The operator needs permission to create the chosen fresh directory, access to
the local Docker daemon, `curl`, `sha256sum`, Python 3 and standard shell tools.
No host PHP, Composer or new host package installation is needed for this kit.
The first build may download the pinned official PHP base image.

Run from an authorized host terminal. Stop if the directory already exists:

```sh
pilot_parent=/srv/pico-native-pilot-31
(test ! -e "$pilot_parent" && test ! -L "$pilot_parent") || exit 1
umask 022
mkdir "$pilot_parent" && cd "$pilot_parent" || exit 1
release=https://github.com/komete4/Pico/releases/download/revival-v0.1.0-beta.1
asset=pico-compose-native-0.1.0-beta.1.zip
curl -fLSs "$release/SHA256SUMS" -o SHA256SUMS &&
curl -fLSs "$release/$asset" -o "$asset" || exit 1
python3 - <<'PY'
import hashlib, json, stat, zipfile
from pathlib import Path, PurePosixPath
asset = 'pico-compose-native-0.1.0-beta.1.zip'
expected = 'a361144a1f2f08efd085c9f8add39ac8c5e4ef085c2c93176389264edc18d78a'
rows = [line.split() for line in Path('SHA256SUMS').read_text().splitlines()]
assert [row[0] for row in rows if row[1:] == [asset]] == [expected]
assert hashlib.sha256(Path(asset).read_bytes()).hexdigest() == expected
assert not Path('pico-compose-native').exists()
with zipfile.ZipFile(asset) as archive:
    seen = set()
    for item in archive.infolist():
        path = PurePosixPath(item.filename)
        assert path.parts and path.parts[0] == 'pico-compose-native'
        assert not path.is_absolute() and '..' not in path.parts
        assert '\\' not in item.filename and ':' not in item.filename
        assert path.as_posix() not in seen
        seen.add(path.as_posix())
        assert stat.S_IFMT(item.external_attr >> 16) in (0, stat.S_IFREG, stat.S_IFDIR)
    archive.extractall('.')
site = Path('pico-compose-native')
manifest = json.loads((site / 'kit-manifest.json').read_text())
assert manifest['kit'] == 'native' and manifest['source_dirty'] is False
assert manifest['distribution_version'] == '0.1.0-beta.1'
assert manifest['source_commit'] == '1c9f353265ce14dcf42542e1afa43c612c9d66a1'
actual = {p.relative_to(site).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
          for p in site.rglob('*') if p.is_file() and p != site / 'kit-manifest.json'}
assert actual == manifest['files_sha256']
print('Verified published ZIP and complete extracted file inventory.')
PY
```

Keep the ZIP, published checksum list and original `kit-manifest.json`,
`installation.json` and context provenance. They describe the frozen source and
initial localhost configuration; do not edit their hashes to describe pilot
changes.

Set the **new pilot's** public URL before starting it. Its public address has
a final slash and omits the internal Apache port. Replace the placeholder:

```sh
export PICO_ROOT=/srv/pico-native-pilot-31/pico-compose-native
export PICO_PUBLIC_URL=https://YOUR-PILOT-HOST/
python3 - <<'PY'
import hashlib, json, os, re
from pathlib import Path
from urllib.parse import urlsplit
root = Path(os.environ['PICO_ROOT'])
url = os.environ['PICO_PUBLIC_URL']
assert 'YOUR-' not in url and urlsplit(url).scheme in ('http', 'https')
assert urlsplit(url).netloc and url.endswith('/')
config = root / 'data/config/config.yml'
before = config.read_bytes()
text, count = re.subn(r'(?m)^base_url:.*$', 'base_url: ' + json.dumps(url), before.decode())
assert count == 1
text, count = re.subn(r'(?m)^site_title:.*$', 'site_title: "Pico Native Coolify Pilot 31"', text)
assert count == 1
config.write_text(text, encoding='utf-8')
source = (root / 'coolify-compose.yaml').read_text()
token = '${PICO_INSTALLATION_DIR:?required}'
assert source.count(token) == 5
rendered = source.replace(token, str(root))
(root.parent / 'coolify-pilot.yaml').write_text(rendered, encoding='utf-8')
record = {'original_config_sha256': hashlib.sha256(before).hexdigest(),
          'pilot_config_sha256': hashlib.sha256(config.read_bytes()).hexdigest(),
          'base_url': url, 'installation_directory': str(root),
          'source_compose_sha256': hashlib.sha256((root.parent / 'coolify-pilot.yaml').read_bytes()).hexdigest()}
(root.parent / 'pilot-preparation.json').write_text(json.dumps(record, indent=2) + '\n')
PY
```

Persistent host paths are `PICO_ROOT/data/content`, `data/config`, `data/assets`
and `data/themes`. Edit Markdown in `data/content/index.md`. The web worker
reads these four mounts; the host operator retains write access. Keep the
runtime `context/` unchanged. The rendered Compose only substitutes the five
installation-path references; panel-specific differences must be listed in the
completed evidence record.

## 2. Create and deploy the isolated resource

1. In K4 LAB choose **New resource → Docker Compose**, without Git, and select
   **K4LAB**. In this version the URL identifies `docker-compose-empty`.
2. Paste the complete `coolify-pilot.yaml` into the Compose editor and create
   the service. This tested version accepts the stock build-only service with
   the absolute context; do not add an image field or change its pull policy.
3. Give the resource a distinct pilot name. In the service domain form choose
   **Protocol: HTTPS**, put only the new hostname in **Hostname**, and set the
   separate **Internal Port** field to **8080**. Do not append `:8080` to that
   hostname field. Pico's `base_url` is the normal public URL with a final `/`.
   In this pilot the hostname is `pico-native-31.187-33-149-20.nip.io`; Force
   HTTPS and Noindex were enabled for this resource only.
   The generated `qytkjzecr8vs1dqfm4cuydho.komete4.com` name did not resolve in
   this setup. Generating a name did not establish its DNS. The selected pilot
   and restoration `nip.io` names were verified to resolve to `187.33.149.20`
   without changing global DNS or proxy settings. Other operators must verify
   their chosen hostname first; a permanent custom domain may need an owner DNS
   decision.
4. Save the **Source Compose**, **Deployable Compose**, resource UUID, hostname
   and domain settings. The runtime must retain UID/GID `33:33`, read-only root,
   four read-only bind mounts, dropped capabilities, health check and internal
   port 8080. No fixed public host port is required.
5. Deploy from the panel. Wait for healthy status and retain the actual
   deployment log, container ID and image ID. Do not equate a saved form or a
   synthetic local Compose test with a successful panel deployment.

## 3. Check publication and persistence

The default native theme does not emit a canonical tag. This pilot verifies
`base_url` through the links rendered by Pico, together with the actual public
route. It does not claim a canonical-link check. Set `PICO_PUBLIC_URL` to the
resource under test, then run these ten checks; TLS verification stays enabled:

```sh
export PICO_PUBLIC_URL=https://pico-native-31.187-33-149-20.nip.io/
python3 - <<'PY'
import os
import urllib.error, urllib.request
from html.parser import HTMLParser
url = os.environ['PICO_PUBLIC_URL']
assert url.startswith('https://') and url.endswith('/')
checks = [('', 200), ('themes/default/style.css', 200), ('robots.txt', 200),
          ('pico31-page-that-does-not-exist', 404), ('content/index.md', 403),
          ('config/config.yml', 403), ('vendor/autoload.php', 403),
          ('lib/Pico.php', 403), ('themes/default/index.twig', 403),
          ('provenance.json', 404)]
class Links(HTMLParser):
    def __init__(self): super().__init__(); self.hrefs = []
    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get('href', '')
        if tag in ('a', 'link') and href: self.hrefs.append(href)
for path, expected in checks:
    try: response = urllib.request.urlopen(url + path, timeout=30)
    except urllib.error.HTTPError as error: response = error
    with response:
        body = response.read()
        assert response.status == expected, (path, response.status, expected)
        if path == 'robots.txt':
            assert response.headers.get_content_type() == 'text/plain'
        if path == '':
            links = Links(); links.feed(body.decode('utf-8'))
            assert any(href.startswith(url) for href in links.hrefs)
            assert not any('127.0.0.1:8132' in href for href in links.hrefs)
    print(expected, url + path)
PY
```

Inspect only this resource's container. Its real mounts point exclusively to
its four persistent host paths with `RW=false`; verify UID/GID `33:33` and the
read-only root. New-file creation as UID 33 was denied in the web root and all
four data directories. Use unique probe names and never overwrite an existing
page or configuration for a permission check. These three read-only commands
record CID/image/user/root mode, mounts and network for the resource's own
container. Substitute your resource UUID (or its exact container name shown in
the panel if a different naming convention is used):

```sh
resource_uuid=daqsrsdarcuozebixioehsyh
docker inspect --format 'CID={{.Id}} Image={{.Image}} User={{.Config.User}} RootRO={{.HostConfig.ReadonlyRootfs}} Health={{.State.Health.Status}}' "pico-$resource_uuid"
docker inspect --format '{{json .Mounts}}' "pico-$resource_uuid"
docker inspect --format '{{json .NetworkSettings.Networks}}' "pico-$resource_uuid"
```

Change a sentence in `data/content/index.md` and `site_title` in
`data/config/config.yml`, then verify both over HTTP. Before using the panel,
save hashes of all edited data from this installation:

```sh
cd /srv/pico-native-pilot-31/pico-compose-native || exit 1
find data -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > ../data-before-redeploy.sha256
```

In the observed Coolify 4.7.10 running-service UI, use **Restart → Confirm
Service Restart**. Its log showed stop, removal, cached rebuild and creation of
a new container; no extra phase label was needed. Verify the new CID and data
mounts, repeat the HTTPS checks, and compare the complete file list and hashes:

```sh
find data -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > ../data-after-redeploy.sha256
cmp ../data-before-redeploy.sha256 ../data-after-redeploy.sha256
```

The pilot changed from CID `11e4052f3910` to `07b4f73fbd5d`. The edited Markdown
SHA-256 stayed `5b5e2e5098db8fa6ea895129f579749af0784e921672eabc520b949de5bbd689`,
and configuration stayed
`bee5d7ce1f3ae7640b30b1835dcbf8b03d9fc6a9c8af7675526f0ae273472864`.
The receipt records data-tree digest
`429c87a757b48c2925372c523e9098a1423c97ba62ebcb75282ac52fef9112d2`.
These are this pilot's observed files, not required content for another site.

Record every resulting image ID. Image IDs changed during this exercise while
the frozen context inventory stayed unchanged (receipt digest
`ecf5c30016b999c0cfa8d97a506fe3ca84840a7eeddd4b1f5f0f78453cf0f1d4`).
Do not require identical OCI image bytes to demonstrate file persistence, and
do not replace this panel operation with a CLI restart of the same container.

## 4. Stop, back up and restore in a separate copy

Pause host edits, then stop only the pilot resource from the panel.
**In the Stop confirmation, uncheck Docker Cleanup before confirming.** It was
checked by default in this Coolify version; the pilot kept it off so the
operation did not remove Docker images or shared cache. Back up the whole pilot
directory, its exact Source/Deployable Compose and recorded route outside HTTP.
For example, from the authorized host terminal:
```sh
umask 077
backup=/srv/pico-native-pilot-31-backup-$(date +%Y%m%d-%H%M%S).tar.gz
(test ! -e "$backup" && test ! -L "$backup" && test ! -e "$backup.sha256" && test ! -L "$backup.sha256") || exit 1
tar -C /srv -czf "$backup" pico-native-pilot-31 &&
sha256sum "$backup" > "$backup.sha256"
```

The observed backup is
`/srv/pico-native-pilot-31-backup-20261201-224027Z.tar.gz`, **1,006,792 bytes**,
SHA-256 `0d20a51b8206e1658958fdbc154ee82f4aefa4690cca870dc907b28c377040df`.
For that archive, the following verifies the checksum before extraction,
refuses an existing destination, rejects links/special or escaping paths, strips
one outer directory and compares every restored file hash. Other operators
must substitute their trusted archive/hash and fresh destination:

```sh
python3 - <<'PY'
import hashlib, io, os, tarfile
from pathlib import Path, PurePosixPath
backup = Path('/srv/pico-native-pilot-31-backup-20261201-224027Z.tar.gz')
expected_sha = '0d20a51b8206e1658958fdbc154ee82f4aefa4690cca870dc907b28c377040df'
restore = Path('/srv/pico-native-restore-31')
payload = backup.read_bytes()
assert hashlib.sha256(payload).hexdigest() == expected_sha
assert not os.path.lexists(restore), 'Use a fresh restoration directory'
files, directories, prefixes = {}, [], set()
with tarfile.open(fileobj=io.BytesIO(payload), mode='r:gz') as archive:
    for member in archive.getmembers():
        path = PurePosixPath(member.name)
        assert path.parts and not path.is_absolute() and '..' not in path.parts
        assert '\\' not in member.name and ':' not in member.name
        assert member.isdir() or member.isfile(), 'Links/special files refused'
        prefixes.add(path.parts[0])
        relative = PurePosixPath(*path.parts[1:])
        if not path.parts[1:]: assert member.isdir(); continue
        name = relative.as_posix()
        assert name not in files and name not in [item[0] for item in directories]
        if member.isdir(): directories.append((name, member.mode & 0o777))
        else: files[name] = (archive.extractfile(member).read(), member.mode & 0o777)
assert len(prefixes) == 1
restore.mkdir(mode=0o755)
for name, _ in directories: (restore / name).mkdir(parents=True, exist_ok=True)
for name, (data, mode) in files.items():
    target = restore / name
    assert restore.resolve() in target.resolve().parents
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data); target.chmod(mode)
for name, mode in sorted(directories, key=lambda item: len(Path(item[0]).parts), reverse=True):
    (restore / name).chmod(mode)
expected = {name: hashlib.sha256(data).hexdigest() for name, (data, _) in files.items()}
actual = {p.relative_to(restore).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
          for p in restore.rglob('*') if p.is_file()}
assert actual == expected
print('Restored and verified', len(actual), 'files before any URL/path change.')
PY
```

The actual copy restored **405 files identically before modification**. Keep
all original kit manifests. Set the copy's `base_url` to
`https://pico-restore-31.187-33-149-20.nip.io/` while retaining the edited
`site_title` and Markdown; render its Source Compose against
`/srv/pico-native-restore-31/pico-compose-native`. The five generated absolute
path substitutions and this one application-configuration field are recorded
separately. Do not reuse the fresh-pilot configuration block that resets the
title. For an own restoration, the URL-only update is:

```sh
export PICO_ROOT=/srv/pico-native-restore-31/pico-compose-native
export PICO_PUBLIC_URL=https://pico-restore-31.187-33-149-20.nip.io/
python3 - <<'PY'
import hashlib, json, os, re
from pathlib import Path
root = Path(os.environ['PICO_ROOT']); url = os.environ['PICO_PUBLIC_URL']
assert url.startswith('https://') and url.endswith('/')
config = root / 'data/config/config.yml'
before = config.read_text(encoding='utf-8')
after, count = re.subn(r'(?m)^base_url:.*$', 'base_url: ' + json.dumps(url), before)
assert count == 1
config.write_text(after, encoding='utf-8')
source = (root / 'coolify-compose.yaml').read_text(encoding='utf-8')
token = '${PICO_INSTALLATION_DIR:?required}'
assert source.count(token) == 5
(root.parent / 'coolify-restore.yaml').write_text(source.replace(token, str(root)), encoding='utf-8')
print('Copy config SHA-256:', hashlib.sha256(config.read_bytes()).hexdigest())
PY
```

Create **a second Docker Compose Empty resource** with the restoration Source
Compose and its own HTTPS hostname/port settings. The tested copy is `Pico
Native Restore 31`, UUID `xwn7rsdcw84x4ypvbjltjiyq`, CID
`7dc02e033f1a640c1af68aaf3cc1036dd3e87f3164b5ea58e7b2963579a42198`.
It passed all ten HTTPS checks and the read-only runtime inspection. Its
Markdown hash remained the edited value above; the configuration hash became
`f7d0f8c98a842aa7f9bdbc8ccd4357f0611ab5cd92466045e265d91aef6fb348`
with only `base_url` changed in application configuration.

The original pilot was resumed with **Deploy** after backup, producing CID
`aedc1ef00d02d6417337e0f4184bd1a2dbd2a6cf25208d8230ff87ce840e792b`
with the same edited data. Both resources are healthy, use their own networks
and four own read-only host paths, and remain running for evaluation. Retain
the matching image/settings when exact image rollback is required; rebuilding
does not promise byte-identical images.

The [machine-readable receipt](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/coolify-panel-2026-12-01/evidence.json)
contains full identities and hashes. The public source snapshots are
[source-pilot.yaml](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/coolify-panel-2026-12-01/source-pilot.yaml) and
[source-restore.yaml](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/coolify-panel-2026-12-01/source-restore.yaml);
generated snapshots are retained on the host and their digests are recorded.
This establishes actual panel replacement and isolated file restoration, not
independent beginner acceptance or compatibility with unobserved platforms.
No owner decision remains for this pilot. A permanent custom domain, promotion
and the catalogue (#32) remain outside this result.
