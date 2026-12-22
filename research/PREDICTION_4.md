# The second brake: plan written before running the test

Written 2026-12-22 01:34 PST. Before this, only the connection-cutting code was tested, on the inputs of MN9 with sugar alone.

**Idea:** Whisker + CB0036 and Whisker + CB0585 let the model fly eat despite bitter because they inhibit the two CB0480 neurons,
which otherwise inhibit Bract, a feeding neuron.

**Already known:** silencing the CB0480 neurons one at a time recovered 25% and 20% (screen of 200). Their firing falls when a pair is poked.

**Predictions** (sugar and bitter 150 Hz, poke 150 Hz, 200 trials each, in both v783 and v630)
1. Silencing both CB0480 neurons recovers at least 40%.
2. (a) Cutting only the pair's connections onto CB0480 removes at least half of the pair's effect, for both pairs.
   (b) Cutting a similar number of the pair's other synapses (10 random sets) removes under a quarter on average.
3. Cutting only the CB0480 connections onto Bract recovers at least half as much as silencing both CB0480 neurons.

**Verdict:** supported if all hold in both maps. If 1 and 2 hold but not 3, the brake is real but Bract is not the main route.
If 2 fails, the idea is wrong as the main explanation.
**Guess (Claude):** 1 and 2 hold; about 60% confident in 3. Reported either way. Code: `second_brake.py`. AI use: Claude Code.
