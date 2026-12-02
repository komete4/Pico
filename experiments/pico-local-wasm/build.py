#!/usr/bin/env python3
"""Build the private full-package PHP-WASM spike; no release/upload. MIT."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
NATIVE_SHA = 'd7b859648a19dc108c164652e0559ae23f7468f5bb223bb1d54b7a75d726f811'
NODE_SHA = '57f71ab3652e797d84acddc79c81cc9ff1c6ddb2a1974cdb83f00fee9bff4c73'
NAME = 'pico-local-wasm-INTERNAL-windows-x64.zip'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def safe(zipped,prefix):
    seen=set()
    for item in zipped.infolist():
        p=PurePosixPath(item.filename)
        assert p.parts[0]==prefix and not p.is_absolute() and '..' not in p.parts
        assert '\\' not in item.filename and ':' not in item.filename and item.filename not in seen
        seen.add(item.filename)
        assert stat.S_IFMT(item.external_attr>>16) in (0,stat.S_IFREG,stat.S_IFDIR)


def main(args):
    assert args.internal_only, 'No public package mode'
    output=Path(args.output).resolve()
    assert not output.exists(), 'Choose a new private output'
    native=Path(args.native); node=Path(args.node_zip)
    assert sha(native)==NATIVE_SHA and sha(node)==NODE_SHA, 'Input checksum mismatch before extraction'
    lock=json.loads((HERE/'package-lock.json').read_text(encoding='utf-8'))
    for name in ('node','universal','node-8-4'):
        assert lock['packages']['node_modules/@php-wasm/'+name]['version']=='3.1.67'
        assert json.loads((HERE/'node_modules/@php-wasm'/name/'package.json').read_text(encoding='utf-8'))['version']=='3.1.67'
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
    dirty=bool(subprocess.check_output(['git','status','--porcelain=v1'],cwd=REPO,text=True).strip())
    if dirty and not args.allow_dirty: raise SystemExit('Commit recipe first or explicitly use --allow-dirty for development')
    with tempfile.TemporaryDirectory(prefix='pico-wasm-build-') as tmp:
        stage=Path(tmp)/'Pico WASM interno'; web=stage/'web'; app=stage/'runtime/app'
        web.mkdir(parents=True); app.mkdir(parents=True)
        with zipfile.ZipFile(native) as zipped:
            safe(zipped,'pico')
            original={PurePosixPath(x.filename).relative_to('pico').as_posix():hashlib.sha256(zipped.read(x)).hexdigest()
                for x in zipped.infolist() if not x.is_dir()}
            for item in zipped.infolist():
                path=web.joinpath(*PurePosixPath(item.filename).parts[1:])
                if item.is_dir(): path.mkdir(parents=True,exist_ok=True)
                else:
                    path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(zipped.read(item))
        config=web/'config/config.yml'
        config.write_bytes(re.sub(rb'(?m)^base_url:[^\r\n]*',b'base_url: http://127.0.0.1:8151/',config.read_bytes()))
        native_manifest=json.loads((web/'build-manifest.json').read_text(encoding='utf-8'))
        assert native_manifest['source_commit']=='1c9f353265ce14dcf42542e1afa43c612c9d66a1' and len(native_manifest['dependencies'])==7
        web_hashes={p.relative_to(web).as_posix():sha(p) for p in web.rglob('*') if p.is_file()}
        assert set(web_hashes)==set(original) and [p for p in original if original[p]!=web_hashes[p]]==['config/config.yml']
        with zipfile.ZipFile(node) as zipped:
            safe(zipped,'node-v24.19.0-win-x64')
            for name in ('node.exe','LICENSE','README.md'):
                (stage/'runtime'/name).write_bytes(zipped.read('node-v24.19.0-win-x64/'+name))
        # Full npm installation retained deliberately: no untested dependency
        # pruning or custom PHP compilation hidden in this size comparison.
        shutil.copytree(HERE/'node_modules',app/'node_modules',ignore=shutil.ignore_patterns('.package-lock.json'))
        for name in ('server.mjs','package.json','package-lock.json'):
            (app/name).write_bytes((HERE/name).read_bytes().replace(b'\r\n',b'\n'))
        for name in ('Iniciar Pico.cmd','Start Pico.cmd'):
            (stage/name).write_bytes((HERE/name).read_bytes().replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))
        (stage/'LEEME.txt').write_bytes((HERE/'LEEME.txt').read_bytes().replace(b'\r\n',b'\n'))
        (stage/'INTERNAL-ONLY.txt').write_text('Private time-boxed experiment. Not approved for redistribution. No clean Windows/CRT-independence acceptance.\n',encoding='utf-8')
        files={p.relative_to(stage).as_posix():sha(p) for p in sorted(stage.rglob('*')) if p.is_file()}
        manifest={'status':'private PHP-WASM spike, not a public release','source_commit':commit,'source_dirty':dirty,
            'php_wasm_package':'3.1.67','php_version_observed':'8.4.28','node':'24.19.0 x64 ABI137',
            'inputs_sha256':{'native':NATIVE_SHA,'node_zip':NODE_SHA},'files_sha256':files,
            'native_web_change':'Only initial base_url; core, native theme, plugins and seven libraries unchanged',
            'license_status':'Review pending; see experiment report. No redistribution clearance claimed.'}
        data=(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n').encode()
        (stage/'manifest.json').write_bytes(data)
        output.mkdir(parents=True)
        archive=output/NAME
        with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as zipped:
            for path in sorted(stage.rglob('*')):
                name=(PurePosixPath(stage.name)/path.relative_to(stage).as_posix()).as_posix()
                entry=zipfile.ZipInfo(name+('/' if path.is_dir() else ''),(2026,12,2,0,0,0))
                entry.create_system=3; entry.external_attr=((stat.S_IFDIR|0o755) if path.is_dir() else (stat.S_IFREG|0o644))<<16
                if path.is_dir(): entry.external_attr|=0x10
                entry.compress_type=zipfile.ZIP_DEFLATED
                zipped.writestr(entry,b'' if path.is_dir() else path.read_bytes(),compresslevel=9)
        (output/'manifest.json').write_bytes(data)
        (output/'SHA256SUMS').write_text(f'{sha(archive)}  {NAME}\n{sha(output/"manifest.json")}  manifest.json\n',encoding='ascii',newline='\n')
        print(json.dumps({'archive':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,
            'extracted_files':len(files)+1,'extracted_bytes':sum(p.stat().st_size for p in stage.rglob('*') if p.is_file()),
            'source_commit':commit,'source_dirty':dirty},indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--native',required=True);p.add_argument('--node-zip',required=True);p.add_argument('--output',required=True)
    p.add_argument('--internal-only',action='store_true',required=True);p.add_argument('--allow-dirty',action='store_true')
    main(p.parse_args())
