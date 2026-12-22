"""Runs PREDICTION_2.md. Writes permission_results.json and permission_neurons.csv."""
import csv, json, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'simulator'))
from brain import Brain
from neurons import groups
MN9, SCAPULA, PHANTOM = 720575940660219265, 720575940624600840, [720575940637763135, 720575940616103218]
SENSES, NAMES, _, _ = groups(); HZ = 150.0


class Lab:
    def __init__(self, version, workers=6):
        self.b = Brain(version=version); self.at = self.b.index
        shared = set(pd.read_csv(HERE.parent / '2023_03_23_completeness_630_final.csv', index_col=0).index) & set(pd.read_csv(HERE.parent / 'Completeness_783.csv', index_col=0).index)
        self.cells = {k: [f for f in SENSES[k] if f in shared] for k in ('sugar', 'bitter')}
        self.read = self.at[MN9]; self.pool = ThreadPoolExecutor(workers); self.tl = threading.local(); self.n = 0; self.lock = threading.Lock()

    def one(self, job):
        rates, poke, trials, steps = job
        t = self.tl
        if not hasattr(t, 'b'):
            with self.lock: self.n += 1; k = self.n
            t.b = self.b.fork(7000 + k); t.r = {'sugar': 0, 'bitter': 0}
        for k in t.r:
            if t.r[k] != rates.get(k, 0): t.b.drive(self.cells[k], rates.get(k, 0)); t.r[k] = rates.get(k, 0)
        for i in poke: t.b.lib.sim_rate(t.b.sim, i, HZ)
        out = []
        for _ in range(trials): t.b.clear(); out.append(int(t.b.step(steps)[self.read]))
        for i in poke: t.b.lib.sim_rate(t.b.sim, i, 0)
        return np.array(out, float)

    def many(self, jobs): return list(self.pool.map(self.one, jobs, chunksize=1))


S, SB = dict(sugar=150), dict(sugar=150, bitter=150)
full = lambda lab, r, p=(), n=40: (r, list(p), n, 10000)


def main():
    t0 = time.time(); lab = Lab(783); b = lab.b; at = lab.at
    parts = lab.many([full(lab, S, n=20)] * 4 + [full(lab, SB, n=20)] * 4); s, sb = (np.concatenate(p).mean() for p in (parts[:4], parts[4:]))
    rec = lambda r: round(float((r.mean() - sb) / (s - sb)), 3)
    # Test A
    P = [at[f] for f in PHANTOM]; sign = np.zeros(b.n); has = np.diff(b._start) > 0; sign[has] = np.sign(b._w[b._start[:-1][has]])
    who, w = b.inputs(at[SCAPULA]); rivals = [int(i) for i, x in zip(who, w) if x <= -20 and i not in P]
    rng = np.random.default_rng(5); rand = [int(i) for i in rng.choice(np.flatnonzero((sign < 0) & (np.diff(b._start) >= 100)), 20, replace=False)]
    got = lab.many([full(lab, SB, P), full(lab, SB, P[:1]), full(lab, SB, P[1:]), full(lab, {}, P), full(lab, S, P)] + [full(lab, SB, [i]) for i in rivals + rand])
    A = dict(sugar=round(s, 1), sugar_bitter=round(sb, 1), phantom_both=rec(got[0]), phantom_single=[rec(got[1]), rec(got[2])], phantom_no_taste_hz=got[3].mean(), phantom_sugar_only_hz=got[4].mean(),
             other_scapula_inhibitors={str(b.ids[i]): rec(r) for i, r in zip(rivals, got[5:])}, random_inhibitory=[rec(r) for r in got[5 + len(rivals):]])
    print(json.dumps(A, indent=1), flush=True)
    # Test B
    sens = {at[f] for v in SENSES.values() for f in v if f in at}; cand = [int(i) for i in np.flatnonzero(has) if int(i) not in sens and int(i) != lab.read]
    hits, step = [], 6000
    for k in range(0, len(cand), step):
        part = cand[k:k + step]; hits += [i for i, r in zip(part, lab.many([(SB, [i], 1, 5000) for i in part])) if r[0] >= 10]
        print(f'{k + len(part)}/{len(cand)} hits {len(hits)} {time.time() - t0:.0f}s', flush=True)
    r1 = lab.many([full(lab, SB, [i]) for i in hits]); keep = [(i, rec(r)) for i, r in zip(hits, r1) if rec(r) >= .5]
    alone = lab.many([full(lab, {}, [i], 20) for i, _ in keep])
    old = Lab(630); o_s, o_sb = (r.mean() for r in old.many([full(old, S), full(old, SB)])); rows = []
    can = [int(b.ids[i]) in old.at for i, _ in keep]; ids = [old.at[int(b.ids[i])] for (i, _), c in zip(keep, can) if c]
    v6 = iter(zip(old.many([full(old, SB, [i]) for i in ids]), old.many([full(old, {}, [i], 20) for i in ids])))
    for (i, r), a, c in zip(keep, alone, can):
        q = next(v6) if c else None; r6 = round(float((q[0].mean() - o_sb) / (o_s - o_sb)), 3) if c else None; a6 = float(q[1].mean()) if c else None
        quiet = a.mean() < 5; kind = 'driver' if not quiet else 'permission' if c and r6 >= .5 and a6 < 5 else 'permission (v783 only, ID not in v630)' if not c else 'not confirmed in v630'
        rows.append(dict(flywire_id=str(b.ids[i]), name=NAMES.get(int(b.ids[i]), ''), kind=kind, recovery_v783=r, no_taste_hz_v783=round(float(a.mean()), 1), recovery_v630=r6, no_taste_hz_v630=a6, inhibitory=bool(sign[i] < 0)))
    rows.sort(key=lambda d: (d['kind'], -d['recovery_v783']))
    with open(HERE / 'permission_neurons.csv', 'w', newline='') as f: w = csv.DictWriter(f, rows[0].keys() if rows else ['none']); w.writeheader(); w.writerows(rows)
    kinds = pd.Series([r['kind'] for r in rows]).value_counts().to_dict() if rows else {}
    (HERE / 'permission_results.json').write_text(json.dumps(dict(test_A=A, screened=len(cand), first_pass=len(hits), kinds=kinds), indent=1))
    print(kinds); [print(r) for r in rows if r['kind'] != 'driver']; print('seconds', round(time.time() - t0))


if __name__ == '__main__': main()
