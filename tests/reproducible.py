#!/usr/bin/env python3
"""Two real builds must be identical even when an ignored local file contains a secret. MIT."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def main(args):
    sentinel = ROOT / "distribution/site/themes/default/Thumbs.db"
    if sentinel.exists() or sentinel.is_symlink():
        raise SystemExit("Refusing to overwrite an existing local Thumbs.db")
    secret = b"PICO_BUILD_IGNORED_SECRET_8fbcda255689431da0bcefb47f6bed73"
    builder = [sys.executable, str(ROOT / "scripts/build-dist.py"), "--php", args.php,
               "--composer", args.composer]
    if args.allow_dirty:
        builder.append("--allow-dirty")
    try:
        with tempfile.TemporaryDirectory(prefix="pico-repeatability-") as temp:
            first, second = Path(temp) / "first", Path(temp) / "second"
            subprocess.run(builder + ["--output", str(first)], cwd=ROOT, check=True)
            sentinel.write_bytes(secret)
            subprocess.run(["git", "check-ignore", "--quiet", str(sentinel.relative_to(ROOT))], cwd=ROOT, check=True)
            subprocess.run(builder + ["--output", str(second)], cwd=ROOT, check=True)
            for name in ("pico-revival-candidate.zip", "pico-revival-candidate.tar.gz"):
                before = hashlib.sha256((first / name).read_bytes()).hexdigest()
                after = hashlib.sha256((second / name).read_bytes()).hexdigest()
                if before != after:
                    raise RuntimeError(name + " changed after adding an ignored local file")
            with zipfile.ZipFile(second / "pico-revival-candidate.zip") as archive:
                for member in archive.infolist():
                    if member.filename.endswith("Thumbs.db") or secret in archive.read(member):
                        raise RuntimeError("Ignored local secret entered the installation archive")
    finally:
        sentinel.unlink(missing_ok=True)
    print("PASS two ZIP/tar builds are identical; ignored local secret excluded")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--php", default="php")
    parser.add_argument("--composer", default="composer")
    parser.add_argument("--allow-dirty", action="store_true", help="Exercise a marked development build")
    main(parser.parse_args())
