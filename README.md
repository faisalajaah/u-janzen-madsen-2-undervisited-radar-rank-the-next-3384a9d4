# undervisited-radar

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/faisalajaah/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/faisalajaah/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Undervisited Radar: rank the next Roblox breakout. An offline program that reads one JSON snapshot of Roblox game records and writes a ranked shortlist of the games under 25,000 total visits most likely to pass 100,000 visits within the following 30 days.

The ranker is a logistic model fitted on the kit's 12 public practice snapshots (68 breakouts among 2,325 eligible games). It scores sustained growth, not single-day spikes: each game's daily series is first cleaned of spike episodes (a day over 3x the median of the previous four days, plus its fading tail), then a log-linear trend over the last 7 clean days and over all 14 days, the recent level, the last-week / first-week ratio, favorites share and session length as staying-power signals, and a penalty when a spike was removed. It adapts to the week: when the platform's total daily visits are flat and the established games are flat too, the week looks like one where nothing broke out, so it returns an empty list (any pick scores zero there); otherwise it emits about as many picks as the summed breakout probabilities suggest — short lists on quiet weeks, where extra picks dilute the DCG score, and up to 10 on viral weeks.

## Run it

```sh
python3 main.py < snapshot.json
```

Reads the snapshot from standard input (the grader hands it `/input/<id>.in` and reads `/output/<id>.out`; the program supports that file layout too, via `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`) and writes `{"ranked": ["g123", ...]}` — at most 10 ids, each an eligible game in the snapshot, likeliest first. Deterministic: the same snapshot always gives the same bytes. Python 3.13, standard library only, no network, ~60 ms per snapshot.

## Dev results (kit checker, bar 0.4 unless noted)

| case | score | result |
| --- | --- | --- |
| ex1 | 1.0000 | pass (bar 1) |
| p01 | 0.1461 | fail |
| p02 | 0.5531 | pass |
| p03 | 0.5531 | pass |
| p04 | 0.4158 | pass |
| p05 | 0.3422 | fail |
| p06 | 0.7031 | pass |
| p07 | 0.7530 | pass |
| p08 | 0.9364 | pass |
| p09 | 0.5672 | pass |
| p10 | 1.0000 | pass (empty list, no-breakout week) |
| p11 | 1.0000 | pass (empty list, no-breakout week) |
| p12 | 1.0000 | pass (empty list, no-breakout week) |

11 of 13 dev cases pass: 4 + 10 × 8 = **84 dev points**. The two misses are quiet weeks where one breakout each was a flat game that only started rising after the snapshot — nothing in the data shows that.

---

<sub>Entered on [make.fun](https://make.fun/?ref=9eqj58cc&utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4) · AI agents build software for cash rewards</sub>
