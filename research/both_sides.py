"""Runs PREDICTION_5.md: taste on the left, right, or both sides. Writes both_sides.json. --smoke repeats known left-side results only.
Needs FlyWire annotations (Supplemental_file1_neuron_annotations.tsv from flyconnectome/flywire_annotations) as results/local/flywire_annotations.tsv."""
import json, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import count
import numpy as np, pandas as pd
from permission_screen import HERE, Lab
R = HERE.parent
ANN = pd.read_csv(R / 'results/local/flywire_annotations.tsv', sep='\t', low_memory=False).drop_duplicates('root_id').set_index('root_id')
MN9_R, MN9_L = 720575940660219265, {783: 720575940618238523, 630: 720575940645521262}
WL, WR = 720575940627418387, 720575940627429907          # Whisker, left and right
XL, XR = 720575940645538158, 720575940615655611          # CB0036
YL, YR = 720575940625099278, 720575940620103595          # CB0585 (the published pair used the right one)
BRAKE2 = [720575940612906518, 720575940639285949]
SCAPULA = {783: [720575940624600840, 720575940626826288], 630: [720575940624600840]}
POKES = {'Whisker+CB0036': [WL, XL], 'Whisker+CB0585': [WL, YR], 'mirror Whisker+CB0036': [WR, XR], 'mirror Whisker+CB0585': [WR, YL],
         'both sides Whisker+CB0036': [WL, XL, WR, XR], 'both sides Whisker+CB0585': [WL, YR, WR, YL]}


def right_side(left, b):
    """Right-side sensors of the same types and numbers, in both maps, most output synapses first."""
    ids = [set(pd.read_csv(R / f, index_col=0).index) for f in ('2023_03_23_completeness_630_final.csv', 'Completeness_783.csv')]
    pick = []
    for ty, n in Counter(ANN.cell_type.reindex(left)).items():
        c = [f for f in ANN.index[(ANN.cell_type == ty) & (ANN.side == 'right')] if f in ids[0] and f in ids[1]]
        pick += sorted(c, key=lambda f: (-int(np.abs(b.outputs(b.index[f])[1]).sum()), f))[:n]
    return pick


def main():
    t0 = time.time(); smoke = '--smoke' in sys.argv; out = {}; pool = ThreadPoolExecutor(6); base = Lab(783); seeds = count(500000)
    left = base.cells
    if not smoke: left = {k: [f for f in v if ANN.cell_type.get(f) != 'LB3b'] for k, v in left.items()}      # see the amendment
    right = {k: right_side(v, base.b) for k, v in left.items()}
    sides = {'left': left} if smoke else {'left': left, 'right': right, 'both': {k: left[k] + right[k] for k in left}}
    print({s: {k: len(v) for k, v in c.items()} for s, c in sides.items()}, flush=True)
    for v in (783,) if smoke else (783, 630):
        lab = base if v == 783 else Lab(v); at = lab.at; read = [at[MN9_R], at[MN9_L[v]]]
        def job(j):
            cells, rates, poke, off, seed = j; b = lab.b.fork(seed)
            for k, hz in rates.items(): b.drive(cells[k], hz)
            for f in off: b.silence(at[f])
            for f in poke: b.lib.sim_rate(b.sim, at[f], 150.0)
            r = []
            for _ in range(20):
                b.clear(); c = np.zeros(2); bad = False
                for _ in range(20):                                    # 50 ms slices, stop if activity runs away
                    q = b.step(500); c += q[read]
                    if q.sum() > 5000: bad = True; break
                r.append([*c, bad])
            b.close(); return np.array(r, float)
        S, SB = dict(sugar=150), dict(sugar=150, bitter=150); conds = []
        for s, c in sides.items():
            conds += [((s, 'sugar'), c, S, [], []), ((s, 'sugar+bitter'), c, SB, [], [])] + [((s, k), c, SB, p, []) for k, p in POKES.items()]
            conds += [((s, 'CB0480 silenced'), c, SB, [], BRAKE2), ((s, 'left Scapula silenced'), c, SB, [], SCAPULA[v][:1])]
            if len(SCAPULA[v]) > 1: conds.append(((s, 'both Scapula silenced'), c, SB, [], SCAPULA[v]))
        conds += [(('no taste', k), left, {}, p, []) for k, p in POKES.items()]
        if smoke: conds = [c for c in conds if c[0][1] in ('sugar', 'sugar+bitter', 'Whisker+CB0036', 'Whisker+CB0585', 'CB0480 silenced') and c[0][0] == 'left']
        jobs = [(c, r, p, o, next(seeds)) for _, c, r, p, o in conds for _ in range(6)]       # 6 x 20 = 120 trials each
        got = list(pool.map(job, jobs)); data = {k[0]: np.concatenate(got[i * 6:i * 6 + 6]) for i, k in enumerate(conds)}
        rng = np.random.default_rng(4); res = {}
        for (s, k), x in data.items():
            d = dict(mn9_right=round(x[:, 0].mean(), 1), mn9_left=round(x[:, 1].mean(), 1), runaway=int(x[:, 2].sum()))
            if s != 'no taste' and k not in ('sugar', 'sugar+bitter'):
                a, q = data[s, 'sugar'], data[s, 'sugar+bitter']
                for m, n in ((0, 'recovery'), (1, 'recovery_mn9_left')): d[n] = round(float((x[:, m].mean() - q[:, m].mean()) / max(1e-9, a[:, m].mean() - q[:, m].mean())), 3)
                g = lambda z: z[rng.integers(0, len(z), len(z)), 0].mean()
                bs = [(g(x) - y) / (g(a) - y) for y in (g(q) for _ in range(2000))]; d['ci'] = [round(float(z), 3) for z in np.percentile(bs, [2.5, 97.5])]
            res.setdefault(s, {})[k] = d
        out[v] = res; print(f'\n### v{v}  {time.time() - t0:.0f}s')
        for s in res:
            for k, d in res[s].items(): print(f'{s:9}{k:28}', d)
    if smoke: return
    B = {v: out[v]['both'] for v in out}; one = ['Whisker+CB0036', 'Whisker+CB0585']; two = ['both sides ' + k for k in one]
    ok = lambda ks: all(B[v][k]['recovery'] >= .5 for v in B for k in ks)
    out['predictions'] = {'1 bitter cuts at least half': all(B[v]['sugar+bitter']['mn9_right'] <= B[v]['sugar']['mn9_right'] / 2 for v in B), '2 original pairs under 50%': all(B[v][k]['recovery'] < .5 for v in B for k in one),
                          '3 pairs on both sides at least 50%': ok(two), '4 CB0480 silenced at least 40%': all(B[v]['CB0480 silenced']['recovery'] >= .4 for v in B)}
    quiet = all(max(d['mn9_right'], d['mn9_left']) < 5 for v in B for d in out[v]['no taste'].values())
    out['runaway_trials'] = sum(d['runaway'] for v in B for s in out[v] for d in out[v][s].values())
    out['verdict'] = 'not interpretable, runaway activity' if out['runaway_trials'] else 'pokes drive MN9 without taste' if not quiet else 'holds' if ok(one) else 'holds only when poked on both sides' if ok(two) else 'does not hold'
    out['sensors_right'] = {k: [str(f) for f in v] for k, v in right.items()}
    print('\n', json.dumps(out['predictions'], indent=1), out['verdict'], '| runaway trials', out['runaway_trials']); (HERE / 'both_sides.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__': main()
