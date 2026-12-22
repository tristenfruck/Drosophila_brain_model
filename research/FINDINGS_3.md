# Two pairs of neurons give permission to eat bitter food (draft)

**Status: a model result. Not peer reviewed, not tested in real flies.**
Plan and code were public (commit d8505ec) before the pool was tested.

## Result
We tested all 2,211 pairs of 67 inhibitory neurons. Four reached 50% recovery in v783. Two met every condition in the plan:

| Pair | Screen, v783 / v630 | Fresh 200-trial retest, v783 / v630 |
|---|---|---|
| Whisker (720575940627418387) + CB0036 (720575940645538158) | 56% / 54% | 55% / 57% |
| Whisker + CB0585 (720575940620103595) | 55% / 56% | 57% / 59% |

A third pair reached 53% in v783 but 49% in v630, so it failed. The fourth has no matching ID in v630.
Alone: Whisker 26%, CB0036 14%, CB0585 16%. MN9 stayed silent when each pair was poked with no taste.
100 random inhibitory pairs gave -2% to 2%. Our guess (no pairs, best about 35%) was wrong.

## Follow-up, chosen after seeing the result (exploratory)
- All three neurons together: 77% (v783), 80% (v630).
- **Not specific to bitter.** The pairs also raise MN9 on sugar alone, from 79 to about 106. Bitter still cuts feeding by about
  56% with a pair active, against 94% without. They weaken the bitter block; they do not remove it.
- **Depends on strength.** Recovery ran from 5% (weak poke, strong bitter) to over 100% (strong poke, weak bitter).
- **Possible mechanism.** Scapula keeps firing (about 95 per second). All three neurons instead inhibit the two CB0480 neurons,
  which fall from 69 and 65 to about 54 and 26. CB0480 inhibits Bract, a known feeding neuron. Tested afterwards in FINDINGS_4.md:
  CB0480 is the main route, Bract is not.

## Limits
- 50% is a line we chose, and both pairs are only just over it.
- One-sided taste input; both map versions come from the same fly; transmitter types are predictions (55 to 72% confidence here).
- We only tested pairs from a pool chosen by wiring, not all pairs in the brain.
- We found no earlier report, but could not read every relevant paper in full. We do not claim to be first.

Files: `pairs.csv`, `pair_results.json`, `pair_followup.json`. Code: `pair_screen.py`, `pair_followup.py`. AI use: Claude Code.
