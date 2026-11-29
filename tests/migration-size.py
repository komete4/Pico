#!/usr/bin/env python3
"""Measure candidate pruning scenarios without changing the installation. MIT."""
import argparse
import gzip
import io
import json
from pathlib import Path
import tarfile
import time
import zipfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--package", default="dist/pico")
parser.add_argument("--output", default="artifacts/migration-size-analysis.json")
args = parser.parse_args()
root = Path(args.package)
manifest = json.loads((root / "build-manifest.json").read_text())
epoch = manifest["source_date_epoch"]
files = {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}
directories = [p.relative_to(root).as_posix() for p in sorted(root.rglob("*")) if p.is_dir()]
docnames = {"README.md", "README.rst", "CHANGELOG.md", "CHANGELOG", ".gitignore"}
scenarios = {}
for mode in ("unmodified", "without_vendor_bin", "without_vendor_bin_and_docs"):
    removed = {k for k in files if (mode != "unmodified" and k.startswith("vendor/bin/"))
               or (mode == "without_vendor_bin_and_docs" and k.startswith("vendor/") and Path(k).name in docnames)}
    selected = {k: v for k, v in files.items() if k not in removed}
    entries = {"pico": None}
    entries.update({"pico/" + k: None for k in directories if not (mode != "unmodified" and k == "vendor/bin")})
    entries.update({"pico/" + k: v for k, v in selected.items()})
    zipped, tarred = io.BytesIO(), io.BytesIO()
    with zipfile.ZipFile(zipped, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(name + ("/" if data is None else ""), time.gmtime(max(epoch, 315532800))[:6])
            info.create_system = 3
            info.external_attr = ((0o40755 if data is None else 0o100644) << 16)
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, b"" if data is None else data, compresslevel=9)
    with gzip.GzipFile(filename="", mode="wb", fileobj=tarred, mtime=epoch, compresslevel=9) as compressed:
        with tarfile.open(fileobj=compressed, mode="w", format=tarfile.USTAR_FORMAT) as archive:
            for name, data in sorted(entries.items()):
                info = tarfile.TarInfo(name)
                info.type = tarfile.DIRTYPE if data is None else tarfile.REGTYPE
                info.mode, info.mtime = (0o755 if data is None else 0o644), epoch
                info.size = 0 if data is None else len(data)
                archive.addfile(info, None if data is None else io.BytesIO(data))
    scenarios[mode] = {"files": len(selected), "extracted_bytes": sum(map(len, selected.values())),
                       "zip_bytes": len(zipped.getvalue()), "tar_gz_bytes": len(tarred.getvalue()),
                       "removed": {k: len(files[k]) for k in sorted(removed)}}
result = {
    "source_commit": manifest["source_commit"], "source_dirty": manifest.get("source_dirty"),
    "scope": "Installed package bytes unchanged. ZIP9/USTAR+gzip9 with canonical POSIX path order match Mission 002 build policy. Mission 001 Windows tar ordering differed. Manifest bytes held fixed to isolate pruning; a real build regenerates them.",
    "scenarios": scenarios,
    "retained_licenses": {k: len(v) for k, v in files.items() if Path(k).name.upper().startswith(("LICENSE", "COPYING", "NOTICE"))},
    "recommendation": "Remove only vendor/bin for runtime simplicity and OS-independent archives; retain package manifests, documentation and every license.",
}
output = Path(args.output)
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({k: {x: y for x, y in v.items() if x != "removed"} for k, v in scenarios.items()}, indent=2))
