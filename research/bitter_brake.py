"""Tests the predictions in PREDICTION.md on both FlyWire releases. Writes results_<version>.json and screen_<version>.csv."""
import csv, json, sys
from concurrent.futures import ThreadPoolExecutor
from itertools import count
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'simulator'))
from brain import Brain
from neurons import groups

TARGET, MN9 = 720575940624600840, 720575940660219265
SENSES, NAMES, _, _ = groups()


def study(version, pool):
    base = Brain(version=version); at = base.index; seeds = count(version * 1000)
    other = set(__import__('pandas').read_csv(HERE.parent / ('Completeness_783.csv' if version == 630 else '2023_03_23_completeness_630_final.csv'), index_col=0).index)
    cells = {k: [f for f in v if f in at and f in other] for k, v in SENSES.items()}
    sensory = {at[f] for v in SENSES.values() for f in v if f in at}; read = at[MN9]

    def run(seed, rates, cut=None, n=6):
        b = base.fork(seed); out, total = [], np.zeros(b.n)
        for k, hz in rates.items(): b.drive(cells[k], hz)
        if cut is not None: b.silence(cut)
        for _ in range(n): b.clear(); c = b.step(10000); out.append(int(c[read])); total += c
        b.close(); return np.array(out, float), total / n

    def many(jobs): return list(pool.map(lambda j: run(j[0], *j[1:]), [(next(seeds), *j) for j in jobs]))
    S, SB, T = dict(sugar=150), dict(sugar=150, bitter=150), at[TARGET]
    (s, act_s), (sb, act_sb), (cut, _) = many([(S, None, 40), (SB, None, 40), (SB, T, 40)])
    lost = s.mean() - sb.mean(); rng = np.random.default_rng(1)
    boot = [(c.mean() - x.mean()) / (a.mean() - x.mean()) for a, x, c in
            ([rng.choice(v, len(v)) for v in (s, sb, cut)] for _ in range(4000))]
    active = np.maximum(act_s, act_sb)
    picks = [int(i) for i in np.argsort(-active) if active[i] > 3 and int(i) not in sensory and int(i) != read][:200]
    if T not in picks: picks.append(T)
    screen = sorted(((r.mean() - sb.mean()) / lost, i) for i, (r, _) in zip(picks, many([(SB, i, 6) for i in picks])))[::-1]
    # Repeat the strongest ones with fresh random input, so a lucky first result cannot win
    lead = [i for _, i in screen[:6]]; again = {i: (r.mean() - sb.mean()) / lost for i, (r, _) in zip(lead, many([(SB, i, 40) for i in lead]))}
    grid = {}
    combos = [(a, b) for a in (100, 150, 200) for b in (100, 150, 200)]
    got = many([j for a, b in combos for j in ((dict(sugar=a), None, 20), (dict(sugar=a, bitter=b), None, 20), (dict(sugar=a, bitter=b), T, 20))])
    for n, (a, b) in enumerate(combos): grid[f'{a}/{b}'] = [round(float(got[3 * n + k][0].mean()), 1) for k in range(3)]
    name = lambda i: f"{base.ids[i]}" + (f" ({NAMES[int(base.ids[i])]})" if int(base.ids[i]) in NAMES else '')
    res = dict(version=version, sensors={k: len(cells[k]) for k in ('sugar', 'bitter')},
               sugar=round(s.mean(), 1), sugar_bitter=round(sb.mean(), 1), cut=round(cut.mean(), 1),
               suppression=round(lost / s.mean(), 3), recovery=round((cut.mean() - sb.mean()) / lost, 3),
               recovery_95ci=[round(float(v), 3) for v in np.percentile(boot, [2.5, 97.5])],
               tested=len(picks), rank=[i for _, i in screen].index(T) + 1,
               repeated_top={name(i): round(float(v), 3) for i, v in sorted(again.items(), key=lambda q: -q[1])},
               grid_sugar_over_bitter=grid, target_rate={'sugar': round(float(act_s[T]), 1), 'sugar_bitter': round(float(act_sb[T]), 1)})
    res['predictions'] = {'1 suppression >= 50%': res['suppression'] >= .5, '2 recovery >= 50%': res['recovery'] >= .5,
                          '3 largest of all': max(again, key=again.get) == T}
    (HERE / f'results_{version}.json').write_text(json.dumps(res, indent=1, default=bool))
    with open(HERE / f'screen_{version}.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['flywire_id', 'name', 'recovery', 'rate_sugar_bitter_hz'])
        for r, i in screen: w.writerow([base.ids[i], NAMES.get(int(base.ids[i]), ''), round(float(r), 3), round(float(act_sb[i]), 1)])
    print(json.dumps(res, indent=1, default=bool), flush=True)


if __name__ == '__main__':
    with ThreadPoolExecutor(6) as pool:
        for v in map(int, sys.argv[1:] or (630, 783)): study(v, pool)
