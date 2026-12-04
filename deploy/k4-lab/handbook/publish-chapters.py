#!/usr/bin/env python3
"""Publish eight reviewed Pico Lab handbook chapters. Requires Python 3.9+ and Git."""
import argparse
from contextlib import contextmanager
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile
import time
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen


BASE = "1c9f353265ce14dcf42542e1afa43c612c9d66a1"
CHAPTERS = {
    "referencia/plugins": "Extensiones disponibles en revival",
    "en/reference/plugins": "Extensions available on revival",
    "referencia/seo": "Sitemap e índice editorial",
    "en/reference/seo": "Sitemap and editorial index",
    "cuaderno": "Del 1 al 4 de diciembre de 2026",
    "en/journal": "1–4 December 2026",
    "proyecto": "Probar la beta pública",
    "en/project": "Trying the public beta",
}
LIVE = Path("/srv/pico-lab/site-editorial/pico")
ORIGIN = "https://pico.gks.es/"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def read_chapter(site, chapter):
    path = site / "content" / (chapter + ".md")
    require(path == path.resolve() and path.is_file(), f"Missing or symlinked chapter: {path}")
    return path, path.read_bytes()


def normalize(data):
    return data.replace(b"\r\n", b"\n")


def text_key(value):
    return " ".join(value.split()).casefold()


def plan(repo, revision, site):
    require(re.fullmatch(r"[a-f0-9]{40}", revision), "Supply the full documentation merge SHA")
    require(git(repo, "rev-parse", revision + "^{commit}").decode().strip() == revision, "Unknown commit")
    subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", BASE, revision], check=True)
    subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", revision, "refs/remotes/origin/revival"], check=True)
    work = []
    for chapter in CHAPTERS:
        relative = "demo-site/content/" + chapter + ".md"
        previous = git(repo, "show", BASE + ":" + relative)
        desired = git(repo, "show", revision + ":" + relative)
        path, current = read_chapter(site, chapter)
        require(normalize(current) in (previous, desired), f"Owner modification or unexpected baseline: {path}")
        require(previous != desired, f"Revision does not contain a chapter update: {chapter}")
        # Keep the existing file's normal LF or CRLF convention.
        if b"\r\n" in current:
            require(b"\n" not in current.replace(b"\r\n", b""), f"Mixed line endings: {path}")
            output = desired.replace(b"\n", b"\r\n")
        else:
            output = desired
        title = re.search(rb"(?m)^Title: (.+)$", desired)
        require(title, f"No title in {relative}")
        marker = CHAPTERS[chapter]
        require("## " + marker in desired.decode().replace("`", "").splitlines(), f"Missing revised heading: {chapter}")
        work.append((chapter, path, current, output, text_key(title.group(1).decode()), marker))
    return work


class PageText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title, self.headings, self.heading = [], [], []
        self.in_title = self.in_heading = False

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.in_title = True
        if tag == "h2":
            self.in_heading, self.heading = True, []

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "h2":
            self.headings.append(text_key("".join(self.heading)))
            self.in_heading = False

    def handle_data(self, data):
        if self.in_heading:
            self.heading.append(data)
        if self.in_title:
            self.title.append(data)


def verify_web(work, origin):
    for chapter, path, _, desired, title, heading in work:
        require(path.resolve() == path and path.read_bytes() == desired, f"Disk mismatch: {chapter}")
        url = origin + "?" + quote(chapter, safe="")
        for attempt in range(3):
            try:
                request = Request(url, headers={"Cache-Control": "no-cache", "User-Agent": "Pico-Lab-release-check"})
                with urlopen(request, timeout=12) as result:
                    require(result.status == 200 and result.headers.get_content_type() == "text/html", url)
                    require(urlsplit(result.url).netloc == urlsplit(origin).netloc, f"External redirect: {url}")
                    page = PageText()
                    page.feed(result.read().decode("utf-8"))
                require(title in text_key(" ".join(page.title)), f"Unexpected title: {url}")
                require(text_key(heading) in page.headings, f"Previous or unexpected edition: {url}")
                print("Verified", url)
                break
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(2)


def replace_file(path, expected, updated):
    require(path.resolve() == path and path.read_bytes() == expected, f"Concurrent edit: {path}")
    metadata = path.stat()
    fd, name = tempfile.mkstemp(prefix=".chapter-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(updated)
            stream.flush()
            os.fsync(stream.fileno())
        if hasattr(os, "chown"):
            os.chown(name, metadata.st_uid, metadata.st_gid)
        os.chmod(name, stat.S_IMODE(metadata.st_mode))
        require(path.resolve() == path and path.read_bytes() == expected, f"Concurrent edit: {path}")
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


@contextmanager
def locked(backups):
    import fcntl  # Host operations run on Linux K4.
    backups.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (backups / ".pico-update.lock").open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        yield


def rollback(site, receipt, applied=None):
    record = json.loads((receipt / "manifest.json").read_text())
    require(record["site"] == str(site), "Backup belongs to a different site")
    restore = []
    for chapter, hashes in record["changed"].items():
        if applied is not None and chapter not in applied:
            continue
        require(chapter in CHAPTERS, "Unknown backup member")
        path, current = read_chapter(site, chapter)
        original = (receipt / (chapter.replace("/", "--") + ".md")).read_bytes()
        require(digest(original) == hashes["before"], f"Damaged backup: {chapter}")
        require(digest(current) in (hashes["before"], hashes["after"]), f"Changed since publication: {chapter}")
        if current != original:
            restore.append((path, current, original))
    for path, current, original in reversed(restore):
        replace_file(path, current, original)
    print("Restored chapters:", len(restore))


def publish(work, site, backups, revision, origin):
    changed = [entry for entry in work if entry[2] != entry[3]]
    if not changed:
        verify_web(work, origin)
        return
    receipt = Path(tempfile.mkdtemp(prefix="chapters-" + revision[:10] + "-", dir=backups))
    record = {"site": str(site), "revision": revision, "changed": {}}
    for chapter, _, original, desired, _, _ in changed:
        (receipt / (chapter.replace("/", "--") + ".md")).write_bytes(original)
        record["changed"][chapter] = {"before": digest(original), "after": digest(desired)}
    (receipt / "manifest.json").write_text(json.dumps(record, indent=2))
    print("Rollback directory:", receipt, flush=True)
    applied = []
    try:
        for chapter, path, original, desired, _, _ in changed:
            replace_file(path, original, desired)
            applied.append(chapter)
        verify_web(work, origin)
    except BaseException:
        rollback(site, receipt, applied)
        raise


def verify_mount(site):
    ids = subprocess.check_output(["docker", "ps", "-q", "--filter", "label=coolify.serviceName"]).split()
    require(ids, "No active Coolify services")
    # Query only routing labels and mounts, not the containers' environment.
    matches = []
    for identifier in ids:
        fields = subprocess.check_output(["docker", "inspect", "-f",
            "{{json .Config.Labels}}\n{{json .Mounts}}", identifier.decode()]).decode().splitlines()
        labels, mounts = map(json.loads, fields)
        if any((k.startswith("traefik.http.routers.") and k.endswith(".rule") and "Host(`pico.gks.es`)" in v)
               or (re.fullmatch(r"caddy(?:_[0-9]+)?", k) and v == ORIGIN.rstrip("/")) for k, v in labels.items()):
            matches.append([m for m in mounts if m["Destination"] == "/var/www/html"])
    require(len(matches) == 1 and len(matches[0]) == 1, "The active Pico Lab resource is ambiguous")
    mount = matches[0][0]
    require(mount["Type"] == "bind" and not mount["RW"] and mount["Source"] == str(site), "Unexpected live bind mount")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "apply", "rollback"))
    parser.add_argument("--site", type=Path, default=LIVE)
    parser.add_argument("--repo", type=Path)
    parser.add_argument("--revision")
    parser.add_argument("--backups", type=Path, default=Path("/srv/pico-lab/backups"))
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    site, backups = args.site.absolute(), args.backups.absolute()
    require(site == site.resolve() and site.is_dir(), "Invalid site path")
    require(backups == backups.resolve() and site not in (backups, *backups.parents), "Use backups outside the site")
    if args.action == "plan":
        require(args.repo and args.revision, "Plan needs --repo and --revision")
        for chapter, _, current, desired, _, _ in plan(args.repo, args.revision, site):
            print("update" if current != desired else "already current", chapter)
        return
    require(site == LIVE, "Apply and rollback are restricted to the registered Pico Lab editorial path")
    verify_mount(site)
    with locked(backups):
        if args.action == "rollback":
            require(args.receipt and args.receipt.resolve() == args.receipt and args.receipt.parent == backups, "Invalid receipt")
            rollback(site, args.receipt)
        else:
            require(args.repo and args.revision, "Apply needs --repo and --revision")
            work = plan(args.repo, args.revision, site)
            publish(work, site, backups, args.revision, ORIGIN)


if __name__ == "__main__":
    main()
