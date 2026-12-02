#!/usr/bin/env python3
"""Exercise a private Windows ZIP as an unelevated, PATH-isolated user. MIT."""
import argparse
import base64
import hashlib
import json
import os
import platform
from pathlib import Path, PurePosixPath
import re
import shutil
import socket
import stat
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

PORT = 8139
URL = f'http://127.0.0.1:{PORT}/'
MARKER = b'PICO_LOCAL_PERSISTED_CONTENT_21'
TITLE = b'Pico Local persisted title'
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(root):
    return {p.relative_to(root).as_posix(): sha(p) for p in sorted(root.rglob('*')) if p.is_file()}


def request(route, expected, marker=None):
    try:
        response = HTTP.open(URL + route, timeout=2)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        data = response.read()
        assert response.status == expected, (route, response.status, data[:250])
        assert not any(t in data for t in (b'<?php', b'Fatal error:', b'Deprecated:', b'Warning:'))
        if marker is not None:
            assert marker in data, (route, marker)
        return {'route': route, 'status': response.status, 'sha256': hashlib.sha256(data).hexdigest()}


def main(args):
    if os.name != 'nt':
        raise SystemExit('This test requires actual Windows; Linux cannot establish acceptance.')
    archive = Path(args.archive).resolve()
    assert sha(archive) == args.sha256, 'ZIP checksum mismatch before extraction'
    output = Path(args.output).resolve()
    assert not output.exists(), 'Choose a new evidence output file'
    output.parent.mkdir(parents=True, exist_ok=True)
    ps = str(Path(os.environ['SystemRoot']) / 'System32/WindowsPowerShell/v1.0/powershell.exe')
    environment = os.environ.copy()
    environment['PATH'] = str(Path(os.environ['SystemRoot']) / 'System32')
    environment['PHPRC'] = 'Z:\\Pico-unusable-INI-fixture'
    environment['PHP_INI_SCAN_DIR'] = environment['PHPRC']
    environment['HTTP_PROXY'] = environment['HTTPS_PROXY'] = 'http://127.0.0.1:1'
    environment['NO_PROXY'] = '127.0.0.1'
    assert all(shutil.which(x, path=environment['PATH']) is None for x in ('php', 'composer', 'git', 'docker'))
    is_admin = subprocess.check_output([ps, '-NoProfile', '-Command',
        '[Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)'],
        env=environment, text=True).strip()
    assert is_admin == 'False', 'Do not establish normal-user acceptance from an elevated process'
    result = {'archive_sha256': args.sha256, 'host': 'current Windows x64, not a clean image',
              'profile': args.profile,
              'windows_version': platform.win32_ver(),
              'elevated': False, 'path': environment['PATH'], 'php_composer_git_docker_on_path': False,
              'hostile_ini_and_proxy_environment': True, 'http': [], 'phases': []}
    with tempfile.TemporaryDirectory(prefix='Pico con espacios á ', dir=output.parent) as temp:
        temporary = Path(temp).resolve()
        assert temporary.is_relative_to(output.parent)
        with zipfile.ZipFile(archive) as zipped:
            seen = set()
            for item in zipped.infolist():
                path = PurePosixPath(item.filename)
                assert path.parts[0] == 'Pico Local' and not path.is_absolute() and '..' not in path.parts
                assert '\\' not in item.filename and ':' not in item.filename and item.filename not in seen
                seen.add(item.filename)
                assert stat.S_IFMT(item.external_attr >> 16) in (0, stat.S_IFREG, stat.S_IFDIR)
            zipped.extractall(temporary)
        kit = temporary / 'Pico Local'
        web = kit / 'web'
        manifest = json.loads((kit / 'manifest.json').read_text(encoding='utf-8-sig'))
        expected = manifest['files_sha256']
        assert {k: v for k, v in inventory(kit).items() if k != 'manifest.json'} == expected
        result['extracted_manifest_verified'] = len(expected)
        result['path_contains_spaces_and_accents'] = str(kit)
        processes = []

        def setup(env=environment, timeout=30):
            return subprocess.run([ps, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                str(kit / 'runtime/Get-PHP.ps1'), '-Language', 'en'], env=env,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)

        if args.profile == 'official-download':
            assert manifest['profile'] == 'official-php-system-crt'
            assert not any(Path(name).suffix.lower() in ('.exe', '.dll', '.msi') for name in expected)
            pristine_web = inventory(web)
            runtime = kit / 'runtime'
            unprepared = subprocess.run([ps, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                str(runtime / 'Start-Pico.ps1'), '-Language', 'es', '-NoBrowser'], env=environment,
                input=b'\n', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=20)
            assert unprepared.returncode == 1 and b'Obtener PHP.cmd' in unprepared.stdout
            # A corrupt cached download must fail before extraction, even though
            # its filename is the expected official name. No URL/hash overrides.
            cached = runtime / 'downloads/php-8.4.28-nts-Win32-vs17-x64.zip'
            cached.parent.mkdir()
            cached.write_bytes(b'wrong official archive fixture')
            rejected = setup()
            assert rejected.returncode == 1 and b'checksum does not match' in rejected.stdout, rejected.stdout.decode('utf-8', 'replace')
            assert not (runtime / 'php').exists() and inventory(web) == pristine_web
            cached.unlink()
            # This first preparation really fetches php.net HTTPS. It deliberately
            # does not use a developer cache or hostile proxy test environment.
            download_env = environment.copy()
            for name in ('HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'NO_PROXY'):
                download_env.pop(name, None)
            began = time.perf_counter()
            prepared = setup(download_env, timeout=240)
            assert prepared.returncode == 0, prepared.stdout.decode('utf-8', 'replace')
            assert b'Downloading PHP' in prepared.stdout and cached.is_file()
            receipt = json.loads((runtime / 'php/install-receipt.json').read_text(encoding='utf-8-sig'))
            assert receipt['archive_url'] == 'https://downloads.php.net/~windows/releases/php-8.4.28-nts-Win32-vs17-x64.zip'
            assert receipt['archive_sha256'] == sha(cached) == 'c1f9280588b7b6ad7b518969022f0b0175f106fab9d0639ad0e4ce7cd47ac1ed'
            assert receipt['microsoft_installer_run'] is False
            assert inventory(web) == pristine_web
            for name, expected_hash in receipt['selected_files_sha256'].items():
                assert sha(runtime / 'php' / name) == expected_hash
            result['official_setup'] = {'seconds': round(time.perf_counter() - began, 3),
                'receipt': receipt, 'bad_cached_sha256_rejected_before_extraction': True,
                'initial_zip_contains_no_php_or_crt_binaries': True,
                'start_without_php_explains_preparation': True,
                'download_environment': 'PATH isolated; proxy variables removed for first official HTTPS download; Windows system proxy unchanged'}
            # Reject a modified destination without replacing its bytes or web.
            notice = runtime / 'php/license.txt'
            original = notice.read_bytes()
            notice.write_bytes(original + b'\nmodified test fixture\n')
            altered = inventory(runtime / 'php')
            rejected = setup()
            assert rejected.returncode == 1 and b'Nothing was replaced' in rejected.stdout, rejected.stdout.decode('utf-8', 'replace')
            assert inventory(runtime / 'php') == altered and inventory(web) == pristine_web
            notice.write_bytes(original)
            # Reuse must need no archive. Keep a proxy trap but do not claim this
            # is a network-disabled machine or a missing-CRT installation test.
            cached.unlink()
            before_runtime = inventory(runtime / 'php')
            reused = setup()
            assert reused.returncode == 0 and b'already present and verified' in reused.stdout
            assert not cached.exists() and inventory(runtime / 'php') == before_runtime
            marker = runtime / 'system-runtime.json'
            original_marker = marker.read_bytes()
            marker.write_bytes(b'{"profile":"invalid"}')
            rejected = setup()
            assert rejected.returncode == 1 and not cached.exists()
            invalid_start = subprocess.run([ps, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                str(runtime / 'Start-Pico.ps1'), '-NoBrowser'], env=environment,
                input=b'\n', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=20)
            assert invalid_start.returncode == 1
            marker.unlink()
            no_profile = subprocess.run([ps, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                str(runtime / 'Start-Pico.ps1'), '-NoBrowser'], env=environment,
                input=b'\n', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=20)
            assert no_profile.returncode == 1 and b'vcruntime140.dll' in no_profile.stdout
            marker.write_bytes(original_marker)
            assert inventory(web) == pristine_web
            result['official_setup'].update({'modified_destination_refused_unchanged': True,
                'rerun_without_cached_archive_preserved_runtime': True,
                'invalid_profile_refused_by_setup_and_launcher': True,
                'absent_profile_requires_bundled_crt_without_path_fallback': True})

        def start(phase):
            log = temporary / (phase + '.log')
            stream = log.open('wb')
            began = time.perf_counter()
            process = subprocess.Popen([ps, '-NoLogo', '-NoProfile', '-ExecutionPolicy', 'Bypass',
                '-File', str(kit / 'runtime/Start-Pico.ps1'), '-NoBrowser'],
                cwd=temporary, env=environment, stdin=subprocess.PIPE, stdout=stream, stderr=subprocess.STDOUT)
            processes.append((process, stream))
            first_http = None
            while time.perf_counter() - began < 25:
                if process.poll() is not None:
                    raise AssertionError(log.read_bytes().decode('utf-8', 'replace'))
                try:
                    request('', 200)
                    if first_http is None:
                        first_http = time.perf_counter() - began
                except (OSError, AssertionError):
                    pass
                if b'URL: ' + URL.encode() in log.read_bytes():
                    assert first_http is not None
                    ready_elapsed = time.perf_counter() - began
                    break
                time.sleep(.1)
            else:
                raise AssertionError('Launcher did not announce readiness: ' + log.read_bytes().decode('utf-8', 'replace'))
            # Read the real listener/loaded module of this own kit, not just HTTP.
            code = "[Console]::OutputEncoding=New-Object Text.UTF8Encoding($false); "
            code += "$picoConnection=Get-NetTCPConnection -State Listen -LocalPort 8139; $picoWorkerId=$picoConnection.OwningProcess; "
            code += "$picoWorker=Get-Process -Id $picoWorkerId; [pscustomobject]@{address=$picoConnection.LocalAddress;pid=$picoWorkerId;php=$picoWorker.Path;crt=@($picoWorker.Modules|Where-Object ModuleName -ieq 'vcruntime140.dll'|ForEach-Object FileName)}|ConvertTo-Json -Compress"
            actual = json.loads(subprocess.check_output([ps, '-NoProfile', '-Command', code], env=environment,
                                                       text=True, encoding='utf-8-sig'))
            assert actual['address'] == '127.0.0.1'
            assert Path(actual['php']).resolve() == (kit / 'runtime/php/php.exe').resolve()
            crt = (Path(os.environ['SystemRoot']) / 'System32/vcruntime140.dll'
                   if args.profile == 'official-download' else kit / 'runtime/php/vcruntime140.dll')
            assert [Path(p).resolve() for p in actual['crt']] == [crt.resolve()]
            actual['crt_sha256'] = sha(crt)
            result['phases'].append({'phase': phase, 'first_http_200_seconds': round(first_http, 3),
                'launcher_ready_seconds': round(ready_elapsed, 3), 'listener': actual})
            return process

        def stopped(process, abrupt=False):
            if abrupt:
                process.terminate()  # Job Object must close even if finally cannot run.
                process.wait(timeout=10)
            else:
                process.communicate(input=b'\n', timeout=10)
                assert process.returncode == 0
            for attempt in range(50):
                with socket.socket() as probe:
                    try:
                        probe.bind(('127.0.0.1', PORT))
                        break
                    except OSError:
                        time.sleep(.1)
            else:
                raise AssertionError('Own PHP listener survived launcher shutdown')

        try:
            with socket.socket() as occupied:
                occupied.bind(('127.0.0.1', PORT)); occupied.listen()
                blocked = subprocess.run([ps, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                    str(kit / 'runtime/Start-Pico.ps1'), '-NoBrowser'], env=environment,
                    input=b'\n', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=20)
                assert blocked.returncode == 1 and b'already in use' in blocked.stdout
                assert occupied.getsockname()[1] == PORT
                result['occupied_port'] = 'clear error; exit 1; unrelated listener retained'
            first = start('initial')
            for route, status in [('', 200), ('?no-local-page-21', 404), ('no-local-page-21', 404),
                    ('index.php?no-local-page-21', 404), ('content/index.md', 403),
                    ('config/config.yml', 403), ('%63onfig/config.yml', 403), ('vendor/autoload.php', 403),
                    ('lib/Pico.php', 403), ('themes/default/index.twig', 403), ('.htaccess', 403),
                    ('build-manifest.json', 403), ('themes/default/style.css', 200), ('robots.txt', 200)]:
                result['http'].append(request(route, status))
            (web / 'content/index.md').write_bytes(b'---\nTitle: Persistent local page\n---\n\n# ' + MARKER + b'\n')
            config = web / 'config/config.yml'
            data, replacements = re.subn(r'(?m)^site_title:.*$', 'site_title: Pico Local persisted title', config.read_text(encoding='utf-8'))
            assert replacements == 1
            config.write_text(data, encoding='utf-8', newline='\n')
            nested = web / 'content/notes/day.md'; nested.parent.mkdir()
            nested.write_bytes(b'---\nTitle: Nested\n---\n\n# NESTED_LOCAL_21\n')
            accented = web / 'content/café y té.md'
            accented.write_bytes(b'---\nTitle: Accents\n---\n\n# ACCENT_LOCAL_21\n')
            image = web / 'assets/local-21.png'
            image.write_bytes(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jcxkAAAAASUVORK5CYII='))
            for route, marker in [('', MARKER), ('?notes/day', b'NESTED_LOCAL_21'), ('notes/day', b'NESTED_LOCAL_21'),
                    ('?' + urllib.parse.quote('café y té'), b'ACCENT_LOCAL_21'),
                    (urllib.parse.quote('café y té'), b'ACCENT_LOCAL_21')]:
                result['http'].append(request(route, 200, marker))
            result['http'].append(request('', 200, TITLE))
            result['http'].append(request('assets/local-21.png', 200))
            nested.unlink()
            result['http'].append(request('?notes/day', 404))
            result['http'].append(request('notes/day', 404))
            before_restart = inventory(web)
            stopped(first)
            assert inventory(web) == before_restart
            if args.profile == 'official-download':
                reused = setup()
                assert reused.returncode == 0 and b'already present and verified' in reused.stdout
                assert inventory(web) == before_restart
                result['official_setup']['rerun_after_markdown_and_config_edit_preserved_all_web_hashes'] = True
            second = start('reopened')
            result['http'].append(request('', 200, MARKER))
            result['http'].append(request('', 200, TITLE))
            assert inventory(web) == before_restart
            stopped(second, abrupt=True)
            assert inventory(web) == before_restart
            result['restart_preserved_all_web_hashes'] = True
            result['enter_stop_and_abrupt_parent_termination_release_port'] = True
            result['edited_index_sha256'] = sha(web / 'content/index.md')
            result['edited_config_sha256'] = sha(config)
            result['network_limit'] = 'Loopback listeners and proxy trap; no machine network adapter disabled'
            result['not_verified'] = ['Clean Windows x64 image', 'Downloaded-ZIP SmartScreen/MOTW and organisation policies',
                                      'Literal console-close button and Ctrl+C (abrupt termination tested)',
                                      'Browser opening/GUI double-click: separate observation required',
                                      'Independent beginner usability', 'Public runtime redistribution rights']
            if args.profile == 'official-download':
                result['not_verified'] += ['Absent/old CRT on a real clean machine and official installer/UAC flow',
                                          'Full machine offline operation (no adapter disabled)',
                                          'Candidate ZIP HTTPS delivery and Explorer extraction']
        finally:
            for process, stream in processes:
                if process.poll() is None:
                    process.terminate(); process.wait(timeout=10)
                stream.close()
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({'status': 'pass', 'http_checks': len(result['http']), 'output': str(output)}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--profile', choices=('self-contained', 'official-download'), default='self-contained')
    main(parser.parse_args())
