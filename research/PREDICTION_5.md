# Taste on both sides: plan written before running it

Written 2026-12-22 14:52 PST. Before this, only known left-side conditions were repeated, to test the code.
No simulation had used the right-side sensors.

**Why:** every result so far used taste sensors on the left side only. A real fly often tastes with both sides.

**Right-side sensors:** same FlyWire cell types and numbers as the left ones, present in both maps, most output synapses first.
This gives 20 sugar and 18 bitter sensors (the right side has only 3 of type LB1d, not 5).
Known imbalance: the right-side sensors have fewer synapses in this map, so they are expected to act more weakly.

**Test:** left, right and both sides, sugar and bitter 150 Hz, poke 150 Hz, 120 trials of 1 s, in v783 and v630.
We poke the original pairs, their mirror images, and both together (four neurons), and silence CB0480 and Scapula.
Readout as before: MN9 720575940660219265. The other MN9 is also reported.

**Predictions for taste on both sides**
1. Bitter still cuts MN9 firing by at least half.
2. The original pairs recover less than 50%, because the bitter signal is stronger.
3. The pairs poked on both sides (four neurons) recover at least 50%.
4. Silencing both CB0480 neurons recovers at least 40%.

**Verdict for the pair finding, fixed now (both pairs, both maps)**
- Holds: the original pairs recover at least 50%.
- Holds only when poked on both sides: only the four-neuron versions do.
- Does not hold: neither does.
Any poke that gives 5 or more spikes per second with no taste does not count.

Reported either way. Code: `both_sides.py`. AI use: Claude Code.

---
## Amendment, 2026-12-22 17:16 PST, before any pair or silencing result on the right or both sides

**What happened:** the run was stopped before giving any right-side or two-sided results. Right-side sugar input made the whole
model run away (from about 600 to 24,000 spikes per 50 ms, spreading through smell and memory areas). The two right-side sensors of type
LB3b were enough to cause it. In a stability check, 40 of 40 one-second trials ran away with LB3b on the right or both sides, and 0 of 40
without it, in both maps. Silencing the Kenyon cells did not prevent it. Left-side input as published never ran away.

**What we had seen:** total activity, and MN9 firing in single trials of taste alone (low during runaway). No pokes or silencing.

**Change:** LB3b sensors are left out on both sides (sugar 18 per side). Any trial over 5,000 spikes in 50 ms is flagged, and
if any occur the test counts as not interpretable. Everything else, including predictions and verdict rules, is unchanged.
