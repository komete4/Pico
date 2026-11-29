#!/usr/bin/env python3
"""Prepare an isolated beginner test kit; never record a human result. MIT."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def prepare(args):
    archive = Path(args.archive).resolve()
    output = Path(args.output).resolve()
    if output.exists():
        raise SystemExit('Choose a fresh kit directory; existing work is never overwritten.')
    if not 1024 <= args.port <= 65535:
        raise SystemExit('Use an unprivileged loopback port.')
    with zipfile.ZipFile(archive) as source:
        for name in source.namelist():
            path = PurePosixPath(name)
            if not path.parts or path.is_absolute() or '..' in path.parts or '\\' in name or path.parts[0] != 'pico':
                raise SystemExit('Unexpected candidate archive path.')
        manifest = json.loads(source.read('pico/build-manifest.json'))
        if manifest.get('source_dirty') is not False or len(manifest['dependencies']) != 7:
            raise SystemExit('Use a clean reviewed seven-library candidate.')
        actual = {n.removeprefix('pico/') for n in source.namelist() if not n.endswith('/')}
        if actual != set(manifest['files_sha256']) | {'build-manifest.json'}:
            raise SystemExit('Candidate file inventory differs from its manifest.')
        for name, expected in manifest['files_sha256'].items():
            if hashlib.sha256(source.read('pico/' + name)).hexdigest() != expected:
                raise SystemExit('Candidate checksum failed: ' + name)
    output.mkdir(parents=True)
    (output/'tu-sitio/pico').mkdir(parents=True)
    (output/'copia-segura').mkdir()
    shutil.copyfile(archive, output/'Pico.zip')
    url = f'http://127.0.0.1:{args.port}/'
    instructions = (ROOT/'docs/revival/user-test/PARTICIPANT.txt').read_text(encoding='utf-8')
    (output/'INICIO.txt').write_text(instructions.replace('{{URL}}',url), encoding='utf-8', newline='\n')
    shutil.copyfile(ROOT/'docs/revival/user-test/hola.md', output/'EJEMPLO.txt')
    shutil.copyfile(ROOT/'scripts/preview.php', output/'preview.php')
    wrapper = '''<?php
if (PHP_SAPI !== 'cli-server' || !in_array($_SERVER['REMOTE_ADDR'] ?? '', ['127.0.0.1', '::1'], true)) {
    http_response_code(403); exit;
}
if (!is_file($_SERVER['DOCUMENT_ROOT'] . '/index.php')) {
    http_response_code(503); header('Content-Type: text/plain; charset=utf-8');
    echo "La carpeta está preparada. Sigue INICIO.txt para instalar Pico."; return;
}
require __DIR__ . '/preview.php';
'''
    (output/'test-router.php').write_text(wrapper, encoding='utf-8', newline='\n')
    php_path = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    if any(char in php_path for char in '\r\n&|<>^%!"'):
        raise SystemExit('Use a simple existing PHP path for the optional Windows launcher.')
    launcher = f'@echo off\r\ncd /d "%~dp0"\r\n"{php_path}" -S 127.0.0.1:{args.port} -t "%~dp0tu-sitio\\pico" "%~dp0test-router.php"\r\npause\r\n'
    (output/'INICIAR-PRUEBA.cmd').write_bytes(launcher.encode('utf-8'))
    blank = {'human_session_completed':False, 'participant_code':None, 'test_date':None,
             'reading_language':None, 'technical_experience':None, 'english_welcome_comfort':None,
             'elapsed_seconds':{'welcome':None,'first_edit':None,'new_page':None,'restore':None},
             'procedural_hints':[], 'failed_attempts':[], 'blockers':[], 'observer_notes':None}
    (output/'RESULTADO.json').write_text(json.dumps(blank,indent=2)+'\n', encoding='utf-8')
    kit = {'type':'prepared_beginner_test_not_human_evidence', 'source_commit':manifest['source_commit'],
           'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(), 'url':url,
           'site':'tu-sitio/pico', 'participant_instructions':'INICIO.txt', 'result':'RESULTADO.json'}
    (output/'kit.json').write_text(json.dumps(kit,indent=2)+'\n', encoding='utf-8')
    print(json.dumps(kit,indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--php', default='php')
    parser.add_argument('--port', type=int, default=8082)
    prepare(parser.parse_args())
