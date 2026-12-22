# Prediction, written before running the test

Written 2026-12-22 00:57 PST, before any simulation was run on the v783 map.

**What we saw in the v630 map (exploratory):** with sugar and bitter sensors both driven at 150 Hz, feeding neurons fell from
about 70 to 10 spikes per second. Switching off neuron 720575940624600840 raised them to about 60. It was the strongest of
150 neurons tried one at a time.

**Already checked in v783 before writing this:** the neuron exists there, and its wiring is nearly unchanged. One sugar sensor,
one bitter sensor and one of the two MN9 motor neurons do not have a matching ID in v783, so they are left out of both maps.

**Readout:** firing rate of MN9 720575940660219265.
**Recovery** = (sugar + bitter + cut, minus sugar + bitter) / (sugar alone, minus sugar + bitter).

**Predictions for v783, sugar 150 Hz and bitter 150 Hz**
1. Bitter lowers MN9 firing by at least half.
2. Switching off this neuron gives a recovery of at least 50%.
3. It gives the largest recovery of all active non-sensory neurons tested one at a time (up to 200).

**Counts as a failure:** any of the three not met. We report the result either way.
Also reported, without a prediction: the same test at sugar and bitter 100, 150 and 200 Hz in both maps.
