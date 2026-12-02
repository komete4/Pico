#!/usr/bin/env python3
"""Verify the actual public lightweight ZIP, licenses and provenance. MIT."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('local_builder',ROOT/'scripts/build-local.py')
builder=importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)
sha=lambda b:hashlib.sha256(b).hexdigest()


def main(args):
    archive=Path(args.archive)
    assert sha(archive.read_bytes())==args.sha256
    output=Path(args.output);assert not output.exists()
    with builder.safe_zip(archive,'Pico Local') as zipped:
        files={PurePosixPath(x.filename).relative_to('Pico Local').as_posix():zipped.read(x)
            for x in zipped.infolist() if not x.is_dir()}
    m=json.loads(files['manifest.json'])
    assert m['source_commit']==args.commit and m['source_dirty'] is False
    assert m['status']=='experimental public lightweight package' and m['internal_only'] is False
    assert m['public_redistribution_enabled'] is True and m['pico_local_version']=='0.1.0-alpha.1'
    assert m['php_binaries_bundled'] is False and m['microsoft_binaries_bundled'] is False
    assert m['runtime_profile']['mode_approved_for_publication'] is True
    assert m['runtime_profile']['initial_setup']=='automatic-on-start'
    assert {name:sha(data) for name,data in files.items() if name!='manifest.json'}==m['files_sha256']
    assert 'INTERNAL-ONLY.txt' not in files
    assert not any(name.lower().endswith(('.exe','.dll','.msi','.cab','.node','.wasm'))
        or data.startswith((b'MZ',b'\x7fELF')) for name,data in files.items())
    assert 'candidate' not in archive.name.lower() and 'internal' not in archive.name.lower()
    for guide in ('START.md','LEEME.md'):
        assert b'0.1.0-alpha.1' in files[guide] and b'14.44.35211.0' in files[guide]
        assert b'not approved for publication' not in files[guide].lower()
    licenses=['LICENSE.md','NOTICE.md','web/LICENSE.md','web/vendor/composer/LICENSE',
        'web/vendor/erusev/parsedown/LICENSE.txt','web/vendor/erusev/parsedown-extra/LICENSE.txt',
        'web/vendor/symfony/yaml/LICENSE','web/vendor/symfony/deprecation-contracts/LICENSE',
        'web/vendor/symfony/polyfill-ctype/LICENSE','web/vendor/symfony/polyfill-mbstring/LICENSE',
        'web/vendor/twig/twig/LICENSE']
    assert all(name in files and files[name] for name in licenses)
    assert files['LICENSE.md']==files['web/LICENSE.md']
    assert m['official_runtime_input']['archive_url']=='https://downloads.php.net/~windows/releases/php-8.4.28-nts-Win32-vs17-x64.zip'
    assert m['official_runtime_input']['archive_sha256']=='c1f9280588b7b6ad7b518969022f0b0175f106fab9d0639ad0e4ce7cd47ac1ed'
    native=json.loads(files['web/build-manifest.json'])
    assert native['source_commit']==builder.NATIVE_COMMIT and len(native['dependencies'])==7
    original=native['files_sha256']
    changed=[name for name,value in original.items() if sha(files['web/'+name])!=value]
    assert changed==['config/config.yml']
    result={'status':'pass','archive':archive.name,'archive_sha256':args.sha256,'source_commit':args.commit,
        'public_package_files':len(files),'no_php_microsoft_node_wasm_binaries':True,
        'licenses_present':licenses,'native_libraries':7,'native_source':builder.NATIVE_COMMIT,
        'native_changed_files':changed,'full_manifest_verified':True,
        'scope':'Original unprepared lightweight ZIP only; not redistribution approval for downloaded PHP/CRT.'}
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(result))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('archive','sha256','commit','output'):p.add_argument('--'+name,required=True)
    main(p.parse_args())
