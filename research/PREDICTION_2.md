# Permission neurons: plan written before running anything

Written 2026-12-22 01:05 PST. No simulation below had been run at this point.

**Question:** when a model fly tastes sugar and bitter together and refuses to eat, which single neurons, if activated, let it eat?

Setup: FlyWire v783 unless stated, sugar and bitter sensors at 150 Hz, one neuron at a time poked at 150 Hz.
Readout: MN9 720575940660219265. **Recovery** as in PREDICTION.md (0% = as with bitter, 100% = as with sugar alone).

## Test A: Phantom
Shiu et al. 2024 speculated that Phantom, by inhibiting Scapula, might permit feeding. They could not see it in the model without bitter.
We poke both Phantom neurons together (720575940637763135, 720575940616103218), 40 trials.
Under 10% recovery = no effect, 10 to 50% = partial, over 50% = strong.
**Guess (Claude): partial, about 25%.** Reason: 66 inhibitory synapses onto the Scapula cell against 224 from bitter sensors.
Comparison: every other inhibitory neuron with at least 20 synapses onto that cell, and 20 random inhibitory neurons.

## Test B: whole-brain screen
1. Poke every non-sensory neuron that has outputs, one 0.5 s trial each.
2. Keep those with at least 10 MN9 spikes. Retest with fresh random input, 40 trials of 1 s.
3. **Permission neuron** = recovery of at least 50%, AND under 5 spikes per second when poked with no taste at all,
   AND both hold in v630 too (if the ID exists there).
Neurons that cause feeding without any taste are reported separately as drivers.

**Guess (Claude): between 1 and 30 permission neurons.** We report the result even if it is zero.
This is a study of a model. It produces predictions for experiments, not facts about real flies.
AI use: designed, coded and written with Claude Code.
