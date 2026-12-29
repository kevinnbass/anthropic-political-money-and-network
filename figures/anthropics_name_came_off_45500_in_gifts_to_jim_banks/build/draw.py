"""Render the diagram in memory with Chromium's DevTools pipe. No network input."""
import base64
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def page():
    def read(file):
        with (HERE.parent / 'tables' / (file + '.tsv')).open(encoding='utf-8', newline='') as f:
            return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))

    def encode(file):
        return base64.b64encode((HERE / file).read_bytes()).decode('ascii')

    fonts = ''.join('@font-face{font-family:%s;font-weight:200 900;src:url(data:font/woff2;base64,%s)}'
                    % (family, encode('fonts/' + name + '.woff2'))
                    for family, name in [('W', 'inter'), ('N', 'newsreader')])
    fields = {r['field']: r['text'] for r in read('text')}
    data = dict(T=fields, B=read('boxes'), L=read('links'), days=read('days'),
                face='data:image/jpeg;base64,' + encode('portrait.jpg'))
    template = (HERE / 'open.html').read_text(encoding='utf-8')
    return template.replace('__FONTS__', fonts).replace('__DATA__', json.dumps(data).replace('</', '<\\/')), fields


def draw():
    html, fields = page()
    binary = os.getenv('CHROME') or shutil.which('chrome-headless-shell') or shutil.which('chromium')
    if not binary:
        raise SystemExit('Set CHROME to the Chrome headless shell executable.')
    with tempfile.TemporaryDirectory() as profile:
        # The browser reads commands on descriptor 3 and writes replies on 4.
        read, send = os.pipe()
        receive, write = os.pipe()
        args = [binary, '--headless', '--log-level=3', '--remote-debugging-pipe', '--disable-background-networking',
                '--disable-component-update', '--disable-dev-shm-usage', '--no-first-run',
                '--user-data-dir=' + profile, '--host-resolver-rules=MAP * ~NOTFOUND']
        if os.getenv('CHROME_NO_SANDBOX') == '1':
            args.append('--no-sandbox')
        proc = subprocess.Popen(['sh', '-c', f'exec 3<&{read} 4>&{write}; exec "$@"', 'chrome', *args],
                                pass_fds=(read, write), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.close(read)
        os.close(write)
        buf = bytearray()
        seq = 0
        session = None

        def call(method, **params):
            nonlocal seq
            seq += 1
            msg = dict(id=seq, method=method, params=params)
            if session:
                msg['sessionId'] = session
            pending = memoryview(json.dumps(msg).encode() + b'\0')
            while pending:
                pending = pending[os.write(send, pending):]
            while True:
                while b'\0' not in buf:
                    block = os.read(receive, 131072)
                    if not block:
                        raise RuntimeError('Chromium closed the pipe. Check the browser version and sandbox support.')
                    buf.extend(block)
                end = buf.index(0)
                reply = json.loads(buf[:end])
                del buf[:end+1]
                if reply.get('id') == seq:
                    if 'result' not in reply:
                        raise RuntimeError(f'{method} failed: {reply}')
                    return reply['result']

        try:
            target = call('Target.createTarget', url='about:blank')['targetId']
            session = call('Target.attachToTarget', targetId=target, flatten=True)['sessionId']
            call('Network.enable')
            call('Network.setBlockedURLs', urls=['http://*', 'https://*'])
            call('Emulation.setDeviceMetricsOverride', width=int(fields['width']),
                 height=int(fields['height']), deviceScaleFactor=1, mobile=False)
            frame = call('Page.getFrameTree')['frameTree']['frame']['id']
            call('Page.setDocumentContent', frameId=frame, html=html)
            status = call('Runtime.evaluate', awaitPromise=True, returnByValue=True, expression="""
                new Promise(resolve => {
                    function check() {
                        if (window.oops) resolve(['layout failed'])
                        else if (window.done) resolve(window.done)
                        else requestAnimationFrame(check)
                    }
                    check()
                })""")
            errors = status['result']['value']
            if errors:
                raise ValueError(errors)
            return base64.b64decode(call('Page.captureScreenshot', format='png')['data'])
        finally:
            os.close(send)
            os.close(receive)
            proc.wait()


if __name__ == '__main__':
    dest = Path(sys.argv[1] if len(sys.argv) > 1 else 'redraw.png')
    data = draw()
    with dest.open('xb') as out:
        out.write(data)
