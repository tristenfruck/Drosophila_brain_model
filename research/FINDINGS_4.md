# The second brake is real, but Bract is not its main route (draft)

**Status: a model result. Not peer reviewed, not tested in real flies.**
Plan and code were public (commit bd05882) before the test. Sugar and bitter 150 Hz, poke 150 Hz, 200 trials (control cuts: 80 each).

| Recovery of feeding | v783 | v630 |
|---|---|---|
| Both CB0480 neurons silenced | 69% | 68% |
| Whisker + CB0036 poked | 55% | 59% |
| ...with only their connections to CB0480 cut | 14% | 14% |
| ...with similar numbers of other connections cut (mean of 10) | 53% | 54% |
| Whisker + CB0585 poked | 57% | 59% |
| ...with only their connections to CB0480 cut | 13% | 12% |
| ...with similar numbers of other connections cut (mean of 10) | 55% | 55% |
| Only the CB0480 connections to Bract cut | 17% | 17% |

## Against the plan (same verdict in both maps)
1. Silencing both CB0480 neurons recovers at least 40%: **yes**.
2. Cutting the pair's connections to CB0480 removes at least half of the effect: **yes**, 74 to 79%. Control cuts did not: **yes**.
3. Cutting CB0480 to Bract recovers at least half as much as silencing CB0480: **no**, about a quarter.

So the pairs work mainly by inhibiting CB0480, but CB0480 acts mostly through targets other than Bract, not yet identified.

## Also seen
- With CB0480 already silenced, poking a pair still raises recovery from about 69% to 100%, so there is a smaller second route.
- Silencing CB0480 also raises MN9 on sugar alone, from 79 to 102. It is a general brake on feeding, not a bitter-only one.
- Scapula remains the stronger single brake: silencing it recovers about 90%.

## Limits
As in FINDINGS_3.md. CB0480's transmitter (GABA) is a low-confidence prediction (43 to 45%), and this result depends on it being inhibitory.
Update: the male CNS map also predicts GABA, at 85%, and we found no paper on CB0480 (see NAMES.md). We do not claim to be first.

File: `second_brake.json`. Code: `second_brake.py`. AI use: Claude Code.
