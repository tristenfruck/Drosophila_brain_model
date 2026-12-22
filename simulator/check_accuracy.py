"""Compare this engine with the Brian2 results saved in the repo (sugar neurons at 100 Hz)."""
import time
import numpy as np, pandas as pd
from brain import Brain, notebook_groups, MN9, REPO
t = time.time(); b = Brain(); print(f'load {time.time()-t:.1f}s  neurons {b.n:,}  connections {b.connections:,}')
lists, ids = notebook_groups()
sugar = lists['neu_sugar']
def trials(n, **groups):
    for g, hz in groups.items(): b.drive(lists[g], hz)
    tot = np.zeros(b.n)
    for _ in range(n): b.clear(); tot += b.step(10000)
    for g in groups: b.drive(lists[g], 0)
    return tot / n
t = time.time(); mine = trials(30, neu_sugar=100); el = time.time() - t
print(f'30 trials in {el:.1f}s = {30/el:.2f}x real time')
def compare(ref, mine, label):
    r = np.zeros(b.n)
    for f, c in ref.groupby('flywire_id').size().items(): r[b.index[f]] = c / 30
    m = (r > 0) | (mine > 0)
    print(f'{label}: spikes/s Brian2 {r.sum():.0f}  engine {mine.sum():.0f} | active >1Hz {(r>1).sum()} vs {(mine>1).sum()} | '
          f'correlation {np.corrcoef(r[m], mine[m])[0,1]:.4f} | biggest gap {np.abs(r-mine).max():.1f} Hz | '
          f'MN9 {r[b.index[MN9[0]]]:.1f} vs {mine[b.index[MN9[0]]]:.1f}')
compare(pd.read_parquet(REPO/'results/example/sugarR_100Hz.parquet'), mine, 'sugar 100Hz')
fresh = REPO/'results/local/sugarR.parquet'
if fresh.exists(): compare(pd.read_parquet(fresh), trials(30, neu_sugar=150), 'sugar 150Hz (fresh run)')
outs = dict(MN9_a=MN9[0], MN9_b=MN9[1], **{k: v for k, v in ids.items() if k != 'id_mn9'})
lists['neu_JON_all'] = lists['neu_JON_CE'] + lists['neu_JON_F'] + lists['neu_JON_D_m']
for g in [dict(neu_sugar=150), dict(neu_sugar=150, neu_bitter=150), dict(neu_bitter=150), dict(neu_water=150),
          dict(neu_sugar=150, neu_ir94e=150), dict(neu_JON_all=150)]:
    r = trials(4, **g); print(g, {k: round(r[b.index[v]], 1) for k, v in outs.items()}, 'active', (r > 1).sum())
