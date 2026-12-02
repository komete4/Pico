#!/usr/bin/env python3
"""Exercise the exact lightweight candidate's initial Start/download/retry. MIT.

A local CONNECT proxy either denies HTTPS or tunnels official PHP's unmodified
TLS traffic slowly. No product URL/hash override, certificate bypass, system
proxy or network adapter change is used. This is not a network-disabled VM.
"""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import select
import socket
import socketserver
import stat
import subprocess
import threading
import time
import urllib.request
import zipfile

URL='http://127.0.0.1:8139/'
HTTP=urllib.request.build_opener(urllib.request.ProxyHandler({}))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inventory=lambda root:{p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()}


@contextmanager
def proxy(mode):
    state={'mode':mode,'connect_requests':0,'encrypted_server_bytes_forwarded':0}
    class Handler(socketserver.BaseRequestHandler):
        def handle(self):
            self.request.settimeout(15)
            header=b''
            while b'\r\n\r\n' not in header and len(header)<16384:
                block=self.request.recv(4096)
                if not block:return
                header+=block
            state['connect_requests']+=1
            if not header.startswith(b'CONNECT downloads.php.net:443 '):
                self.request.sendall(b'HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n');return
            if mode=='deny':
                self.request.sendall(b'HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n');return
            upstream=socket.create_connection(('downloads.php.net',443),timeout=15)
            try:
                self.request.sendall(b'HTTP/1.1 200 Connection Established\r\n\r\n')
                while True:
                    ready,_,_=select.select([self.request,upstream],[],[],1)
                    for source in ready:
                        data=source.recv(16384)
                        if not data:return
                        if source is upstream:
                            self.request.sendall(data)
                            state['encrypted_server_bytes_forwarded']+=len(data)
                            time.sleep(.025)
                        else:upstream.sendall(data)
            except (OSError,ConnectionError):pass
            finally:upstream.close()
    class Server(socketserver.ThreadingTCPServer):
        daemon_threads=True
        def handle_error(self,*_):pass
    server=Server(('127.0.0.1',0),Handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:yield f'http://127.0.0.1:{server.server_address[1]}',state
    finally:server.shutdown();server.server_close();thread.join(timeout=3)


def main(args):
    assert os.name=='nt'
    archive=Path(args.archive).resolve();assert sha(archive)==args.sha256
    output=Path(args.output).resolve();assert not output.exists();output.mkdir(parents=True)
    with zipfile.ZipFile(archive) as zipped:
        for item in zipped.infolist():
            p=PurePosixPath(item.filename)
            assert p.parts[0]=='Pico Local' and not p.is_absolute() and '..' not in p.parts
            assert '\\' not in item.filename and ':' not in item.filename
            assert stat.S_IFMT(item.external_attr>>16) in (0,stat.S_IFREG,stat.S_IFDIR)
        zipped.extractall(output)
    kit=output/'Pico Local';web=kit/'web';runtime=kit/'runtime';setup_work=runtime/'downloads/.pico-php-setup'
    manifest=json.loads((kit/'manifest.json').read_text(encoding='utf-8-sig'))
    assert manifest['runtime_profile']['initial_setup']=='automatic-on-start'
    assert {k:v for k,v in inventory(kit).items() if k!='manifest.json'}==manifest['files_sha256']
    initial_web=inventory(web)
    ps=str(Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe')
    env=os.environ.copy();env['PATH']=str(Path(os.environ['SystemRoot'])/'System32')
    script=str(runtime/'Start-Pico.ps1').replace("'","''")
    processes=[]
    def command(proxy_url=None):
        code=f"& '{script}' -NoBrowser"
        if proxy_url:code=f"[Net.WebRequest]::DefaultWebProxy = New-Object Net.WebProxy('{proxy_url}'); "+code
        return [ps,'-NoLogo','-NoProfile','-ExecutionPolicy','Bypass','-Command',code]
    def run(proxy_url,phase):
        stream=(output/(phase+'.log')).open('wb')
        p=subprocess.Popen(command(proxy_url),env=env,cwd=output,stdin=subprocess.PIPE,stdout=stream,stderr=subprocess.STDOUT)
        processes.append((p,stream));return p
    def home():
        with HTTP.open(URL,timeout=2) as r:assert r.status==200
    result={'archive_sha256':args.sha256,'source_commit':manifest['source_commit'],
        'host_scope':'Existing Windows 11 standard-account session; no clean VM; system CRT already installed',
        'network_scope':'Process-local proxy simulation/tunnel; no certificate bypass or global Internet disconnection',
        'steps':{}}
    try:
        with proxy('deny') as (address,state),socket.socket() as occupied:
            occupied.bind(('127.0.0.1',8139));occupied.listen()
            p=run(address,'occupied-before-setup');p.wait(timeout=20)
            assert p.returncode==1 and b'already in use' in (output/'occupied-before-setup.log').read_bytes()
            assert state['connect_requests']==0 and not (runtime/'downloads').exists()
            result['steps']['occupied_port_before_network']=True
        with proxy('deny') as (address,state):
            p=run(address,'download-denied');p.wait(timeout=30)
            assert p.returncode==1 and state['connect_requests']>=1
            assert b'could not be downloaded' in (output/'download-denied.log').read_bytes()
            assert not setup_work.exists() and not (runtime/'php').exists() and inventory(web)==initial_web
            result['steps']['failed_download']={'exit_code':p.returncode,'proxy':dict(state),'partial_removed':True,'web_unchanged':True}
        with proxy('tunnel') as (address,state):
            p=run(address,'download-interrupted')
            partial=setup_work/'archive.partial'
            began=time.monotonic()
            while time.monotonic()-began<40:
                assert p.poll() is None,(output/'download-interrupted.log').read_bytes()
                if partial.exists() and partial.stat().st_size>32768:break
                time.sleep(.05)
            else:raise AssertionError('No real partial HTTPS download observed')
            partial_bytes=partial.stat().st_size
            p.terminate();p.wait(timeout=10)
            assert partial.exists() and not (runtime/'php').exists() and inventory(web)==initial_web
            result['steps']['abrupt_interruption']={'partial_bytes':partial_bytes,'proxy':dict(state),'web_unchanged':True}
        # A real first start, not a standalone setup call: retries its own stale
        # partial and proceeds to a healthy listener after the full SHA check.
        p=run(None,'retry-start');began=time.monotonic()
        while time.monotonic()-began<120:
            assert p.poll() is None,(output/'retry-start.log').read_bytes()
            try:home();break
            except OSError:time.sleep(.1)
        else:raise AssertionError('Retry did not start Pico')
        assert not setup_work.exists() and inventory(web)==initial_web
        assert sha(runtime/'downloads/php-8.4.28-nts-Win32-vs17-x64.zip')=='c1f9280588b7b6ad7b518969022f0b0175f106fab9d0639ad0e4ce7cd47ac1ed'
        p.communicate(input=b'\n',timeout=15);assert p.returncode==0
        result['steps']['retry_automatic_start']={'home':200,'seconds':round(time.monotonic()-began,3),'stale_partial_removed':True,'web_unchanged':True}
        # Prepared-start check with outbound .NET HTTPS denied. This establishes
        # no new setup request, not the stronger machine-offline requirement.
        with proxy('deny') as (address,state):
            p=run(address,'prepared-with-downloads-denied');began=time.monotonic()
            while time.monotonic()-began<30:
                assert p.poll() is None,(output/'prepared-with-downloads-denied.log').read_bytes()
                try:home();break
                except OSError:time.sleep(.1)
            else:raise AssertionError('Prepared restart failed')
            (web/'content/index.md').write_text('---\nTitle: Restart\n---\n\n# NATIVE_LIGHT_REOPEN_21\n',encoding='utf-8')
            with HTTP.open(URL,timeout=2) as r:assert b'NATIVE_LIGHT_REOPEN_21' in r.read()
            p.communicate(input=b'\n',timeout=15);assert p.returncode==0 and state['connect_requests']==0
            result['steps']['prepared_restart_without_setup_network']={'home':200,'edit_visible':True,'proxy_requests':0}
        result['status']='pass'
    finally:
        for p,stream in processes:
            if p.poll() is None:p.terminate();p.wait(timeout=10)
            stream.close()
        (output/'failures.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({'status':result['status'],'output':str(output/'failures.json')}))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',required=True);p.add_argument('--sha256',required=True);p.add_argument('--output',required=True);main(p.parse_args())
