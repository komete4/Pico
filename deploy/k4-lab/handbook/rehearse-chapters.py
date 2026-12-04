#!/usr/bin/env python3
"""Rehearse against the published website ZIP and real PHP without contacting K4."""
import argparse
from email.message import Message
from importlib.util import module_from_spec, spec_from_file_location
from io import BytesIO
from pathlib import Path
import subprocess
import tempfile
from urllib.parse import urlsplit
import zipfile


spec = spec_from_file_location("chapters", Path(__file__).with_name("publish-chapters.py"))
chapters = module_from_spec(spec)
spec.loader.exec_module(chapters)


class Response(BytesIO):
    status = 200

    def __init__(self, url, body):
        super().__init__(body)
        self.url = url
        self.headers = Message()
        self.headers["content-type"] = "text/html; charset=UTF-8"


def run(repo, revision, archive, php):
    expected_zip = "942f11353b7e45335d3ef65148f26c59a0ffb50f174d80dfb25e1ca9a9c8e11a"
    assert chapters.digest(archive.read_bytes()) == expected_zip, "Expected the published bilingual website ZIP"
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary).resolve()
        with zipfile.ZipFile(archive) as package:
            package.extractall(root)
        site, backups = root / "pico", root / "backups"
        backups.mkdir()
        extra, home = site / "content/hola.md", site / "themes/cabros/home.twig"
        extra.write_bytes(b"Owner page")
        style = home.read_bytes() + b"\n{# Owner design #}\n"
        home.write_bytes(style)

        def plan():
            return chapters.plan(repo, revision, site)

        original = plan()
        assert len(original) == 8 and all(x[2] != x[3] for x in original)
        php_entry = '''$_SERVER["REQUEST_URI"]="/?".$argv[1]; $_SERVER["QUERY_STRING"]=$argv[1];
        $_SERVER["SCRIPT_NAME"]="/index.php"; $_SERVER["REQUEST_METHOD"]="GET";
        $_SERVER["HTTP_HOST"]="pico.gks.es"; $_SERVER["HTTPS"]="on";
        require "index.php"; if($pico->is404Content()) exit(3);'''

        def render(request, timeout):
            route = urlsplit(request.full_url).query
            body = subprocess.check_output([php, "-r", php_entry, "--", route], cwd=site)
            return Response(request.full_url, body)

        chapters.urlopen = render
        chapters.publish(original, site, backups, revision, chapters.ORIGIN)
        repeated = plan()
        assert all(x[2] == x[3] for x in repeated)
        chapters.publish(repeated, site, backups, revision, chapters.ORIGIN)
        assert len(list(backups.iterdir())) == 1
        print("PASS: eight localized titles and revised headings rendered by PHP; repeat was idempotent.")
        chapters.rollback(site, next(backups.iterdir()))
        assert all(x[1].read_bytes() == x[2] for x in original)
        path, initial = original[0][1:3]
        path.write_bytes(initial + b"\nOwner edit.\n")
        try:
            plan()
            raise AssertionError("Owner drift was missed")
        except ValueError as error:
            assert "Owner modification" in str(error)
        path.write_bytes(initial)
        chapters.urlopen = lambda req, timeout: Response(req.full_url, b"<title>Old edition</title>")
        chapters.time.sleep = lambda seconds: None
        try:
            chapters.publish(plan(), site, backups, revision, chapters.ORIGIN)
            raise AssertionError("Stale response was missed")
        except ValueError as error:
            assert "Unexpected title" in str(error)
        assert all(x[1].read_bytes() == x[2] for x in original)
        assert home.read_bytes() == style and extra.read_bytes() == b"Owner page"
        print("PASS: manual rollback, drift refusal, automatic rollback after stale output, owner data intact.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--php", default="php")
    args = parser.parse_args()
    run(args.repo, args.revision, args.archive, args.php)
