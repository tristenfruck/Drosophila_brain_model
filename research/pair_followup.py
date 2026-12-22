"""Follow-up on the two pairs from pair_screen.py. Chosen AFTER seeing that result, so exploratory. Writes pair_followup.json."""
import json, numpy as np, permission_screen as P
from permission_screen import Lab, full, S, SB, HERE
from pair_screen import BRAKES
W, X, Y = 720575940627418387, 720575940645538158, 720575940620103595
out = {}; rng = np.random.default_rng(3)
for v in (783, 630):
    lab = Lab(v); lab.n = 300 + v; at = lab.at; sets = dict(none=[], W=[at[W]], X=[at[X]], Y=[at[Y]], WX=[at[W], at[X]], WY=[at[W], at[Y]], WXY=[at[W], at[X], at[Y]])
    names = list(sets); jobs = [full(lab, r, sets[k], 40) for r in (S, SB) for k in names for _ in range(5)]
    got = lab.many(jobs); cat = [np.concatenate(got[i:i + 5]) for i in range(0, len(got), 5)]; s, sb = dict(zip(names, cat[:7])), dict(zip(names, cat[7:]))
    res = {}
    for k in names[1:]:
        bs = [(c.mean() - x.mean()) / (a.mean() - x.mean()) for a, x, c in ([rng.choice(q, len(q)) for q in (s['none'], sb['none'], sb[k])] for _ in range(3000))]
        res[k] = dict(recovery=round((sb[k].mean() - sb['none'].mean()) / (s['none'].mean() - sb['none'].mean()), 3), ci=[round(float(q), 3) for q in np.percentile(bs, [2.5, 97.5])],
                      sugar=round(s[k].mean(), 1), sugar_bitter=round(sb[k].mean(), 1), still_blocked=round(1 - sb[k].mean() / s[k].mean(), 3))
    res['none'] = dict(sugar=round(s['none'].mean(), 1), sugar_bitter=round(sb['none'].mean(), 1), still_blocked=round(1 - sb['none'].mean() / s['none'].mean(), 3))
    if v == 783:
        grid = {}; combos = [(a, b, h) for h in (75.0, 150.0, 200.0) for a, b in ((100, 100), (150, 100), (150, 150), (150, 200), (200, 150))]
        for h in (75.0, 150.0, 200.0):
            P.HZ = h; c = [q[:2] for q in combos if q[2] == h]
            g = lab.many([j for a, b in c for j in (full(lab, dict(sugar=a)), full(lab, dict(sugar=a, bitter=b)), full(lab, dict(sugar=a, bitter=b), sets['WX']), full(lab, dict(sugar=a, bitter=b), sets['WY']))])
            for n, (a, b) in enumerate(c):
                q = [x.mean() for x in g[4 * n:4 * n + 4]]; grid[f'poke {h:.0f}, sugar/bitter {a}/{b}'] = [round((q[i] - q[1]) / (q[0] - q[1]), 2) for i in (2, 3)]
        P.HZ = 150.0; res['recovery_WX_WY_by_strength'] = grid; rates = {}
        for f in BRAKES:
            lab.read = at[f]; rates[str(f)] = [round(float(r.mean()), 1) for r in lab.many([full(lab, SB, sets[k], 20) for k in ('none', 'W', 'WX', 'WY')])]
        res['brake_rates_none_W_WX_WY'] = rates
        res['synapses_onto_brakes'] = {str(f): [sum(int(w) for q, w in zip(*lab.b.outputs(at[f])) if q == at[t]) for t in BRAKES] for f in (W, X, Y)}
    out[v] = res
print(json.dumps(out, indent=1)); (HERE / 'pair_followup.json').write_text(json.dumps(out, indent=1))
