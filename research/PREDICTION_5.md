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
