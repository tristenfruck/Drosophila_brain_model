# Permission pairs: plan written before running anything on the pool

Written 2026-12-22 01:27 PST. Before this, only the code was tested, on 8 random inhibitory neurons outside the pool.
The pool was counted from the wiring (67 neurons, 2,211 pairs) but not simulated as pairs. Some of its members were poked singly in PREDICTION_2.md.

**Question:** no single neuron lets the model fly eat sugar mixed with bitter. Can two inhibitory neurons do it together?

**Pool:** inhibitory neurons with at least 20 synapses in total onto the five neurons whose silencing gave the largest recovery in
`screen_783.csv` (Scapula first), leaving out those five and the listed taste and touch sensors.

**Test** (v783, sugar and bitter 150 Hz, both neurons poked at 150 Hz)
1. Every pair, two 0.5 s trials. Keep those averaging at least 20 MN9 spikes per second, and always at least the best 40.
2. Retest those with fresh random input, 40 trials of 1 s.
3. **Permission pair** = recovery of at least 50%, under 5 spikes per second with no taste, each neuron alone under 50%,
   and the same recovery and no-taste limits met in v630 if both IDs exist there.

Also reported: 100 random inhibitory pairs from outside the pool, sugar-only firing, and Scapula's firing rate.

**Guess (Claude): zero permission pairs, best pair about 35%.** Reason: the best single Scapula inhibitor gave 13.8%.
We report the result either way. Code: `pair_screen.py`, posted with this plan. AI use: Claude Code.
