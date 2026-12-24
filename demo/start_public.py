"""Run one temporary HTTPS demo tunnel; Ctrl+C stops both services."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import queue
import re
import secrets
import shutil
import socket
import subprocess
import threading
import time

from server import ROOT, Workspace, ThreadingHTTPServer, handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8877)
    parser.add_argument('--data-dir', default=str(ROOT/'.handoff-demo-data'))
    args = parser.parse_args()
    binary = shutil.which('cloudflared')
    if not binary:
        parser.error('Install cloudflared first: brew install cloudflared')
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', args.port))
    directory = Path(args.data_dir).expanduser().resolve()
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    code_file = directory/'demo-access-code.txt'
    code = os.environ.get('HANDOFF_CREATE_KEY')
    if not code:
        code = code_file.read_text(encoding='utf-8').strip() if code_file.exists() else secrets.token_urlsafe(18)
    if not code:
        parser.error('Demo access code must not be empty')
    fd = os.open(code_file, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        stream.write(code+'\n')
    os.chmod(code_file, 0o600)
    tunnel = subprocess.Popen([binary, 'tunnel', '--url', f'http://127.0.0.1:{args.port}',
        '--protocol', 'http2', '--no-autoupdate'], stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True)
    lines = queue.Queue()

    def read_log():
        with (directory/'tunnel.log').open('w', encoding='utf-8') as log:
            for line in tunnel.stdout:
                log.write(line); log.flush(); lines.put(line)

    reader = threading.Thread(target=read_log, daemon=True)
    reader.start()
    httpd = None
    active = directory/'public-demo.json'
    try:
        print('Starting temporary HTTPS tunnel...', flush=True)
        deadline = time.monotonic()+75
        origin = None
        while time.monotonic() < deadline:
            if tunnel.poll() is not None:
                raise RuntimeError('Tunnel exited; see '+str(directory/'tunnel.log'))
            try:
                line = lines.get(timeout=1)
            except queue.Empty:
                continue
            match = re.search(r'https://[a-z0-9-]+\.trycloudflare\.com\b', line)
            if match:
                origin = match.group(0)
                break
        if not origin:
            raise RuntimeError('No tunnel URL received; see '+str(directory/'tunnel.log'))
        httpd = ThreadingHTTPServer(('127.0.0.1',args.port), handler(Workspace(directory), origin, code))
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        active.write_text(json.dumps({'url':origin, 'launcher_pid':os.getpid(),
            'tunnel_pid':tunnel.pid, 'port':args.port}, indent=2)+'\n', encoding='utf-8')
        print('Public demo: '+origin, flush=True)
        print('Demo access code file: '+str(code_file), flush=True)
        print('Model: '+os.environ.get('HANDOFF_MODEL', 'gemini-3.5-flash-lite'), flush=True)
        print('Keep this process and computer running. Ctrl+C stops public access.', flush=True)
        while tunnel.poll() is None:
            time.sleep(1)
        raise RuntimeError('Tunnel stopped unexpectedly; restart to obtain a new URL')
    except KeyboardInterrupt:
        print('\nStopping public demo...', flush=True)
    finally:
        if httpd:
            httpd.shutdown(); httpd.server_close()
        if tunnel.poll() is None:
            tunnel.terminate()
            try:
                tunnel.wait(timeout=5)
            except subprocess.TimeoutExpired:
                tunnel.kill(); tunnel.wait()
        active.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
