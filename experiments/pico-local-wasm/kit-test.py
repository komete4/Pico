#!/usr/bin/env python3
"""Exercise the exact private assembled ZIP via its CMD launcher. MIT."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import time
import urllib.error
import urllib.request
import zipfile
from build import safe

sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
HTTP=urllib.request.build_opener(urllib.request.ProxyHandler({}))
URL='http://127.0.0.1:8151/'


def main(args):
    archive=Path(args.archive).resolve();assert sha(archive)==args.sha256
    output=Path(args.output).resolve();assert not output.exists();output.mkdir(parents=True)
    with zipfile.ZipFile(archive) as z:safe(z,'Pico WASM interno');z.extractall(output)
    kit=output/'Pico WASM interno';web=kit/'web'
    manifest=json.loads((kit/'manifest.json').read_text(encoding='utf-8'))
    assert {p.relative_to(kit).as_posix():sha(p) for p in kit.rglob('*') if p.is_file() and p!=kit/'manifest.json'}==manifest['files_sha256']
    env=os.environ.copy();env['PATH']=str(Path(os.environ['SystemRoot'])/'System32')
    env.update(NODE_PATH='Z:\\Pico-unusable-module-path',NODE_OPTIONS='--pico-invalid-option-for-isolation-test',NODE_USE_ENV_PROXY='1',HTTP_PROXY='http://127.0.0.1:1',HTTPS_PROXY='http://127.0.0.1:1')
    assert all(shutil.which(x,path=env['PATH']) is None for x in ('node','php','git','composer','docker'))
    cmd=str(Path(os.environ['SystemRoot'])/'System32/cmd.exe')
    ps=str(Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe')
    result={'archive_sha256':args.sha256,'source_commit':manifest['source_commit'],'source_dirty':manifest['source_dirty'],
        'cmd_discards_ambient_node_options_and_node_path':True,
        'windows_clean':False,'path_without_node_php_git_composer_docker':True,'phases':[],
        'network_scope':'Proxy variables point to a dead local proxy; machine network adapters were not disabled.',
        'gui_scope':'Exact .cmd run through Windows cmd.exe with pipes, not a literal Explorer double-click. Default-browser launch is requested after HTTP 200; browser rendering/SmartScreen not observed.'}

    def request(expected=200,marker=None):
        try:r=HTTP.open(URL,timeout=2)
        except urllib.error.HTTPError as error:r=error
        with r:
            data=r.read();assert r.status==expected
            if marker:assert marker in data

    def run(phase):
        stream=(output/f'{phase}.log').open('wb');began=time.perf_counter()
        p=subprocess.Popen([cmd,'/d','/c',str(kit/'Iniciar Pico.cmd')],cwd=output,env=env,stdin=subprocess.PIPE,stdout=stream,stderr=subprocess.STDOUT)
        try:
            while time.perf_counter()-began<30:
                assert p.poll() is None,(output/f'{phase}.log').read_bytes()[-2000:]
                try:request(marker=b'PICO_WASM_KIT_EDIT_21' if phase=='restart' else None);break
                except (OSError,AssertionError):time.sleep(.05)
            else:raise AssertionError('No home 200')
            elapsed=time.perf_counter()-began
            for attempt in range(50):
                if b'browser_launch_requested_after_http_200' in (output/f'{phase}.log').read_bytes():break
                time.sleep(.1)
            else:raise AssertionError('No browser launch after readiness')
            check="$c=Get-NetTCPConnection -LocalPort 8151 -State Listen; $w=Get-CimInstance Win32_Process -Filter ('ProcessId = '+$c.OwningProcess); [pscustomobject]@{address=$c.LocalAddress;pid=$w.ProcessId;parent=$w.ParentProcessId;path=$w.ExecutablePath}|ConvertTo-Json -Compress"
            worker=json.loads(subprocess.check_output([ps,'-NoProfile','-Command',check],env=env,text=True,encoding='utf-8-sig'))
            assert worker['address']=='127.0.0.1' and worker['parent']==p.pid and Path(worker['path']).resolve()==(kit/'runtime/node.exe').resolve()
            result['phases'].append({'phase':phase,'first_http_200_seconds':round(elapsed,4),'listener':worker,'browser_launch_after_http_200_requested':True})
            if phase=='initial':
                (web/'content/index.md').write_text('---\nTitle: Kit edit\n---\n\n# PICO_WASM_KIT_EDIT_21\n',encoding='utf-8')
                request(marker=b'PICO_WASM_KIT_EDIT_21')
            p.communicate(input=b'\n',timeout=15);assert p.returncode==0
        finally:
            if p.poll() is None:
                # Only this exact child after its verified path/parent identity.
                if 'worker' in locals():
                    subprocess.run([ps,'-NoProfile','-Command',f"$p=Get-CimInstance Win32_Process -Filter 'ProcessId = {worker['pid']}'; if ($p.ParentProcessId -eq {p.pid} -and $p.ExecutablePath -eq '{str(kit/'runtime/node.exe').replace(chr(39),chr(39)*2)}') {{ Stop-Process -Id $p.ProcessId }}"],env=env,check=True)
                p.terminate();p.wait(timeout=10)
            stream.close()
        with socket.socket() as check:check.bind(('127.0.0.1',8151))

    run('initial');edited=sha(web/'content/index.md');run('restart');assert sha(web/'content/index.md')==edited
    with socket.socket() as occupied:
        occupied.bind(('127.0.0.1',8151));occupied.listen()
        failed=subprocess.run([cmd,'/d','/c',str(kit/'Iniciar Pico.cmd')],cwd=output,env=env,input=b'\n',stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=20)
        assert failed.returncode==1 and b'already in use' in failed.stdout
        assert occupied.getsockname()[1]==8151
    result.update(status='pass',external_edit_and_restart_persist=True,enter_stop_releases_port=True,
        occupied_port='clear error; unrelated listener kept',edited_markdown_sha256=edited)
    (output/'kit-test.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({'status':'pass','output':str(output/'kit-test.json')}))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',required=True);p.add_argument('--sha256',required=True);p.add_argument('--output',required=True);main(p.parse_args())
