"""Live fruit fly brain simulator. Serves a page on this computer only."""
import base64, json, os, socket, sys, threading, time, webbrowser
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import parse_qs, urlparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import numpy as np
from brain import Brain, MN9, cell_types, notebook_groups, HERE

PORT = int(os.environ.get('FLY_PORT', 8791))
FRAME = 0.05          # wall seconds per screen update
MEMORY = 250.0        # ms of brain time over which firing rates are averaged

with socket.socket() as probe:
    if probe.connect_ex(('127.0.0.1', PORT)) == 0:
        sys.exit(f'Port {PORT} is busy. The simulator may already be open at http://127.0.0.1:{PORT}')
print('Waking up the fly (loading 14.7 million connections)...', flush=True)
brain = Brain(seed=time.time_ns() % 2**31)
lists, single = notebook_groups()
SENSES = {'sugar': lists['neu_sugar'], 'bitter': lists['neu_bitter'], 'water': lists['neu_water'],
          'ir94e': lists['neu_ir94e'],
          'touch': lists['neu_JON_CE'] + lists['neu_JON_F'] + lists['neu_JON_D_m']}
LABELS = {'sugar': 'sugar taste', 'bitter': 'bitter taste', 'water': 'water taste', 'ir94e': 'Ir94e taste', 'touch': 'antenna touch'}
names = {}
for kind, ids in cell_types().items():
    for f in ids: names[int(f)] = str(kind)
for key, ids in SENSES.items():
    for j, f in enumerate(ids): names[f] = f'{LABELS[key]} {j + 1}'
names.update({MN9[0]: 'MN9 feeding motor', MN9[1]: 'MN9 feeding motor (other side)',
              single['id_DN1_1']: 'aDN1 grooming command', single['id_DN2_l']: 'aDN2 grooming command',
              single['id_aBN1']: 'aBN1 grooming'})
sensory = {brain.index[f] for ids in SENSES.values() for f in ids}
FEED = [brain.index[f] for f in MN9]
GROOM = [brain.index[single['id_DN1_1']], brain.index[single['id_DN2_l']]]

lock = threading.Lock()
fresh = threading.Condition()
state = {'rates': {k: 0 for k in SENSES}, 'silenced': [], 'poked': [], 'speed': 0.25, 'paused': False}
smooth = np.zeros(brain.n)
clock, serial, frame = 0.0, 0, b'{}'
POKE = 150.0           # Hz, for poking a single neuron
test = {}


def describe(i):
    f = int(brain.ids[i])
    return {'i': int(i), 'id': str(f), 'name': names.get(f, ''), 'sense': int(i) in sensory}


def loop():
    global clock, serial, frame
    due = time.perf_counter()
    while True:
        with lock:
            t0, ms = time.perf_counter(), 0.0
            counts = np.zeros(brain.n, np.int32)
            if not state['paused']:
                # Small slices, so a busy brain slows down instead of freezing the page.
                target = FRAME * 1000 * state['speed']
                while ms < target - 1e-6 and time.perf_counter() - t0 < FRAME * 0.8:
                    piece = min(2.5, target - ms)
                    counts += brain.step(max(1, round(piece * 10))); ms += piece
                keep = np.exp(-ms / MEMORY)
                smooth[:] = smooth * keep + counts / ms * 1000 * (1 - keep)
                clock += ms
            hit = np.flatnonzero(counts)
            top = np.argpartition(smooth, -400)[-400:]
            top = top[np.argsort(-smooth[top])]
            inner = [i for i in top if int(i) not in sensory][:40]     # keep both kinds, so poked
            outer = [i for i in top if int(i) in sensory][:40]         # neurons never crowd out the rest
            top = sorted(inner + outer, key=lambda i: -smooth[i])
            top = [dict(describe(i), hz=round(float(smooth[i]), 1)) for i in top if smooth[i] > 0.5]
            data = {'t': round(clock, 1), 'ms': round(ms, 1), 'spikes': int(counts.sum()),
                    'active': int((smooth > 1).sum()), 'feed': round(float(smooth[FEED].mean()), 1),
                    'groom': round(float(smooth[GROOM].mean()), 1), 'top': top,
                    'hit': base64.b64encode(hit.astype('<u4').tobytes()).decode(),
                    'state': dict(state, silenced=[describe(i) for i in state['silenced']],
                                  poked=[describe(i) for i in state['poked']]), 'test': test}
        with fresh:
            frame = json.dumps(data).encode(); serial += 1; fresh.notify_all()
        due = max(due + FRAME, time.perf_counter() + 0.005)
        time.sleep(due - time.perf_counter() if due > time.perf_counter() else 0)


def number(v, lo, hi):
    v = float(v)
    if not lo <= v <= hi: raise ValueError('out of range')
    return v


def command(msg):
    global clock
    with lock:
        for k, hz in msg.get('rates', {}).items():
            hz = number(hz, 0, 200)
            brain.drive(SENSES[k], hz); state['rates'][k] = hz
        if 'speed' in msg: state['speed'] = number(msg['speed'], 0.02, 1)
        if 'paused' in msg: state['paused'] = bool(msg['paused'])
        if 'silence' in msg:
            i = int(number(msg['silence'], 0, brain.n - 1)); off = i not in state['silenced']
            brain.silence(i, off)
            state['silenced'].append(i) if off else state['silenced'].remove(i)
        if 'poke' in msg:
            i = int(number(msg['poke'], 0, brain.n - 1))
            if i in sensory: raise ValueError('use the senses instead')
            on = i not in state['poked']
            brain.lib.sim_rate(brain.sim, i, POKE if on else 0)
            state['poked'].append(i) if on else state['poked'].remove(i)
        if msg.get('reset'):
            for i in state['poked']: brain.lib.sim_rate(brain.sim, i, 0)
            for ids in SENSES.values(): brain.drive(ids, 0)
            for i in state['silenced']: brain.silence(i, False)
            state.update(rates={k: 0 for k in SENSES}, silenced=[], poked=[], paused=False)
            brain.clear(); smooth[:] = 0; clock = 0.0
    if msg.get('test') and not test.get('running'):
        test.clear(); test.update(running=True, done=0, total=1)
        threading.Thread(target=fuse_test, daemon=True).start()


def circuit(size=44, links=150):
    """The busiest neurons laid out by how many hops they are from the senses."""
    with lock:
        hz = smooth.copy(); on = [k for k, v in state['rates'].items() if v > 0]
        extra = state['poked'] + state['silenced']
    out = [i for i in FEED + GROOM if hz[i] > 1]
    busy = [int(i) for i in np.argsort(-hz)[:600] if hz[i] > 3 and int(i) not in sensory and int(i) not in out][:size]
    busy += [i for i in extra if i not in busy and i not in out]
    real = busy + out
    where = {i: j for j, i in enumerate(real)}
    edges = []                                          # (from, to, synapses); senses are 's:<name>'
    def gather(source, cells):
        total = {}
        for c in cells:
            for p, w in zip(*brain.outputs(c)):
                if int(p) in where: total[int(p)] = total.get(int(p), 0) + int(w)
        edges.extend((source, p, w) for p, w in total.items() if abs(w) >= 5 and p != source)
    for k in on: gather('s:' + k, [brain.index[f] for f in SENSES[k]])
    for i in real: gather(i, [i])
    hop, wave = {}, ['s:' + k for k in on] + [i for i in state['poked'] if i in where]
    depth = 0
    for i in wave: hop[i] = 0
    while wave:
        depth += 1
        wave = list({b for a, b, w in edges if w > 0 and a in wave and b not in hop})
        for i in wave: hop[i] = depth
    column = {i: 4 if i in out else min(3, max(hop.get(i, 3), 0 if i in extra else 1)) for i in real}
    column.update({'s:' + k: 0 for k in on})
    edges = sorted(edges, key=lambda e: -abs(e[2]))
    kept = edges[:links] + [e for e in edges[links:] if e[1] in out][:20]
    y = {}
    cols = [[i for i in column if column[i] == c] for c in range(5)]
    for col in cols:
        for r, i in enumerate(col): y[i] = (r + .5) / len(col)
    for _ in range(6):                                  # pull linked neurons level with each other
        for col in cols:
            pull = {i: np.average([y[b if a == i else a] for a, b, w in kept if i in (a, b)] or [y[i]]) for i in col}
            for r, i in enumerate(sorted(col, key=pull.get)): y[i] = (r + .5) / len(col)
    nodes = [dict(describe(i), x=column[i], y=y[i], hz=round(float(hz[i]), 1), out=i in out) if not isinstance(i, str)
             else {'i': i, 'name': LABELS[i[2:]], 'x': 0, 'y': y[i], 'hz': state['rates'][i[2:]], 'group': i[2:]} for i in column]
    return {'nodes': nodes, 'edges': kept}


def inspect(i):
    def strongest(pair):
        who, w = pair; best = np.argsort(-np.abs(w))[:6]
        return [dict(describe(who[j]), syn=int(w[j]), hz=round(float(smooth[who[j]]), 1)) for j in best]
    a, b = brain.inputs(i), brain.outputs(i)
    return dict(describe(i), hz=round(float(smooth[i]), 1), n_in=len(a[0]), n_out=len(b[0]),
                inputs=strongest(a), outputs=strongest(b), silenced=i in state['silenced'], poked=i in state['poked'])


def fuse_test(tries=6, base_tries=24, most=100):
    """Switch off each busy neuron in turn (in copies of the brain) and measure the behaviour."""
    try:
        with lock:
            hz = smooth.copy(); rates = dict(state['rates']); off = list(state['silenced']); poked = list(state['poked'])
        feeding = hz[FEED].mean() >= hz[GROOM].mean()
        read = FEED if feeding else GROOM
        if hz[read].mean() < 5:
            test['error'] = 'Give the fly sugar or dust first, so there is a behaviour to test.'; return
        picks = [int(i) for i in np.argsort(-hz) if hz[i] > 5 and int(i) not in sensory and int(i) not in read + off][:most]
        jobs = [(None, tries)] * (base_tries // tries) + [(i, tries) for i in picks]
        test.update(total=len(jobs), what='feeding' if feeding else 'grooming')
        def run(job):
            seed, (cut, n) = job; b = brain.fork(1000 + seed)
            try:
                for k, v in rates.items():
                    if v: b.drive(SENSES[k], v)
                for i in poked: b.lib.sim_rate(b.sim, i, POKE)
                for i in off + ([cut] if cut is not None else []): b.silence(i)
                res = []
                for _ in range(n): b.clear(); res.append(b.step(10000)[read].mean())
            finally: b.close()
            with lock: test['done'] += 1
            return cut, res
        with ThreadPoolExecutor(3) as pool: got = list(pool.map(run, enumerate(jobs)))
        base = np.concatenate([r for c, r in got if c is None]); rows = []
        for c, r in got:
            if c is None: continue
            change = np.mean(r) - base.mean()
            noise = max(base.std(ddof=1), np.std(r, ddof=1)) * np.sqrt(1 / tries + 1 / len(base))
            if abs(change) > 3.5 * noise and abs(change) > 1: rows.append(dict(describe(c), change=round(float(change), 1)))
        rows.sort(key=lambda d: -abs(d['change']))
        test.update(base=round(float(base.mean()), 1), tested=len(picks), mattered=len(rows), rows=rows[:12])
    except Exception as e: test['error'] = f'The test failed: {e}'
    finally: test['running'] = False


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def allowed(self):
        # Refuse requests that other websites could trigger.
        ok = self.headers.get('Host') in (f'127.0.0.1:{PORT}', f'localhost:{PORT}')
        if not ok: self.send_error(403)
        return ok

    def reply(self, body, kind, code=200):
        self.send_response(code); self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-store')
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        if not self.allowed(): return
        if self.path == '/':
            return self.reply((HERE / 'index.html').read_bytes(), 'text/html; charset=utf-8')
        url = urlparse(self.path)
        if url.path == '/circuit': return self.reply(json.dumps(circuit()).encode(), 'application/json')
        if url.path == '/neuron':
            try: i = int(number(parse_qs(url.query)['i'][0], 0, brain.n - 1))
            except (KeyError, ValueError): return self.send_error(400)
            return self.reply(json.dumps(inspect(i)).encode(), 'application/json')
        if url.path != '/live': return self.send_error(404)
        self.send_response(200); self.send_header('Content-Type', 'text/event-stream')
        self.send_header('Cache-Control', 'no-store'); self.end_headers()
        seen = -1
        try:
            while True:
                with fresh:
                    fresh.wait_for(lambda: serial != seen, timeout=5); seen, body = serial, frame
                self.wfile.write(b'data: ' + body + b'\n\n'); self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError): pass

    def do_POST(self):
        if not self.allowed(): return
        if self.path != '/command' or self.headers.get('Content-Type') != 'application/json': return self.send_error(400)
        try:
            command(json.loads(self.rfile.read(min(int(self.headers.get('Content-Length', 0)), 10000))))
        except (ValueError, KeyError, TypeError, AttributeError): return self.send_error(400)
        self.reply(b'{}', 'application/json')


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == '__main__':
    server = Server(('127.0.0.1', PORT), Handler)
    threading.Thread(target=loop, daemon=True).start()
    print(f'Ready: http://127.0.0.1:{PORT}   (press Ctrl+C here to stop)', flush=True)
    if '--no-browser' not in sys.argv: webbrowser.open(f'http://127.0.0.1:{PORT}')
    try: server.serve_forever()
    except KeyboardInterrupt: print('\nFly asleep.')
