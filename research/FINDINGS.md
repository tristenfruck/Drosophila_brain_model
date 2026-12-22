# The bitter brake: what we found (draft)

**Status: a model result. Not peer reviewed, not tested in real flies.**

## Result
All three predictions in PREDICTION.md held in FlyWire v783.

| Sugar 150 Hz, bitter 150 Hz (MN9 spikes per second) | v630 | v783 |
|---|---|---|
| Sugar only | 79.0 | 77.9 |
| Sugar + bitter | 4.9 | 4.6 |
| Sugar + bitter, neuron 720575940624600840 off | 69.8 | 70.3 |
| Recovery (95% interval) | 88% (85 to 91) | 90% (87 to 93) |
| Rank among 200 neurons tested singly | 1 | 1 |

Next best neuron: 46% (v630) and 44% (v783). Recovery was smaller with weak sugar and strong bitter
(100/200 Hz: about 47% in both).

## The neuron is already known
It matches **Scapula**, described by Shiu, Sterne et al. 2022 (eLife, doi 10.7554/eLife.79887). Their ID is from an older
release, so this is a match by wiring, not by ID: FlyWire type CB0219, one per side, predicted glutamate, the bitter sensors'
second-strongest target by cell type, over 150 synapses from them, connects to Roundup, receives input from Phantom.
They proposed that it inhibits Roundup to stop feeding, and showed that bitter reduces Roundup's activity.

## What may be new
A number for how much this one cell matters, and a ranking against 200 others with both tastes on. We did not find that test
in the main text of the 2022 paper or of Shiu et al. 2024 (Nature, doi 10.1038/s41586-024-07763-9).
**Not yet checked:** supplementary tables, papers citing these two, and asking the authors.
Related: Bohra et al. (bioRxiv 170464) silenced a pair of bitter interneurons in real flies; responses to sugar plus
quinine rose from 5% to 25%, and they concluded other neurons are probably involved too.

## Limits
- v630 and v783 are two versions of the map of **the same fly**. This shows the result survives map corrections, not that it
  holds in other flies.
- Bitter and sugar sensors were driven on **one side only**. The matching neuron on the other side may matter when both are.
- It depends on glutamate being inhibitory here. The 2024 paper reports that bitter stops being inhibitory in the model otherwise.
- The neuron's glutamate label is a prediction (68% confidence).

Reproduce: `python research/bitter_brake.py`
