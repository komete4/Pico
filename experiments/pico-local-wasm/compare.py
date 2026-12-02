#!/usr/bin/env python3
"""Private Windows spike: identical native Pico web, two HTTP adapters. MIT."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import socket
import stat
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

REFERENCE_SHA = 'b90293aa97d7f5ba99f05e53b2adf4478d717bd514e800f5612be268842abfc4'
NATIVE_SHA = 'd7b859648a19dc108c164652e0559ae23f7468f5bb223bb1d54b7a75d726f811'
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
inventory = lambda root: {p.relative_to(root).as_posix(): sha(p) for p in sorted(root.rglob('*')) if p.is_file()}


def main(args):
    assert os.name == 'nt', 'This experiment requires actual Windows'
    source = Path(args.reference).resolve()
    assert sha(source) == REFERENCE_SHA, 'Keep the reference ZIP unchanged'
    output = Path(args.output).resolve()
    assert not output.exists(), 'Choose a new private evidence directory'
    output.mkdir(parents=True)
    url = f'http://127.0.0.1:{args.port}/'
    with socket.socket() as check:
        check.bind(('127.0.0.1', args.port))
    ps = str(Path(os.environ['SystemRoot']) / 'System32/WindowsPowerShell/v1.0/powershell.exe')
    env = os.environ.copy()
    env.update(PATH=str(Path(os.environ['SystemRoot']) / 'System32'), PHPRC='Z:\\Pico-no-ini', PHP_INI_SCAN_DIR='Z:\\Pico-no-ini')
    admin = subprocess.check_output([ps, '-NoProfile', '-Command', '[Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)'], env=env, text=True).strip()
    assert admin == 'False'
    reference = output / 'Referencia PHP á'
    reference.mkdir()
    with zipfile.ZipFile(source) as zipped:
        for item in zipped.infolist():
            path = PurePosixPath(item.filename)
            assert path.parts[0] == 'Pico Local' and not path.is_absolute() and '..' not in path.parts
            assert '\\' not in item.filename and ':' not in item.filename
            assert stat.S_IFMT(item.external_attr >> 16) in (0, stat.S_IFREG, stat.S_IFDIR)
        zipped.extractall(reference)
    reference /= 'Pico Local'
    manifest = json.loads((reference / 'manifest.json').read_text(encoding='utf-8-sig'))
    assert manifest['inputs']['native']['sha256'] == NATIVE_SHA
    assert inventory(reference) == dict(manifest['files_sha256'], **{'manifest.json':sha(reference/'manifest.json')})
    prepared = subprocess.run([ps, '-NoProfile', '-ExecutionPolicy','Bypass','-File',str(reference/'runtime/Get-PHP.ps1')],
        env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=240)
    assert prepared.returncode == 0, prepared.stdout.decode('utf-8','replace')
    web = output / 'WASM web con espacios á'
    shutil.copytree(reference / 'web', web)
    for folder in (web, reference/'web'):
        config = folder/'config/config.yml'
        config.write_bytes(re.sub(rb'(?m)^base_url:[^\r\n]*', f'base_url: {url}'.encode(), config.read_bytes()))
        (folder/'content/index.md').write_text('---\nTitle: Comparable Pico\n---\n\n# PICO_WASM_HOME_21\n',encoding='utf-8')
        (folder/'content/notes').mkdir()
        (folder/'content/notes/day.md').write_text('---\nTitle: Nested\n---\n\n# PICO_WASM_NESTED_21\n',encoding='utf-8')
    assert inventory(web) == inventory(reference/'web')
    baseline = inventory(web)
    result = {'status':'running', 'date':'2026-12-02', 'host':platform.win32_ver(), 'elevated':False,
        'recipe_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).parent,text=True).strip(),
        'source_dirty':bool(subprocess.check_output(['git','status','--porcelain=v1'],cwd=Path(__file__).parent,text=True).strip()),
        'server_source_sha256':sha(Path(__file__).with_name('server.mjs')),
        'node_executable_sha256':sha(Path(args.node)),
        'official_php_receipt':json.loads((reference/'runtime/php/install-receipt.json').read_text(encoding='utf-8-sig')),
        'clean_windows_image':False, 'reference_sha256':REFERENCE_SHA, 'native_beta_sha256':NATIVE_SHA,
        'initial_web_identical':True, 'initial_web_sha256':baseline,
        'same_config_sha256':sha(web/'config/config.yml'), 'url':url, 'adapters':{},
        'timing_scope':'Process start to first HTTP 200; no browser, GUI launcher or human elapsed time. Same web/config, port and host; sequential warm-cache samples, not a statistical benchmark.',
        'not_verified':['Clean Windows without Visual C++ redistributable','Full network-disconnected machine','GUI/Explorer/SmartScreen workflow','Arbitrary plugins or network/database extensions']}

    def request(route, expected, marker=None):
        try: response = HTTP.open(url+route,timeout=10)
        except urllib.error.HTTPError as error: response = error
        with response:
            data = response.read()
            assert response.status == expected, (route,response.status,data[:600])
            if marker: assert marker in data,(route,marker,data[:600])
            assert not any(x in data for x in (b'Fatal error:',b'Warning:',b'Deprecated:',b'<?php'))
            return {'route':route,'status':response.status,'body_sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}

    def launch(kind, phase):
        folder = web if kind == 'wasm' else reference/'web'
        if kind == 'wasm':
            command = [str(Path(args.node).resolve()),str(Path(__file__).with_name('server.mjs')),str(folder),str(args.port)]
        else:
            runtime = reference/'runtime'
            command = [str(runtime/'php/php.exe'),'-n','-d',f'extension_dir={runtime/"php/ext"}','-d','extension=php_mbstring.dll',
                '-d','display_errors=0','-S',f'127.0.0.1:{args.port}','-t',str(folder),str(runtime/'preview.php')]
        stream = (output/f'{kind}-{phase}.log').open('wb')
        began = time.perf_counter()
        process = subprocess.Popen(command,env=env,cwd=Path(__file__).parent,stdin=subprocess.PIPE,stdout=stream,stderr=subprocess.STDOUT)
        while time.perf_counter()-began < 30:
            if process.poll() is not None: raise AssertionError((output/f'{kind}-{phase}.log').read_text(encoding='utf-8',errors='replace'))
            try: request('',200,b'PICO_WASM_HOME_21' if phase == 'initial' else b'EDITED_FROM_WINDOWS_21'); break
            except (OSError,AssertionError): time.sleep(.025)
        else: raise AssertionError('No valid home page after 30 seconds; see log')
        elapsed = time.perf_counter()-began
        code = f"Get-NetTCPConnection -State Listen -LocalPort {args.port}|Select-Object LocalAddress,OwningProcess|ConvertTo-Json -Compress"
        listener = json.loads(subprocess.check_output([ps,'-NoProfile','-Command',code],env=env,text=True,encoding='utf-8-sig'))
        assert listener['LocalAddress'] == '127.0.0.1' and listener['OwningProcess'] == process.pid
        result['adapters'][kind]['phases'].append({'phase':phase,'first_home_200_seconds':round(elapsed,4),'listener':listener})
        return process,stream

    def stop(process,stream):
        process.terminate(); process.wait(timeout=10); stream.close()
        with socket.socket() as check: check.bind(('127.0.0.1',args.port))

    try:
        # Required order: WASM page/nested, live edits/restart, private/404;
        # the native reference then repeats the same changes and requests.
        for kind in ('wasm','official_php'):
            folder = web if kind == 'wasm' else reference/'web'
            data = result['adapters'][kind] = {'phases':[],'http':[]}
            process = stream = None
            try:
                process,stream = launch(kind,'initial')
                data['http'].append(request('',200,b'PICO_WASM_HOME_21'))
                data['http'].append(request('?notes/day',200,b'PICO_WASM_NESTED_21'))
                index = folder/'content/index.md'
                index.write_text('---\nTitle: Comparable Pico\n---\n\n# EDITED_FROM_WINDOWS_21\n\n![Local image](%assets_url%/pico-wasm-21.png)\n',encoding='utf-8')
                data['http'].append(request('',200,b'EDITED_FROM_WINDOWS_21'))
                accent = folder/'content/café y té.md'
                accent.write_text('---\nTitle: Accents\n---\n\n# ACCENT_FROM_WINDOWS_21\n',encoding='utf-8')
                data['http'].append(request('?'+urllib.parse.quote('café y té'),200,b'ACCENT_FROM_WINDOWS_21'))
                image = folder/'assets/pico-wasm-21.png'
                image.write_bytes(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jcxkAAAAASUVORK5CYII='))
                data['http'].append(request('assets/pico-wasm-21.png',200,b'\x89PNG'))
                data['edited_web_sha256'] = inventory(folder)
                stop(process,stream); process = stream = None
                process,stream = launch(kind,'restarted')
                data['http'].append(request('',200,b'EDITED_FROM_WINDOWS_21'))
                assert inventory(folder) == data['edited_web_sha256']
                for route,status in [('?missing-pico-21',404),('missing-pico-21',404),('content/index.md',403),
                    ('config/config.yml',403),('%63onfig/config.yml',403),('vendor/autoload.php',403),('lib/Pico.php',403),
                    ('themes/default/index.twig',403),('.htaccess',403),('build-manifest.json',403),('robots.txt',200),
                    ('themes/default/style.css',200)]: data['http'].append(request(route,status))
                data['live_external_edit_without_import_or_restart'] = True
                data['restart_preserved_all_web_hashes'] = True
            finally:
                if process is not None: stop(process,stream)
        assert inventory(web) == inventory(reference/'web')
        result['final_web_identical'] = True
        result['status'] = 'pass'
    except Exception as error:
        result['status'] = 'failed'; result['first_failure'] = repr(error)
        raise
    finally:
        (output/'comparison.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({'status':result['status'],'output':str(output),'adapters':{k:len(v['http']) for k,v in result['adapters'].items()}}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference',required=True)
    parser.add_argument('--output',required=True)
    parser.add_argument('--node',required=True)
    parser.add_argument('--port',type=int,default=8147)
    main(parser.parse_args())
