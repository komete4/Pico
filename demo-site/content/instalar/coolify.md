---
Title: Instalar Pico en Coolify
Description: Despliega Pico en Coolify y conserva el contenido al redesplegar.
Nav: Coolify
Language: es
Translations:
    en: en/install/coolify
    es: instalar/coolify
---

# Pico nativo desde el panel de Coolify

[Volver a instalación](%base_url%?instalar) · [#31](https://github.com/komete4/Pico/issues/31)

**Verificado en el panel real de Coolify:** despliegue, reemplazo después de
editar Markdown y configuración, y recuperación en un recurso distinto. Se
superaron diez comprobaciones HTTPS en cada fase inicial, redesplegada y
restaurada: **30 en total**. Ambos recursos aislados quedan en marcha para
evaluación, con rutas HTTPS propias y Noindex activado. Ninguna decisión del
propietario bloquea el piloto; dominio permanente, promoción y catálogo oficial
(#32) son trabajos posteriores.

Esta receta reutiliza el kit nativo publicado y su `coolify-compose.yaml`.
La opción probada es **Docker Compose Empty**: el kit preparado proporciona
el contexto de construcción y los archivos persistentes en el servidor Docker.
Coolify 4.7.10 aceptó el servicio sólo con `build` y contexto absoluto. No hizo
falta añadir `image` ni adaptar `pull_policy`; sólo se sustituyeron las cinco
referencias a la ruta de instalación. Git exigiría adaptar esa estructura a un
contexto de repositorio. Consulta la [documentación Compose de Coolify](https://coolify.io/docs/applications/builds/docker-compose).

## Entorno observado y registro de aceptación

| Dato | Valor registrado |
| --- | --- |
| Panel | Coolify **4.7.10**, `https://cool.cabral.es/` |
| Servidor seleccionado | K4LAB, servidor `1`, destino `msoqn6rgqrc2vlwxs2nxupor` |
| Host | `komete4.com`, Linux x86_64 |
| Docker / Compose | **29.10.1 / 5.8.1** |
| Proyecto / entorno | K4 LAB / production; dos recursos nuevos aislados |
| Kit | `revival-v0.1.0-beta.1`, ZIP Compose nativo |
| SHA-256 del kit | `a361144a1f2f08efd085c9f8add39ac8c5e4ef085c2c93176389264edc18d78a` |
| Motor congelado | `1c9f353265ce14dcf42542e1afa43c612c9d66a1` |
| Raíz nueva del piloto | `/srv/pico-native-pilot-31` — no existía al inspeccionarla |
| Raíz nueva de recuperación | `/srv/pico-native-restore-31` — no existía al inspeccionarla |
| Recurso piloto | `Pico Native Pilot 31`, UUID `daqsrsdarcuozebixioehsyh` |
| URL pública del piloto | [https://pico-native-31.187-33-149-20.nip.io/](https://pico-native-31.187-33-149-20.nip.io/) — DNS y TLS verificados |
| Source Compose exactos | [Piloto](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/coolify-panel-2026-12-01/source-pilot.yaml) / [recuperación](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/coolify-panel-2026-12-01/source-restore.yaml) |
| Compose generado | Capturado en el host; digests en [evidence.json](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/coolify-panel-2026-12-01/evidence.json) |
| Despliegue desde el panel | Compose original sólo con build aceptado; PHP oficial 8.4.28 fijado; saludable |
| Ruta de cada recurso | Protocol `HTTPS`, hostname propio, puerto interno `8080`; Force HTTPS y Noindex propios activados |
| CID piloto inicial / reemplazado / reanudado | `11e4052f3910` → `07b4f73fbd5d` → `aedc1ef00d02` (completos en evidencia) |
| Recurso de recuperación | `Pico Native Restore 31`, UUID `xwn7rsdcw84x4ypvbjltjiyq` |
| URL pública de recuperación | [https://pico-restore-31.187-33-149-20.nip.io/](https://pico-restore-31.187-33-149-20.nip.io/) — DNS y TLS verificados |
| CID / imagen de recuperación | CID `7dc02e033f1a`; imagen `e1fbc5a89548` (completos en evidencia) |
| Runtime | PHP **8.4.28**, DOM/mbstring nativos, siete librerías, UID/GID `33:33` |
| Sólo lectura | Ambos recursos: raíz y cuatro binds de datos de sólo lectura; cinco intentos de crear archivos como UID 33 denegados |
| Comprobaciones HTTPS públicas | **30 correctas**, diez por fase: portada/enlaces 200, estilos 200, robots 200 text/plain, página ausente 404, cinco rutas privadas 403, procedencia ausente 404 |
| Persistencia / recuperación | Archivos editados conservados tras reemplazo desde el panel; **405 archivos** restaurados idénticos antes de ajustar URL/rutas de la copia |
| Registro completo | [evidence.json](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/coolify-panel-2026-12-01/evidence.json) |

Otro operador debe elegir su servidor, rutas absolutas nuevas y nombres de
host propios. Mantén este piloto separado de los recursos y almacenamientos
existentes, incluido `pico.gks.es`. Que el grupo se llame `production` no incluye
sus recursos anteriores en el experimento.

## 1. Preparar archivos en el servidor Docker seleccionado

Usa la terminal de **K4LAB**, no la del servidor que ejecuta el controlador de
Coolify. El operador necesita permiso para crear la carpeta elegida, acceso al
daemon Docker local, `curl`, `sha256sum`, Python 3 y herramientas básicas de
shell. Este kit no necesita PHP, Composer ni instalar paquetes nuevos en el
host. La primera construcción puede descargar la imagen PHP oficial fijada.

Ejecuta estos comandos desde una terminal autorizada. Para si la carpeta ya
existe:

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

Conserva el ZIP, su lista de checksums y los originales `kit-manifest.json`,
`installation.json` y la procedencia del contexto. Describen la fuente congelada
y la configuración inicial en localhost; no cambies sus hashes para atribuirles
los cambios del piloto.

Antes de arrancar configura la URL pública del **nuevo piloto**. Su dirección
pública termina en `/` y no incluye el puerto interno de Apache. Sustituye el
marcador de ejemplo:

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

Las rutas persistentes son `PICO_ROOT/data/content`, `data/config`, `data/assets`
y `data/themes`. Edita los Markdown en `data/content/index.md`. El proceso web
lee los cuatro montajes; el operador del host conserva permiso de escritura.
Mantén intacto `context/`, que contiene el motor. El Compose renderizado sólo
sustituye las cinco referencias a la ruta de instalación; cualquier diferencia
necesaria para el panel debe figurar en el registro final de evidencias.

## 2. Crear y desplegar el recurso aislado

1. En K4 LAB elige **New resource → Docker Compose**, sin Git, y selecciona
   **K4LAB**. En esta versión la URL identifica `docker-compose-empty`.
2. Pega el `coolify-pilot.yaml` completo en el editor Compose y crea el
   servicio. La versión probada acepta el servicio original sólo con `build` y
   contexto absoluto; no añadas un campo image ni cambies su política de pull.
3. Asigna un nombre distinto al recurso piloto. En el formulario de dominio del
   servicio elige **Protocol: HTTPS**, escribe sólo el nuevo nombre de host en
   **Hostname** y fija **Internal Port**, en su campo separado, en **8080**.
   No añadas `:8080` al campo Hostname. El `base_url` de Pico es la URL pública
   normal con `/` final. En el piloto se usa
   `pico-native-31.187-33-149-20.nip.io`; se activaron Force HTTPS y Noindex
   únicamente para este recurso.
   El nombre generado `qytkjzecr8vs1dqfm4cuydho.komete4.com` no resolvía en este
   entorno: generar un nombre no estableció su DNS. Se comprobó que los nombres
   `nip.io` del piloto y la recuperación resuelven a `187.33.149.20`, sin cambiar
   DNS ni proxy globales. Otro operador debe verificar primero su propio nombre;
   un dominio personalizado permanente puede necesitar una decisión DNS del
   propietario.
4. Guarda **Source Compose**, **Deployable Compose**, UUID del recurso, dominio
   y ajustes de ruta. El resultado debe conservar UID/GID `33:33`, raíz de sólo
   lectura, cuatro binds de sólo lectura, capacidades retiradas, salud y puerto
   interno 8080. No necesita publicar un puerto fijo del host.
5. Despliega desde el panel. Espera al estado saludable y conserva el registro
   real, el ID del contenedor y el de la imagen. Guardar un formulario o superar
   una prueba Compose sintética no equivale a desplegar desde el panel.

## 3. Comprobar publicación y persistencia

El tema nativo por defecto no emite una etiqueta canonical. En este piloto se
comprueba `base_url` mediante los enlaces que genera Pico, junto con la ruta
pública real; no se afirma haber verificado una etiqueta canonical. Fija
`PICO_PUBLIC_URL` al recurso que quieres comprobar y ejecuta estas diez
peticiones, con la verificación TLS activada:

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

Inspecciona sólo el contenedor de este recurso. Sus montajes reales apuntan
exclusivamente a sus cuatro rutas persistentes con `RW=false`; comprueba
UID/GID `33:33` y raíz de sólo lectura. Se denegó crear archivos nuevos como
UID 33 en la raíz web y los cuatro directorios de datos. Utiliza nombres únicos;
no sobrescribas una página ni la configuración para comprobar permisos.
Estos tres comandos de sólo lectura registran CID/imagen/usuario/raíz,
montajes y red del contenedor propio. Sustituye el UUID por el de tu recurso
(o usa su nombre exacto de contenedor mostrado en el panel si cambia la
convención de nombres):

```sh
resource_uuid=daqsrsdarcuozebixioehsyh
docker inspect --format 'CID={{.Id}} Image={{.Image}} User={{.Config.User}} RootRO={{.HostConfig.ReadonlyRootfs}} Health={{.State.Health.Status}}' "pico-$resource_uuid"
docker inspect --format '{{json .Mounts}}' "pico-$resource_uuid"
docker inspect --format '{{json .NetworkSettings.Networks}}' "pico-$resource_uuid"
```

Cambia una frase de `data/content/index.md` y `site_title` de
`data/config/config.yml`, y comprueba ambos cambios por HTTP. Antes de usar el
panel, guarda los hashes de todos los datos editados de esta instalación:

```sh
cd /srv/pico-native-pilot-31/pico-compose-native || exit 1
find data -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > ../data-before-redeploy.sha256
```

En la UI observada de un servicio en marcha con Coolify 4.7.10, utiliza
**Restart → Confirm Service Restart**. Su registro mostró parada, eliminación,
reconstrucción con caché y creación de otro contenedor; no hizo falta añadir
etiquetas de fase. Verifica el CID nuevo y los montajes, repite los checks HTTPS
y compara el inventario completo y sus hashes:

```sh
find data -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > ../data-after-redeploy.sha256
cmp ../data-before-redeploy.sha256 ../data-after-redeploy.sha256
```

El piloto pasó del CID `11e4052f3910` al `07b4f73fbd5d`. El SHA-256 del Markdown
editado se mantuvo en
`5b5e2e5098db8fa6ea895129f579749af0784e921672eabc520b949de5bbd689`, y el de
configuración en
`bee5d7ce1f3ae7640b30b1835dcbf8b03d9fc6a9c8af7675526f0ae273472864`.
El registro recoge el digest del árbol de datos
`429c87a757b48c2925372c523e9098a1423c97ba62ebcb75282ac52fef9112d2`.
Son los archivos observados de este piloto, no contenido obligatorio para otra web.

Registra cada ID de imagen. Los ID cambiaron durante esta prueba mientras el
inventario del contexto congelado se mantuvo intacto (digest del registro
`ecf5c30016b999c0cfa8d97a506fe3ca84840a7eeddd4b1f5f0f78453cf0f1d4`).
No se exige identidad byte a byte de la imagen OCI para demostrar persistencia
de archivos; tampoco sustituye este flujo un reinicio por CLI del mismo contenedor.

## 4. Parar, copiar y recuperar en otra instalación

Pausa las ediciones del host y para únicamente el piloto desde el panel.
**En la confirmación Stop, desmarca Docker Cleanup antes de confirmar.** Estaba
marcado por defecto en esta versión de Coolify; se dejó desactivado para que la
operación no eliminara imágenes Docker ni caché compartida. Guarda fuera de
HTTP la carpeta completa del piloto, sus Source/Deployable Compose exactos y la
ruta registrada. Por ejemplo, desde la terminal autorizada del servidor:
```sh
umask 077
backup=/srv/pico-native-pilot-31-backup-$(date +%Y%m%d-%H%M%S).tar.gz
(test ! -e "$backup" && test ! -L "$backup" && test ! -e "$backup.sha256" && test ! -L "$backup.sha256") || exit 1
tar -C /srv -czf "$backup" pico-native-pilot-31 &&
sha256sum "$backup" > "$backup.sha256"
```

La copia observada es
`/srv/pico-native-pilot-31-backup-20261201-224027Z.tar.gz`, **1.006.792 bytes**,
SHA-256 `0d20a51b8206e1658958fdbc154ee82f4aefa4690cca870dc907b28c377040df`.
Para ese archivo, el siguiente bloque comprueba el checksum antes de extraer,
rechaza un destino existente y enlaces/rutas especiales o que escapen del
árbol, retira un directorio exterior y compara el hash de todos los archivos.
Otro operador debe sustituir copia/hash de confianza y destino nuevo:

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

La recuperación real devolvió **405 archivos idénticos antes de modificarlos**.
Conserva los manifiestos originales del kit. Fija en la copia `base_url` a
`https://pico-restore-31.187-33-149-20.nip.io/` manteniendo el `site_title`
editado y el Markdown; renderiza su Source Compose con
`/srv/pico-native-restore-31/pico-compose-native`. Las cinco referencias
absolutas generadas y ese único campo de configuración de la aplicación se
registran por separado. No reutilices el bloque inicial del piloto que
restablece el título. Para una recuperación propia, la actualización sólo de
URL se hace así:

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

Crea **un segundo recurso Docker Compose Empty** con el Source Compose de la
copia y su hostname/puerto HTTPS propios. La copia probada es `Pico Native
Restore 31`, UUID `xwn7rsdcw84x4ypvbjltjiyq`, CID
`7dc02e033f1a640c1af68aaf3cc1036dd3e87f3164b5ea58e7b2963579a42198`.
Superó las diez peticiones HTTPS y la inspección de sólo lectura. Su Markdown
conservó el hash editado indicado; la configuración pasó a
`f7d0f8c98a842aa7f9bdbc8ccd4357f0611ab5cd92466045e265d91aef6fb348`
con sólo `base_url` cambiado en los datos de configuración de la aplicación.

Tras el backup se reanudó el piloto original mediante **Deploy**, con CID
`aedc1ef00d02d6417337e0f4184bd1a2dbd2a6cf25208d8230ff87ce840e792b`
y los mismos datos editados. Ambos recursos están saludables, tienen redes
propias y cuatro rutas de datos propias de sólo lectura, y quedan en marcha
para evaluación. Conserva imagen/ajustes correspondientes si necesitas volver
a una imagen exacta; reconstruir no garantiza imágenes idénticas byte a byte.

El [registro legible por máquina](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/coolify-panel-2026-12-01/evidence.json)
recoge identidades y hashes completos. Las copias públicas del Source son
[source-pilot.yaml](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/coolify-panel-2026-12-01/source-pilot.yaml) y
[source-restore.yaml](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/coolify-panel-2026-12-01/source-restore.yaml);
las definiciones generadas se guardan en el host y se registran sus digests.
Esto acredita reemplazo real desde el panel y restauración aislada de archivos,
no aceptación de principiantes independientes ni plataformas sin observar.
No queda ninguna decisión del propietario para este piloto. Dominio permanente,
promoción y catálogo (#32) quedan fuera de este resultado.
