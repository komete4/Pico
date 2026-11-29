"""Automated rehearsal of the beginner kit, never human acceptance. MIT."""
import argparse
import json
from pathlib import Path
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def run(args):
    php = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        port = probe.getsockname()[1]
    with tempfile.TemporaryDirectory(prefix='pico-user-test-') as temporary:
        directory = Path(temporary)
        kit = directory/'kit'
        subprocess.run([sys.executable, str(ROOT/'scripts/prepare-user-test.py'),
                        '--archive', args.archive, '--output', str(kit), '--php', php,
                        '--port', str(port)], check=True, stdout=subprocess.DEVNULL)
        info = json.loads((kit/'kit.json').read_text())
        result_before = (kit/'RESULTADO.json').read_bytes()
        site = kit/'tu-sitio/pico'
        checks = 0
        def request(path, expected, text):
            nonlocal checks
            try:
                response = urllib.request.urlopen(info['url']+path, timeout=10)
            except urllib.error.HTTPError as error:
                response = error
            with response:
                body = response.read().decode('utf-8')
                assert response.status == expected, (path,response.status,body)
                assert text in body, (path,text)
                checks += 1
                return body
        with (directory/'server.log').open('w+') as log:
            server = subprocess.Popen([php,'-S',f'127.0.0.1:{port}','-t',str(site),
                                       str(kit/'test-router.php')], stdout=log, stderr=log)
            try:
                for _ in range(50):
                    try:
                        request('',503,'La carpeta está preparada')
                        break
                    except (OSError,urllib.error.URLError):
                        time.sleep(.1)
                else:
                    raise RuntimeError('Rehearsal server did not start')
                with zipfile.ZipFile(kit/'Pico.zip') as candidate:
                    candidate.extractall(kit/'tu-sitio')
                config = site/'config/config.yml'
                config.write_text(re.sub(r'(?m)^base_url:.*$', 'base_url: '+info['url'],
                                         config.read_text()), encoding='utf-8', newline='\n')
                request('',200,'A small home for your words.')
                home = site/'content/index.md'
                original = home.read_bytes()
                backup = kit/'copia-segura/index.md'
                backup.write_bytes(original)
                home.write_text('---\nTitle: Home\n---\n# Esta web ya tiene mis palabras.\n',encoding='utf-8')
                request('',200,'Esta web ya tiene mis palabras.')
                (site/'content/hola.md').write_bytes((kit/'EJEMPLO.txt').read_bytes())
                body = request('?hola',200,'Acabo de publicar con <strong>Markdown</strong>')
                assert 'Mi primera página' in body and '?hola' in body
                home.write_bytes(backup.read_bytes())
                request('',200,'A small home for your words.')
                request('config/config.yml',403,'Private file')
            finally:
                server.terminate()
                server.wait(timeout=10)
        assert (kit/'RESULTADO.json').read_bytes() == result_before
        human = json.loads(result_before)
        assert human['human_session_completed'] is False and all(v is None for v in human['elapsed_seconds'].values())
        assert not any(term in (directory/'server.log').read_text() for term in ('Warning:','Fatal error:','Deprecated:'))
        evidence = {'type':'automated_rehearsal_not_human_evidence','status':'passed','http_checks':checks,
                    'source_commit':info['source_commit'],'archive_sha256':info['archive_sha256'],
                    'stages':['empty directory','extract','configure URL','edit','publish','restore','private denial'],
                    'human_result_unchanged':True,'human_session_completed':False}
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(evidence,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(f'PASS beginner-kit automated rehearsal: {checks} HTTP checks; human result remains blank')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',required=True)
    parser.add_argument('--php',default='php')
    parser.add_argument('--output',default=str(ROOT/'artifacts/user-test-rehearsal.json'))
    run(parser.parse_args())
