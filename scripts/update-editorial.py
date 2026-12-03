#!/usr/bin/env python3
"""Update the existing Pico Lab editorial site to ceac40f, including PicoRobots.

Run on the Linux Coolify host. The site and backup paths are supplied by the
operator. A temporary Apache instance tests the candidate before applying the
changes to the active read-only bind mount from its host side.
"""
import argparse
import difflib
import fcntl
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import time
import urllib.request
import xml.etree.ElementTree as ET

# Published parent of the 1 December editorial ZIP. Its two shipped theme
# overrides can be recovered byte for byte from the subsequent public sync.
BASE = "902cd36287b41fdb431b6804151a192ec41d0a7c"
THEME_SYNC = "e790f36e8574df6629ef2a629903c7be855356ff"
REV = "ceac40f3781c1c69b926f9e36d1875166de5aefc"
HOST = "https://pico.gks.es"
REPO = "https://github.com/komete4/Pico.git"
CSS = "themes/cabros/style.css"
HOME_TEMPLATE = "themes/cabros/home.twig"

# Production stylesheet recovered from the reviewed 5b0df2758c0c3a90 diff.
REVIEWED_CSS_SHA256 = "95d8eae7dd94d11fd7b2cd3df6d155732720c24f1bf40bc97a0861959a7319a8"
SITE_STYLE = b"""
/* Pico Lab editorial layout */
.home-closing { border-top: var(--rule); padding-top: 1.25rem; margin-block: 1.5rem 0; font-weight: 700; }
@media (width > 56rem) {
    .home-bands:has(> .home-bridge) { display: grid; }
    .home-bands:has(> .home-bridge) > .features { align-content: center; }
    .home .endnote { margin-top: 0; }
}
"""

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def run(*args):
    return subprocess.check_output(args)

def container(site):
    ids = run("docker", "ps", "-q", "--filter", "label=coolify.serviceName").split()
    matches = []
    for cid in ids:
        info = json.loads(run("docker", "inspect", cid))[0]
        labels = info["Config"]["Labels"]
        if any((key.startswith("traefik.http.routers.") and key.endswith(".rule") and "Host(`pico.gks.es`)" in value)
               or (re.fullmatch(r"caddy(?:_[0-9]+)?", key) and value == HOST)
               for key, value in labels.items()):
            matches.append(info)
    require(len(matches) == 1, "Se esperaba un único servicio de Coolify para pico.gks.es.")
    info = matches[0]
    mounts = [m for m in info["Mounts"] if m["Destination"] == "/var/www/html"]
    require(len(mounts) == 1 and mounts[0]["Type"] == "bind" and not mounts[0]["RW"]
            and mounts[0]["Source"] == str(site) and site.resolve() == site,
            "El montaje activo difiere del despliegue editorial registrado.")
    return info

def read_path(root, name):
    path = root / name
    require(path.resolve() == path, "Revisar enlace simbólico: " + name)
    if not path.exists():
        return None
    require(path.is_file() and path.stat().st_nlink == 1, "Revisar archivo especial: " + name)
    return path.read_bytes()

def shipped_file(git, source):
    if source not in ("themes/cabros/index.twig", "themes/cabros/style.css"):
        return git("show", BASE + ":" + source)
    data = git("show", THEME_SYNC + ":" + source)
    if source.endswith(".css"):
        # The public sync appended its documentation width rules to the ZIP CSS.
        data, marker, _ = data.partition(b"\n/* Pico Lab: ancho de documentacion */")
        require(bool(marker), "No se reconoce la hoja de estilo editorial de origen.")
        expected = "28dc47c3ad7a6600611e22b76af6686fd4777398b9d4cf8f47f2ce887d2e42ef"
    else:
        expected = "2b9bff6883cd135ad7a67e22457ce9e5c879255fb160ad59baf88e484c0be4ba"
    require(hashlib.sha256(data).hexdigest() == expected, "No coincide el archivo del ZIP original: " + source)
    return data

def plan(root, repo, integrated=None, review=None, reconcile_home=False):
    def git(*args):
        return run("git", "-C", str(repo), *args)
    plugin = git("ls-tree", "-r", "--name-only", REV, "plugins/PicoRobots").decode().splitlines()
    sources = {p: p for p in plugin}
    sources[".htaccess"] = ".htaccess"
    sources["llms.txt"] = "cabros-demo/manual/llms.txt"
    for path in git("diff", "--no-renames", "--name-only", BASE, REV, "--", "themes/cabros",
                    "cabros-demo/manual/content", "demo-site/content").decode().splitlines():
        target = path.removeprefix("cabros-demo/manual/").removeprefix("demo-site/")
        sources[target] = path
    require(read_path(root, "sitemap.xml") is None, "Ya hay un sitemap.xml estático. Revisarlo antes de activar el dinámico.")
    work = {}
    # Check the CSS before its home template so a deferred layout stays paired.
    for name, src in sorted(sources.items(), key=lambda item: item[0] != CSS):
        current = read_path(root, name)
        desired = git("show", REV + ":" + src)
        if reconcile_home and name == CSS:
            merged = desired + SITE_STYLE
            if current != merged:
                require(current is not None and hashlib.sha256(current).hexdigest() == REVIEWED_CSS_SHA256,
                        "El CSS actual difiere del que se revisó. Se conserva la versión publicada.")
                work[name] = (current, merged)
            continue
        if current == desired:
            continue
        if name == HOME_TEMPLATE and review is not None and CSS in review:
            require(current is not None, "Falta la plantilla de portada publicada.")
            review[name] = (current, desired)
            continue
        if current is not None and (integrated or {}).get(name) == hashlib.sha256(current).hexdigest():
            continue
        at_base = bool(git("ls-tree", BASE, "--", src))
        if current is None:
            require(not at_base, "Falta un archivo editorial que ya existía: " + name)
        else:
            history = git("log", "--format=%H", BASE + ".." + REV, "--", src).decode().splitlines()
            original = shipped_file(git, src) if at_base else None
            known = {git("show", rev + ":" + src) for rev in history if git("ls-tree", rev, "--", src)}
            if at_base:
                known.add(original)
            if current.replace(b"\r\n", b"\n") not in known:
                message = "Edición local que necesita revisión: " + name
                require(at_base and name.startswith(("themes/cabros/", "content/")), message)
                local = current
                crlf = False
                if name == CSS:
                    require(b"\0" not in current, "La hoja de estilo contiene datos binarios.")
                    local = current.replace(b"\r\n", b"\n")
                    crlf = b"\r\n" in current
                    if (crlf and b"\n" in current.replace(b"\r\n", b"")) or b"\r" in local:
                        if review is None:
                            raise RuntimeError(message + " (finales de línea mezclados)")
                        review[name] = (current, desired)
                        continue
                    if desired.endswith(b"\n") and local.startswith(desired):
                        # The complete target stylesheet already precedes local overrides.
                        continue
                    prefixes = [v for v in known if v.endswith(b"\n") and local.startswith(v)]
                    if prefixes:
                        original = max(prefixes, key=len)
                    elif hashlib.sha256(local).hexdigest() == "8df8caf0bbbf721bdb778efe6d0e840915bb63e10bac9607b8b8ca685007db2f":
                        original = git("show", "5d974dbf7ed11fedde8aaae3fef84ee7925f3963:" + src)
                with tempfile.TemporaryDirectory() as directory:
                    files = [Path(directory) / n for n in ("local", "base", "revival")]
                    for file, data in zip(files, (local, original, desired)):
                        file.write_bytes(data)
                    merge = subprocess.run(["git", "merge-file", "-p", *files], stdout=subprocess.PIPE)
                    if name == CSS and review is not None and 1 <= merge.returncode <= 127:
                        review[name] = (current, desired)
                        continue
                    require(merge.returncode == 0, message)
                    desired = merge.stdout.replace(b"\n", b"\r\n") if crlf else merge.stdout
                if desired == current:
                    continue
        work[name] = (current, desired)
    name = "config/PicoRobots.yml"
    existing = read_path(root, name)
    expected = b"PicoRobots:\n  enabled: true\n"
    require(existing is None or existing.replace(b"\r\n", b"\n") == expected,
            "Ya existe una configuración propia en " + name)
    for conf in (root / "config").glob("*.yml"):
        if conf.name != "PicoRobots.yml":
            require(not re.search(rb"(?im)^\s*['\"]?PicoRobots['\"]?\s*:", conf.read_bytes()),
                    "Revisar configuración PicoRobots existente en " + conf.name)
    if existing is None:
        work[name] = (None, expected)
    robots = read_path(root, "robots.txt")
    require(robots is not None, "Falta el robots.txt público esperado.")
    directive = b"Sitemap: https://pico.gks.es/sitemap.xml"
    if not re.search(rb"(?im)^sitemap:[ \t]*https://pico\.gks\.es/sitemap\.xml[ \t\r]*$", robots):
        work["robots.txt"] = (robots, robots + (b"" if robots.endswith(b"\n") else b"\n") + directive + b"\n")
    return work

def save_layout_review(backups, review):
    patch = b"".join(line for name, (live, target) in sorted(review.items())
                     for line in difflib.diff_bytes(difflib.unified_diff,
                         live.splitlines(keepends=True), target.splitlines(keepends=True),
                         ("publicado/" + name).encode(), ("revival/" + name).encode()))
    digest = hashlib.sha256(patch).hexdigest()[:16]
    path = backups / ("diseno-ceac40f-" + digest + ".diff")
    if not path.exists():
        with tempfile.NamedTemporaryFile(dir=backups, delete=False) as out:
            out.write(patch)
        os.replace(out.name, path)
    print("Diseño local conservado. Diferencia para revisar:", path, flush=True)

def mkdirs(directory):
    if directory.exists():
        return
    mkdirs(directory.parent)
    directory.mkdir(mode=0o755)
    owner = directory.parent.stat()
    os.chown(directory, owner.st_uid, owner.st_gid)
    directory.chmod(0o755)

def replace(root, name, old, new, original=None):
    require(read_path(root, name) == old, "El archivo cambió durante la operación: " + name)
    dst = root / name
    if new is None:
        dst.unlink()
        return
    mkdirs(dst.parent)
    meta = original or (dst.stat() if dst.exists() else None)
    owner = meta or dst.parent.stat()
    with tempfile.NamedTemporaryFile(dir=dst.parent, prefix=".pico-", delete=False) as out:
        temp = Path(out.name)
    try:
        temp.write_bytes(new)
        os.chown(temp, owner.st_uid, owner.st_gid)
        temp.chmod(stat.S_IMODE(meta.st_mode) if meta else 0o644)
        if original:
            os.utime(temp, ns=(original.st_atime_ns, original.st_mtime_ns))
        os.replace(temp, dst)
    finally:
        temp.unlink(missing_ok=True)

def public(path):
    url = HOST + path
    req = urllib.request.Request(url, headers={"Cache-Control": "no-cache", "User-Agent": "Pico-editorial-update"})
    with urllib.request.urlopen(req, timeout=15) as result:
        require(result.geturl() == url and result.status == 200, "Redirección o error en " + path)
        return result.headers.get_content_type(), result.read()

class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals = []

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "link" and "canonical" in fields.get("rel", "").lower().split():
            self.canonicals.append(fields.get("href"))

def verify(get, stage):
    pages = ["/", "/?es", "/?instalar", "/?en%2Finstall", "/?instalar%2Fcoolify", "/?en%2Finstall%2Fcoolify"]
    for path in pages + (["/?hola"] if (stage / "content/hola.md").is_file() else []):
        mime, html = get(path)
        parsed = PageLinks()
        parsed.feed(html.decode("utf-8"))
        require(mime == "text/html" and (path == "/?hola" or b"<h1" in html.lower()) and parsed.canonicals == [HOST + path],
                "Página o URL canónica incorrecta: " + path)
    for asset in ["themes/cabros/appearance.js", "themes/cabros/style.css"]:
        require(get("/" + asset)[1] == (stage / asset).read_bytes(), "El tema servido difiere del candidato: " + asset)
    mime, data = get("/llms.txt")
    require(mime == "text/plain" and data == (stage / "llms.txt").read_bytes(), "El llms.txt recibido no coincide con GitHub.")
    mime, data = get("/sitemap.xml")
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    xml = ET.fromstring(data)
    urls = [elem.text or "" for elem in xml.findall(ns + "url/" + ns + "loc")]
    require(mime == "application/xml" and xml.tag == ns + "urlset"
            and {HOST + "/", HOST + "/?es", HOST + "/?en%2Finstall"} <= set(urls)
            and all(url.startswith(HOST + "/") for url in urls), "Sitemap sin las URL canónicas EN/ES esperadas.")
    mime, data = get("/robots.txt")
    require(mime == "text/plain" and re.search(rb"(?im)^sitemap:[ \t]*https://pico\.gks\.es/sitemap\.xml[ \t\r]*$", data),
            "El robots.txt público no anuncia el sitemap.")
    return len(urls)

def rehearse(stage, info):
    php = """$p=$argv[1];$c=stream_context_create(['http'=>['header'=>"Host: pico.gks.es\\r\\n",'ignore_errors'=>true]]);
$d=file_get_contents('http://127.0.0.1:8080'.$p,false,$c);$t='';
foreach($http_response_header??[] as $h){if(stripos($h,'Content-Type:')===0)$t=trim(explode(';',substr($h,13))[0]);}
if(!preg_match('~^HTTP/\\S+ 200 ~',$http_response_header[0]??''))exit(1);echo $t,"\\n",$d;"""
    args = ["docker", "run", "-d", "--network", "none", "--read-only", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--user", "33:33",
            "--tmpfs", "/tmp:rw,noexec,nosuid,size=16m,mode=1777"]
    for directory in ["/var/run/apache2", "/var/lock/apache2"]:
        args += ["--tmpfs", directory + ":rw,noexec,nosuid,size=8m,uid=33,gid=33,mode=0755"]
    cid = run(*args, "--mount", "type=bind,src=" + str(stage) + ",dst=/var/www/html,readonly", info["Image"]).decode().strip()
    def get(path):
        reply = run("docker", "exec", cid, "php", "-r", php, path)
        mime, data = reply.split(b"\n", 1)
        return mime.decode(), data
    try:
        for _ in range(20):
            probe = subprocess.run(["docker", "exec", cid, "php", "/usr/local/bin/pico-healthcheck.php"],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if probe.returncode == 0:
                break
            time.sleep(1)
        return verify(get, stage)
    finally:
        subprocess.run(["docker", "rm", "-f", cid], check=True, stdout=subprocess.DEVNULL)

def main(site, backups, keep_layout=False, reconcile_home=False):
    require(os.geteuid() == 0, "Ejecutar en el terminal del servidor como root.")
    for tool in ("git", "docker", "cp", "tar"):
        require(shutil.which(tool), "Falta el comando " + tool)
    require(site.is_absolute() and backups.is_absolute() and backups.resolve() == backups
            and backups != site and site not in backups.parents, "Indica rutas absolutas y una carpeta de copias externa al sitio.")
    info = container(site)
    backups.mkdir(mode=0o700, exist_ok=True)
    with (backups / ".pico-update.lock").open("a") as lock, tempfile.TemporaryDirectory() as tmp:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        repo = Path(tmp) / "source.git"
        run("git", "init", "--bare", "-q", str(repo))
        run("git", "-C", str(repo), "fetch", "--quiet", "--no-tags", REPO, "refs/heads/revival")
        run("git", "-C", str(repo), "merge-base", "--is-ancestor", REV, "FETCH_HEAD")
        for baseline in (BASE, THEME_SYNC):
            run("git", "-C", str(repo), "merge-base", "--is-ancestor", baseline, REV)
        receipt = backups / ("editorial-" + REV + ".json")
        previous = json.loads(receipt.read_text()) if receipt.is_file() else {}
        review = {}
        work = plan(site, repo, previous, review if keep_layout else None, reconcile_home)
        if reconcile_home:
            require(set(work) <= {CSS}, "Hay otros cambios pendientes. Revisarlos antes de conciliar la portada.")
        status = "PICO OK"
        if review:
            save_layout_review(backups, review)
            status = "PICO PARCIAL (diseño local conservado)"
        if not work:
            count = verify(public, site)
            print(f"{status} · sin cambios nuevos · {count} URL en el sitemap · llms.txt verificado.")
            return
        hold = Path(tempfile.mkdtemp(prefix="revival-ceac40f-", dir=backups))
        archive = hold / "site.tar.gz"
        run("tar", "-czpf", str(archive), "-C", str(site), ".")
        run("tar", "-dzf", str(archive), "-C", str(site))
        print("Copia verificada:", archive, flush=True)
        stage = Path(tmp) / "candidate"
        run("cp", "-a", str(site), str(stage))
        for name, (old, new) in work.items():
            replace(stage, name, old, new)
        rehearse(stage, info)
        require(container(site)["Id"] == info["Id"], "El contenedor de producción cambió durante el ensayo.")
        for name, (live, _) in review.items():
            require(read_path(stage, name) == live and read_path(site, name) == live, "El diseño cambió durante el ensayo: " + name)
        changed = []
        dirs = {d for n in work for d in (site / n).parents if site in d.parents and not d.exists()}
        try:
            for name, (old, new) in work.items():
                meta = (site / name).stat() if old is not None else None
                replace(site, name, old, new)
                changed.append((name, old, new, meta))
            count = verify(public, stage)
            for name, old, new, meta in changed:
                previous[name] = hashlib.sha256(new).hexdigest()
            with tempfile.NamedTemporaryFile(mode="w", dir=backups, delete=False) as out:
                json.dump(previous, out, sort_keys=True)
            os.replace(out.name, receipt)
        except BaseException:
            for name, old, new, meta in reversed(changed):
                replace(site, name, new, old, meta)
            for directory in sorted(dirs, key=lambda p: len(p.parts), reverse=True):
                if directory.is_dir() and not any(directory.iterdir()):
                    directory.rmdir()
            print("Cambios de esta ejecución revertidos. Copia:", archive, flush=True)
            raise
        print(f"{status} · ceac40f · {len(changed)} archivos actualizados · {count} URL en el sitemap · llms.txt verificado.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="Carpeta editorial montada en /var/www/html")
    parser.add_argument("backups", type=Path, help="Carpeta privada de copias en el host")
    design = parser.add_mutually_exclusive_group()
    design.add_argument("--conservar-diseno-en-conflicto", action="store_true",
                        help="Si el CSS tiene un conflicto, conserva el CSS y la plantilla de portada, guarda sus diferencias y aplica el resto.")
    design.add_argument("--conciliar-portada", action="store_true",
                        help="Aplica solo la conciliación del CSS revisado y conserva los ajustes de la portada publicada.")
    args = parser.parse_args()
    main(args.site, args.backups, args.conservar_diseno_en_conflicto, args.conciliar_portada)
