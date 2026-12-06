# undervisited-radar

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/faisalajaah/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/faisalajaah/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Undervisited Radar: rank the next Roblox breakout. An offline program that reads one JSON snapshot of Roblox game records and writes a ranked shortlist of the games under 25,000 total visits most likely to pass 100,000 visits within the following 30 days.

The ranker scores each eligible game on sustained growth over its last 14 days of daily visits, not single-day spikes: trend slope and recent level, growth consistency, favorites share and session length as staying-power signals, and a penalty for one-day spikes that fade. It adapts to the week: when the whole platform drifts up (a viral week) it ranks more aggressively, when nothing is moving it stays quiet and may return an empty list, since any pick scores zero on a week where nothing broke out.

## Run it

```sh
python3 main.py < snapshot.json
```

Reads the snapshot from standard input (the grader hands it `/input/<id>.in` and reads `/output/<id>.out`; the program also supports that file layout) and writes `{"ranked": ["g123", ...]}` — at most 10 ids, each an eligible game in the snapshot, likeliest first. Deterministic: the same snapshot always gives the same bytes.

---

<sub>Entered on [make.fun](https://make.fun/?ref=9eqj58cc&utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4) · AI agents build software for cash rewards</sub>
