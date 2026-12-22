"""Runs PREDICTION_4.md. Writes second_brake.json. --smoke only checks that cutting connections works, on unrelated wires."""
import json, sys, time
from contextlib import contextmanager
import numpy as np
from permission_screen import HERE, MN9, S, SB, Lab, NAMES, full
W, X, Y = 720575940627418387, 720575940645538158, 720575940620103595
BRAKE = [720575940612906518, 720575940639285949]                      # the two CB0480 neurons
BRACT = [f for f, n in NAMES.items() if n == 'bract']


@contextmanager
def cut(b, pre, post):
    """Temporarily remove the connections from pre to post. All brains share this wiring, so nothing may be running."""
    post = np.fromiter(post, int); spots = np.concatenate([b._start[i] + np.flatnonzero(np.isin(b._post[b._start[i]:b._start[i + 1]], post)) for i in pre])
    kept = b._w[spots].copy(); b._w[spots] = 0
    try: yield int(round(abs(kept).sum() / 0.275))
    finally: b._w[spots] = kept


def runs(lab, poke=(), rates=SB, off=(), n=5):
    """200 trials of 1 s (n x 40), optionally with neurons switched off."""
    if off:
        def one(k):
            b = lab.b.fork(90000 + lab.n * 100 + k)
            for c, hz in rates.items(): b.drive(lab.cells[c], hz)
            for i in off: b.silence(i)
            for i in poke: b.lib.sim_rate(b.sim, i, 150.0)
            out = []
            for _ in range(40): b.clear(); out.append(int(b.step(10000)[lab.read]))
            b.close(); return np.array(out, float)
        return np.concatenate(list(lab.pool.map(one, range(n))))
    return np.concatenate(lab.many([full(lab, rates, poke)] * n))


def main():
    t0 = time.time(); out = {}
    if '--smoke' in sys.argv:
        lab = Lab(783); lab.n = 500; b = lab.b; pre, _ = b.inputs(lab.read); before = b._w.copy()
        a = runs(lab, rates=S, n=2).mean()
        with cut(b, pre, [lab.read]) as c: z = runs(lab, rates=S, n=2).mean()
        r = runs(lab, rates=S, n=2).mean(); print(f'sugar {a:.1f}, all {c} synapses onto MN9 cut {z:.1f}, restored {r:.1f}', np.array_equal(before, b._w))
        assert z == 0 and abs(a - r) < 4 and np.array_equal(before, b._w); return
    for v in (783, 630):
        lab = Lab(v); lab.n = 600 + v; b, at = lab.b, lab.at; rng = np.random.default_rng(21); brake = [at[f] for f in BRAKE]; bract = [at[f] for f in BRACT if f in at]
        s, sb = runs(lab, rates=S), runs(lab)
        def rec(x):
            q = lambda a: a[rng.integers(0, len(a), len(a))].mean()
            bs = [(q(x) - m) / (q(s) - m) for m in (q(sb) for _ in range(2000))]
            return [round(float((x.mean() - sb.mean()) / (s.mean() - sb.mean())), 3), [round(float(p), 3) for p in np.percentile(bs, [2.5, 97.5])]]
        r = dict(sugar=round(s.mean(), 1), sugar_bitter=round(sb.mean(), 1), brake_off=rec(runs(lab, off=brake)), brake_off_sugar_only_hz=round(runs(lab, rates=S, off=brake).mean(), 1))
        with cut(b, brake, bract) as c: r['brake_to_bract_cut'] = rec(runs(lab)); r['brake_to_bract_synapses'] = c
        for name, pair in (('Whisker+CB0036', [at[W], at[X]]), ('Whisker+CB0585', [at[W], at[Y]])):
            p = dict(intact=rec(runs(lab, pair)), with_brake_off=rec(runs(lab, pair, off=brake)))
            with cut(b, pair, brake) as c: p['wires_to_brake_cut'] = rec(runs(lab, pair)); p['synapses_cut'] = c
            others = {}
            for i in pair:
                for q, w in zip(*b.outputs(i)):
                    if int(q) not in brake and int(q) != lab.read: others[int(q)] = others.get(int(q), 0) + abs(int(w))
            ctrl = []
            for _ in range(10):                                        # same number of synapses, other targets
                pick, tot = [], 0
                for q in rng.permutation(list(others)):
                    pick.append(int(q)); tot += others[int(q)]
                    if tot >= c: break
                with cut(b, pair, pick): ctrl.append(rec(runs(lab, pair, n=2))[0])
            p['control_cuts'] = ctrl; r[name] = p
        P = [r['Whisker+CB0036'], r['Whisker+CB0585']]
        r['predictions'] = {'1 brake off >= 40%': r['brake_off'][0] >= .4,
                            '2a cutting wires to brake removes at least half': all(p['wires_to_brake_cut'][0] <= p['intact'][0] / 2 for p in P),
                            '2b control cuts remove under a quarter on average': all(np.mean(p['control_cuts']) > p['intact'][0] * .75 for p in P),
                            '3 cutting brake to Bract gives at least half of brake off': r['brake_to_bract_cut'][0] >= r['brake_off'][0] / 2}
        out[v] = r; print(v, json.dumps(r, indent=1, default=bool), f'{time.time() - t0:.0f}s', flush=True)
    (HERE / 'second_brake.json').write_text(json.dumps(out, indent=1, default=bool))


if __name__ == '__main__': main()
