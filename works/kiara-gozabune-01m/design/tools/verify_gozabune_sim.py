# 高松藩御座船（gozabune）步驟 15／試航 無頭 Chrome CDP 模擬驗證（?debug=1&prefs=0）
import argparse
import base64
import functools
import http.server
import json
import os
import shutil
import socket
import socketserver
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')

CHROME_PATHS = [
    c for c in [os.environ.get('BS_CHROME')]
    + [shutil.which(n) for n in ('google-chrome', 'chromium', 'chrome-headless-shell')]
    if c
] + [
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
]

HERE = os.path.dirname(os.path.abspath(__file__))
OVERLAYS = os.path.normpath(os.path.join(HERE, '..', 'overlays'))
DEFAULT_ROOT = r'D:\Unity\Blocksail\external\.wt-kiara-gozabune'


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass


class WS:
    def __init__(self, url):
        u = urllib.parse.urlparse(url)
        self.s = socket.create_connection((u.hostname, u.port), timeout=180)
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((
            f'GET {u.path} HTTP/1.1\r\n'
            f'Host: {u.hostname}:{u.port}\r\n'
            f'Upgrade: websocket\r\n'
            f'Connection: Upgrade\r\n'
            f'Sec-WebSocket-Key: {key}\r\n'
            f'Sec-WebSocket-Version: 13\r\n\r\n'
        ).encode())
        buf = b''
        while b'\r\n\r\n' not in buf:
            buf += self.s.recv(4096)
        self.rest = buf.split(b'\r\n\r\n', 1)[1]
        self.n = 0

    def _read(self, k):
        while len(self.rest) < k:
            c = self.s.recv(1 << 20)
            if not c:
                raise IOError('CDP WebSocket disconnected')
            self.rest += c
        out, self.rest = self.rest[:k], self.rest[k:]
        return out

    def send(self, obj):
        data = json.dumps(obj).encode()
        mask = os.urandom(4)
        n = len(data)
        if n < 126:
            hdr = struct.pack('!BB', 0x81, 0x80 | n)
        elif n < 65536:
            hdr = struct.pack('!BBH', 0x81, 0x80 | 126, n)
        else:
            hdr = struct.pack('!BBQ', 0x81, 0x80 | 127, n)
        self.s.sendall(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def recv(self):
        msg = b''
        while True:
            b0, b1 = self._read(2)
            n = b1 & 0x7f
            if n == 126:
                n = struct.unpack('!H', self._read(2))[0]
            elif n == 127:
                n = struct.unpack('!Q', self._read(8))[0]
            msg += self._read(n)
            if b0 & 0x80:
                return json.loads(msg.decode('utf-8'))

    def call(self, method, params=None):
        self.n += 1
        cid = self.n
        self.send({'id': cid, 'method': method, 'params': params or {}})
        while True:
            r = self.recv()
            if r.get('id') == cid:
                if 'error' in r:
                    raise RuntimeError(f'CDP {method} error: {r["error"]}')
                return r.get('result', {})

    def js(self, expr):
        r = self.call('Runtime.evaluate', {
            'expression': expr,
            'returnByValue': True,
            'awaitPromise': True,
        })
        if 'exceptionDetails' in r:
            raise RuntimeError(f'JS exception: {json.dumps(r["exceptionDetails"], ensure_ascii=False)}')
        return r.get('result', {}).get('value')

    def shot(self, path):
        r = self.call('Page.captureScreenshot', {'format': 'png'})
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(base64.b64decode(r['data']))

    def close(self):
        try:
            self.s.close()
        except Exception:
            pass


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def run_browser_session(base_url, fn):
    chrome = next((c for c in CHROME_PATHS if os.path.exists(c)), None)
    if not chrome:
        raise RuntimeError('Chrome executable not found')
    cdp_port = free_port()
    prof = tempfile.mkdtemp(prefix='goza_sim_')
    proc = subprocess.Popen(
        [
            chrome,
            '--headless=new',
            '--no-first-run',
            f'--user-data-dir={prof}',
            f'--remote-debugging-port={cdp_port}',
            '--remote-allow-origins=*',
            '--window-size=1280,800',
            '--autoplay-policy=no-user-gesture-required',
            base_url,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    ws = None
    try:
        tabs = None
        for _ in range(100):
            try:
                tabs = json.load(urllib.request.urlopen(f'http://127.0.0.1:{cdp_port}/json', timeout=2))
                if any(t.get('type') == 'page' for t in tabs):
                    break
            except OSError:
                pass
            time.sleep(0.2)
        page = next(t for t in tabs if t.get('type') == 'page')
        ws = WS(page['webSocketDebuggerUrl'])
        ws.call('Page.enable')
        ws.call('Runtime.enable')
        for _ in range(150):
            if ws.js('typeof window.__game === "object" && document.readyState === "complete"'):
                break
            time.sleep(0.2)
        return fn(ws)
    finally:
        if ws:
            ws.close()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        shutil.rmtree(prof, ignore_errors=True)


def wait_load(ws, url):
    ws.call('Page.navigate', {'url': url})
    for _ in range(150):
        time.sleep(0.2)
        if ws.js('typeof window.__game === "object" && document.readyState === "complete"'):
            return
    raise RuntimeError('Timeout waiting for __game on ' + url)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=DEFAULT_ROOT)
    args = ap.parse_args()

    handler = functools.partial(QuietHandler, directory=args.root)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()

    try:
        results = {}

        def test_day(ws):
            # 1) Load gozabune vs bezaisen
            spawn = ws.js('''
              Promise.all([__game.loadHull('gozabune'), __game.loadHull('bezaisen')]).then(function () {
                var fl = __game.fleet([{team:'blue', hull:'gozabune'}, {team:'red', hull:'bezaisen'}], 'eve');
                __game.run(2);
                var st = __game.stats().ships[0];
                var sh = __game.ships()[0];
                return {
                  fleet: fl,
                  lostModels: __game.lostModels(0),
                  ropesFloat: __game.ropes(0),
                  ropesStatic: __game.ropes(0, true),
                  sailDev: __game.sailDev(0),
                  oars: sh.models.filter(function(m){ return m.kind === 'oar'; }).length,
                  crew: st.crew,
                  able: st.able,
                  sails: sh.sails.length,
                  drive: __game.drive(0),
                  zw: sh.T.zw,
                  disp: +sh.T.disp.toFixed(2),
                  role: sh.T.role,
                  cargoT: sh.T.cargoT,
                };
              })
            ''')
            results['spawn'] = spawn

            # 2) Pure oar propulsion (switch to manual sailMode, pointerdown/up sailDn to furl stage 0) + telegraph full ahead
            oar_only = ws.js('''
              (function () {
                document.querySelector('[data-act="sailMode"]').click();
                var btnDn = document.querySelector('[data-act="sailDn"]');
                for (var k = 0; k < 4; k++) {
                  btnDn.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerId: 10 + k }));
                  btnDn.dispatchEvent(new PointerEvent('pointerup', { bubbles: true, pointerId: 10 + k }));
                }
                __game.drive(0, { tele: 0 });
                __game.run(12);
                var st = __game.stats().ships[0];
                var dr = __game.drive(0);
                __game.cam({ yaw: -2.4, pitch: 0.25, dist: 34 });
                return {
                  sailSet: st.sailSet,
                  sailFrac: st.sail,
                  knots: st.knots,
                  driveKind: dr.kind,
                  oarsOk: dr.P ? dr.P.filter(function(p){ return p.kind === 'oar'; }).length : null,
                  x: st.x, z: st.z,
                  lostModels: __game.lostModels(0),
                  ropesFloat: __game.ropes(0),
                };
              })()
            ''')
            ws.shot(os.path.join(OVERLAYS, 'sim_stage0_furled_oars.png'))
            results['oar_only'] = oar_only

            # 3) Sail stages progression + wind (beam/quartering wind 55 deg, s0=1.2)
            sail_stages = ws.js('''
              (function () {
                __game.wind(55, 1.2);
                var btnUp = document.querySelector('[data-act="sailUp"]');
                var steps = [];
                for (var s = 1; s <= 3; s++) {
                  btnUp.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerId: 20 + s }));
                  btnUp.dispatchEvent(new PointerEvent('pointerup', { bubbles: true, pointerId: 20 + s }));
                  __game.run(6);
                  var st = __game.stats().ships[0];
                  steps.push({ step: s, sailSet: st.sailSet, sail: st.sail, knots: st.knots });
                }
                __game.run(8);
                var stEnd = __game.stats().ships[0];
                __game.cam({ yaw: -2.4, pitch: 0.22, dist: 36 });
                return {
                  steps: steps,
                  final: { sailSet: stEnd.sailSet, sail: stEnd.sail, knots: stEnd.knots },
                  lostModels: __game.lostModels(0),
                  ropesFloat: __game.ropes(0),
                  sailDev: __game.sailDev(0),
                };
              })()
            ''')
            ws.shot(os.path.join(OVERLAYS, 'sim_stage3_fullsail.png'))
            results['sail_stages'] = sail_stages

            # 4) Rudder + differential oar turning (port then starboard)
            turn = ws.js('''
              (function () {
                var sh = __game.ships()[0];
                var y0 = sh.yaw;
                var btnL = document.querySelector('[data-act="ruddL"]');
                btnL.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerId: 1 }));
                __game.run(6);
                var hL = __game.helm(0);
                var yL = sh.yaw;
                btnL.dispatchEvent(new PointerEvent('pointerup', { bubbles: true, pointerId: 1 }));

                var btnR = document.querySelector('[data-act="ruddR"]');
                btnR.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerId: 2 }));
                __game.run(8);
                var hR = __game.helm(0);
                var yR = sh.yaw;
                btnR.dispatchEvent(new PointerEvent('pointerup', { bubbles: true, pointerId: 2 }));
                return {
                  yaw0: +y0.toFixed(3), yawAfterPort: +yL.toFixed(3), yawAfterStbd: +yR.toFixed(3),
                  dYawPortDeg: +((yL - y0) * 180 / Math.PI).toFixed(2),
                  dYawStbdDeg: +((yR - yL) * 180 / Math.PI).toFixed(2),
                  helmPort: hL, helmStbd: hR,
                };
              })()
            ''')
            results['turn'] = turn

            # 5) Anchor drop & weigh
            anchor = ws.js('''
              (function () {
                var btnA = document.querySelector('[data-act="ancAll"]');
                var kBefore = __game.stats().ships[0].knots;
                btnA.click();
                __game.run(10);
                var chDrop = __game.chains(0);
                var kDrop = __game.stats().ships[0].knots;
                btnA.click();
                __game.drive(0, { tele: 0 });
                __game.run(12);
                var chWeigh = __game.chains(0);
                var kWeigh = __game.stats().ships[0].knots;
                return { kBefore: kBefore, kDrop: kDrop, chDrop: chDrop, kWeigh: kWeigh, chWeigh: chWeigh };
              })()
            ''')
            results['anchor'] = anchor

            # 6) Flooding / leak check (level + 10 deg heel)
            leak = ws.js('''
              (function () {
                var l0 = __game.leak(0, 0);
                var l10 = __game.leak(10, 0);
                return {
                  heel0_first: l0.first,
                  heel0_sinkT: l0.sinkT,
                  heel10_first: l10.first,
                };
              })()
            ''')
            results['leak'] = leak

            # 7) Nation flag swap
            nation = ws.js('''
              (function () {
                var n0 = __game.nation(0);
                var nEs = __game.nation(0, 'spain');
                __game.run(1);
                var nBack = __game.nation(0, null);
                return { initial: n0, spain: nEs, restored: nBack };
              })()
            ''')
            results['nation'] = nation

            # 8) FPS dock-to-goza circulation + hold & upper ladder test
            fps = ws.js('''
              (function () {
                __game.fp(1, [156, 48, 27], 0);
                var f0 = __game.fpRun(0.5);
                var navGangway = __game.navReg(0, [156, 52, 27], [150, 75, 27]);
                var fUpper = __game.fp(null, [138, 75, 49], 0.2);
                var fUpperAfter = __game.fpRun(0.5);
                var navUpper = __game.navReg(0, [138, 75, 49], [120, 56, 49]);
                var fVer = __game.fp(null, [120, 56, 49], 0.5);
                var fVerAfter = __game.fpRun(0.5);
                __game.live(0.1);
                var fHold = __game.fp(null, [174, 75, 6], 0);
                var fHoldAfter = __game.fpRun(0.5);
                var navHold = __game.navReg(0, [174, 75, 6], [100, 75, 6]);
                var lads = __game.ladders(0);
                var hds = __game.hands(0);
                return {
                  gangway: f0,
                  navGangway: navGangway,
                  upper: fUpperAfter,
                  navUpper: navUpper,
                  verandah: fVerAfter,
                  hold: fHoldAfter,
                  navHold: navHold,
                  ladders: lads,
                  hands: hds,
                };
              })()
            ''')
            ws.js('__game.fp(1, [120, 56, 49], 0.4); __game.live(0.1);')
            ws.shot(os.path.join(OVERLAYS, 'sim_fps_goza.png'))
            ws.js('__game.fp(0);')
            results['fps'] = fps

            # 9) Night mode lanterns + gangway lights
            night_url = f'http://127.0.0.1:{port}/index.html?debug=1&prefs=0&tod=22&shiplamps=tod'
            wait_load(ws, night_url)
            night = ws.js('''
              Promise.all([__game.loadHull('gozabune'), __game.loadHull('bezaisen')]).then(function () {
                __game.fleet([{team:'blue', hull:'gozabune'}, {team:'red', hull:'bezaisen'}], 'eve');
                __game.run(2);
                __game.cam({ yaw: -2.4, pitch: 0.25, dist: 34 });
                return { shipwin: __game.shipwin(), lostModels: __game.lostModels(0) };
              })
            ''')
            ws.shot(os.path.join(OVERLAYS, 'sim_night_lamps.png'))
            results['night'] = night

        day_url = f'http://127.0.0.1:{port}/index.html?debug=1&prefs=0'
        run_browser_session(day_url, test_day)
        out_path = os.path.join(HERE, '..', 'verify_sim.json')
        with open(out_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(json.dumps(results, ensure_ascii=False, indent=2))
    finally:
        httpd.shutdown()


if __name__ == '__main__':
    main()
