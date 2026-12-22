# No single neuron gives permission to eat bitter food (draft)

**Status: a model result. Not peer reviewed, not tested in real flies.**
The plan, PREDICTION_2.md, was public (commit c12b4c7) before any of this was run.

## Result
In the FlyWire v783 model with sugar and bitter sensors both at 150 Hz, we activated 137,785 neurons one at a time at 150 Hz.

| Stage | Neurons left |
|---|---|
| Activated | 137,785 |
| At least 10 MN9 spikes in one 0.5 s trial | 743 |
| At least 50% recovery over 40 fresh 1 s trials | 39 |
| Also under 5 spikes per second with no taste | **0** |

The 39 are **drivers**: they make MN9 fire with no taste at all (lowest: 20 spikes per second). Known feeding neurons such as
Roundup and Bract are among them. 35 of the 39 have the same ID in v630; 34 of those also passed 50% there.
By contrast, *silencing* one neuron (Scapula, see FINDINGS.md) recovers about 90%.

**Phantom:** activating both Phantom neurons recovered 9.6%, below our 10% line, so "no effect" by the plan.
Shiu et al. 2024 speculated that Phantom might permit feeding by inhibiting Scapula. In this setup it is not enough alone.
Of 17 other inhibitory neurons with at least 20 synapses onto Scapula, the best gave 13.8%. 20 random inhibitory neurons gave -3% to 1%.

## Our guesses were wrong
We guessed about 25% for Phantom, and 1 to 30 permission neurons. The answers were 9.6% and zero.

## Differences from the plan
The plan said "non-sensory". We only excluded the taste and touch sensors listed in this project, so other sensory neurons were
included. At least one driver (Diatom) is annotated as sensory.

## Limits
- One activation strength, one taste strength, and taste sensors on one side only.
- Neurons in this model are silent without input, which can hide effects of inhibition that a real fly would show.
- The first pass was one short trial, so a neuron near the 50% line could have been missed.
- v630 and v783 are two versions of the map of the same fly.
- We found no earlier report of this search, but could not read every relevant paper in full, including Cell Reports 2024,
  doi 10.1016/j.celrep.2024.114782. We do not claim to be first.

Files: `permission_neurons.csv` (the 39), `permission_results.json`. Reproduce: `python research/permission_screen.py` (about 20 minutes).
AI use: designed, coded and written with Claude Code.
