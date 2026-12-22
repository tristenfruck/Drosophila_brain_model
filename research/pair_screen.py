"""Runs PREDICTION_3.md. Writes pair_results.json and pairs.csv. --smoke tests the code on random neurons only; --pool lists the pool."""
import csv, json, sys, time
from itertools import combinations
import numpy as np
from permission_screen import HERE, HZ, SCAPULA, SENSES, SB, S, NAMES, Lab, full

BRAKES = [720575940624600840, 720575940640589171, 720575940612906518, 720575940639285949, 720575940626495746]


def pool_of(lab):
    b, at = lab.b, lab.at; has = np.diff(b._start) > 0; sign = np.zeros(b.n); sign[has] = np.sign(b._w[b._start[:-1][has]])
    skip = {at[f] for v in SENSES.values() for f in v if f in at} | {lab.read} | {at[f] for f in BRAKES}
    total = {}
    for f in BRAKES:
        for i, w in zip(*b.inputs(at[f])):
            if w < 0 and int(i) not in skip: total[int(i)] = total.get(int(i), 0) - int(w)
    pool = sorted((i for i, w in total.items() if w >= 20), key=lambda i: -total[i])[:200]
    rest = [int(i) for i in np.flatnonzero((sign < 0) & (np.diff(b._start) >= 100)) if int(i) not in skip and int(i) not in total]
    return pool, rest


def main():
    t0 = time.time(); smoke = '--smoke' in sys.argv; lab = Lab(783); lab.n = 100; b = lab.b
    pool, rest = pool_of(lab); rng = np.random.default_rng(11); print('pool', len(pool), 'pairs', len(pool) * (len(pool) - 1) // 2, flush=True)
    if '--pool' in sys.argv: return
    if smoke: pool = [int(i) for i in rng.choice(rest, 8, replace=False)]
    base = lab.many([full(lab, S, n=20)] * 4 + [full(lab, SB, n=20)] * 4); s, sb = (np.concatenate(p).mean() for p in (base[:4], base[4:]))
    rec = lambda r: round(float((r.mean() - sb) / (s - sb)), 3)
    single = dict(zip(pool, map(rec, lab.many([full(lab, SB, [i]) for i in pool]))))
    pairs = list(combinations(pool, 2)); quick = []
    for k in range(0, len(pairs), 2000):
        quick += [r.mean() * 2 for r in lab.many([(SB, p, 2, 5000) for p in pairs[k:k + 2000]])]; print(f'{len(quick)}/{len(pairs)} {time.time() - t0:.0f}s', flush=True)
    order = np.argsort(quick)[::-1]; passed = int(sum(q >= 20 for q in quick))
    lead = [pairs[i] for i in order[:max(40, min(passed, 400))]]      # always retest at least the best 40
    r7 = [rec(r) for r in lab.many([full(lab, SB, p) for p in lead])]
    top = sorted(zip(r7, lead), reverse=True); keep = [q for q in top if q[0] >= .5]; show = keep if len(keep) > 20 else top[:20]
    alone = lab.many([full(lab, {}, p, 20) for _, p in show]); sweet = lab.many([full(lab, S, p, 20) for _, p in show])
    ctrl = [rec(r) for r in lab.many([full(lab, SB, [int(x) for x in rng.choice(rest, 2, replace=False)], 20) for _ in range(100)])]
    read = lab.read; lab.read = lab.at[SCAPULA]; sc = lab.many([full(lab, SB, p, 20) for _, p in show]); sc0 = lab.many([full(lab, SB, n=20)])[0].mean(); lab.read = read
    old = Lab(630); old.n = 200; o_s, o_sb = (r.mean() for r in old.many([full(old, S), full(old, SB)])); rows = []
    ids = [[int(b.ids[i]) for i in p] for _, p in show]; ok = [all(f in old.at for f in q) for q in ids]; op = [[old.at[f] for f in q] for q, c in zip(ids, ok) if c]
    v6 = iter(zip(old.many([full(old, SB, p) for p in op]), old.many([full(old, {}, p, 20) for p in op])))
    for (r, p), q, c, a, sw, k in zip(show, ids, ok, alone, sweet, sc):
        o = next(v6) if c else None; r6 = round(float((o[0].mean() - o_sb) / (o_s - o_sb)), 3) if c else None; a6 = float(o[1].mean()) if c else None
        good = r >= .5 and a.mean() < 5 and max(single[i] for i in p) < .5
        kind = 'below 50%' if r < .5 else 'not a permission pair' if not good else 'ID not in v630' if not c else 'permission pair' if r6 >= .5 and a6 < 5 else 'not confirmed in v630'
        rows.append(dict(id_1=str(q[0]), id_2=str(q[1]), name_1=NAMES.get(q[0], ''), name_2=NAMES.get(q[1], ''), kind=kind, recovery_v783=r, single_1=single[p[0]], single_2=single[p[1]],
                         no_taste_hz=float(a.mean()), sugar_only_hz=float(sw.mean()), scapula_hz=float(k.mean()), recovery_v630=r6, no_taste_hz_v630=a6))
    kinds = {k: sum(r['kind'] == k for r in rows) for k in {r['kind'] for r in rows}}
    out = dict(pool=len(pool), pairs=len(pairs), sugar=round(float(s), 1), sugar_bitter=round(float(sb), 1), passed_quick=passed, retested=len(lead), at_least_half=len(keep), kinds=kinds,
               best_single=max(single.values()), scapula_hz_no_poke=float(sc0), random_pairs=dict(n=100, min=min(ctrl), median=float(np.median(ctrl)), max=max(ctrl)))
    print(json.dumps(out, indent=1)); print('seconds', round(time.time() - t0))
    if smoke: return
    (HERE / 'pair_results.json').write_text(json.dumps(out, indent=1))
    with open(HERE / 'pairs.csv', 'w', newline='') as f: w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)


if __name__ == '__main__': main()
