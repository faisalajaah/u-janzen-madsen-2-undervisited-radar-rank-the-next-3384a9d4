#!/usr/bin/env python3
"""Undervisited Radar: rank the Roblox games most likely to break out.

Reads one snapshot ({"snapshot_date": ..., "games": [...]}) and writes
{"ranked": [...]}: at most 10 ids of games under 25,000 total visits that
are most likely to pass 100,000 visits within the following 30 days.

How it works
-------------
Every eligible game is scored with a logistic model fitted on the 12
public practice snapshots (68 breakouts among 2,325 eligible games).
The features describe sustained growth, not one-day spikes:

* the daily series is first cleaned of spike episodes: a day more than
  3x the median of the previous four days starts an episode, and the
  fading tail after it (still over 2x that baseline) is dropped too.
  A spike that decays back to baseline within days is not growth.
* a log-linear trend (slope, recent level) over the last 7 clean days,
  the same trend over all 14 days, the last-week / first-week ratio,
  and how much of the 100,000-visit gap flat continuation would cover.
* staying power, noisily: favorites share and average session length.
* a penalty when a spike episode was removed.

The week itself matters. A platform-wide log-slope of total daily
visits near zero together with flat established games means a week
where nothing broke out: the program then returns an empty list,
because any pick scores zero on such a week. Otherwise it emits about
as many picks as the summed breakout probabilities suggest (2 to 10):
short lists on quiet weeks, where extra picks dilute the score, and
full lists on viral weeks, where more than 10 games break out and the
denominator is already capped at 10.

Deterministic, stdlib only, no network. Grader layout takes precedence:
when the input directory holds .in files it reads each one and writes
/output/<id>.out; otherwise it reads one snapshot from stdin and writes
the answer to stdout.
"""

import json
import math
import os
import statistics
import sys

ELIGIBLE_MAX_VISITS = 25000
BREAKOUT_VISITS = 100000
MAX_PICKS = 10

# Logistic model fitted on the 12 public practice snapshots.
# Feature order:
#   cov, slope, s14, loglvl, fav, sess, logage, young, spike,
#   r2, cons, acc, ratio7, logneed
INTERCEPT = -4.472809895930045
MU = [-1.524707, 0.00202, 0.009056, 1.974615, 0.052467, 13.89871,
      1.551636, 0.143656, 0.103226, 0.344015, 0.459297, -0.000227,
      0.609613, 4.971361]
SD = [0.700564, 0.082649, 0.079768, 0.669761, 0.029847, 7.748136,
      0.686942, 0.35074, 0.304254, 0.319132, 0.234738, 0.068405,
      1.128144, 0.031042]
WEIGHTS = [0.620043, 0.236528, 0.481291, 0.668439, 0.305125, 0.231735,
           0.007845, 0.036368, -0.327253, 0.09436, 0.02368, -0.102887,
           -0.119656, 0.075412]


def _loglin(points, at=None):
    """Log-linear fit over (index, value) points.

    Returns (slope, fitted value at index ``at`` (default: last point),
    R^2).
    """
    xs = [i for i, _ in points]
    ys = [math.log(v) for _, v in points]
    if len(xs) < 3:
        return 0.0, math.exp(sum(ys) / len(ys)) if ys else 0.0, 0.0
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    den = sum((x - mx) ** 2 for x in xs)
    slope = (sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den
             if den else 0.0)
    ss_tot = sum((y - my) ** 2 for y in ys)
    ss_res = sum((y - (my + slope * (x - mx))) ** 2 for x, y in zip(xs, ys))
    r2 = 1.0 - ss_res / max(ss_tot, 1e-9)
    if at is None:
        at = max(xs)
    return slope, math.exp(my + slope * (at - mx)), r2


def clean_series(d):
    """Drop spike episodes from a daily-visits series.

    Returns [(index, value)] of the days that are not part of a spike.
    A day more than 3x the median of the previous four days starts an
    episode; the fading tail (still over 2x that baseline) goes with it.
    """
    pts = [(i, v) for i, v in enumerate(d) if v > 0]
    if len(pts) < 4:
        return pts
    keep = []
    i = 0
    while i < len(pts):
        idx, v = pts[i]
        if keep:
            prev = [vv for _, vv in keep[-4:]]
        else:
            prev = [vv for _, vv in pts[max(0, i - 4):i]]
        if prev:
            med = statistics.median(prev)
            if med > 0 and v > 3 * med:
                i += 1
                while i < len(pts) and pts[i][1] > 2 * med and i < len(pts):
                    i += 1
                    if i - 1 >= len(pts):
                        break
                    if pts[i - 1][0] - idx > 5:
                        break
                continue
        keep.append((idx, v))
        i += 1
    return keep


def game_features(game):
    """Feature vector (in INTERCEPT/WEIGHTS order) for one game."""
    d = game.get("daily_visits") or []
    visits = game.get("visits", 0)
    need = max(BREAKOUT_VISITS - visits, 1)
    n = len(d)
    pts = clean_series(d)

    # Trend and level over the last 7 clean days.
    last7 = [(i, v) for i, v in pts if i >= n - 7]
    slope, lvl, r2 = _loglin(last7, at=n - 1) if last7 else (0.0, 0.0, 0.0)
    slope = max(-0.2, min(0.35, slope))

    # Acceleration: trend over the last 4 clean days minus the trend.
    late = [(i, v) for i, v in pts if i >= n - 4]
    s_late, _, _ = _loglin(late) if len(late) >= 3 else (0.0, 0.0, 0.0)

    # Consistency of the last-7 clean days.
    cl = [v for _, v in last7]
    ups = sum(1 for a, b in zip(cl, cl[1:]) if b > a)
    cons = ups / max(len(cl) - 1, 1)

    # Trend over the whole window, ignoring single-day spikes.
    med7 = statistics.median(d[-7:]) if d else 0
    xs, ys = [], []
    for i, v in enumerate(d):
        if v > 0 and not (med7 > 0 and v > 4 * med7):
            xs.append(i)
            ys.append(math.log(v))
    if len(xs) >= 3:
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        den = sum((x - mx) ** 2 for x in xs)
        s14 = (sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den
               if den else 0.0)
    else:
        s14 = 0.0
    s14 = max(-0.2, min(0.35, s14))

    age = max(game.get("days_since_release", 1), 1)
    n_positive = len([v for v in d if v > 0])
    spike = 1.0 if len(pts) < n_positive else 0.0
    ratio7 = math.log10(max(sum(d[-7:]) / max(sum(d[:7]), 1), 0.01)) if d else 0.0

    cov = math.log10(max(30 * lvl, 1) / need)
    loglvl = math.log10(max(lvl, 1))
    fav = game.get("favorites", 0) / max(visits, 1)
    return [
        cov,
        slope,
        s14,
        loglvl,
        fav,
        game.get("avg_session_min", 0),
        math.log10(age),
        1.0 if age <= 5 else 0.0,
        spike,
        r2,
        cons,
        s_late - slope,
        ratio7,
        math.log10(need),
    ]


def breakout_prob(feat):
    z = INTERCEPT
    for x, mu, sd, w in zip(feat, MU, SD, WEIGHTS):
        z += w * (x - mu) / sd
    z = max(-30.0, min(30.0, z))
    return 1.0 / (1.0 + math.exp(-z))


def week_is_dead(games):
    """True when the week looks like one where nothing broke out.

    Two independent signs must agree: the platform's total daily
    visits are flat (log-slope under 0.010 over the window) and the
    established games' last three days are no higher than their first
    three (ratio under 0.95). On the 12 practice snapshots this fires
    on exactly the three no-breakout weeks and no other week.
    """
    if not games:
        return False
    n = max((len(g.get("daily_visits") or []) for g in games), default=0)
    if n < 3:
        return False
    totals = []
    for day in range(n):
        total = 0
        for g in games:
            d = g.get("daily_visits") or []
            if day < len(d):
                total += d[day]
        totals.append(total)
    xs = list(range(n))
    ys = [math.log(max(v, 1)) for v in totals]
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    den = sum((x - mx) ** 2 for x in xs)
    log_slope = (sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den
                 if den else 0.0)

    established = [g for g in games
                   if g.get("visits", 0) >= ELIGIBLE_MAX_VISITS]
    if established:
        k = min(3, n)
        first = sum(sum((g.get("daily_visits") or [])[:k]) for g in established)
        last = sum(sum((g.get("daily_visits") or [])[-k:]) for g in established)
        ratio = last / max(first, 1)
    else:
        ratio = 1.0
    return log_slope < 0.010 and ratio < 0.95


def rank_snapshot(data):
    games = data.get("games") or []
    eligible = [g for g in games if g.get("visits", 0) < ELIGIBLE_MAX_VISITS]
    if not eligible:
        return []
    if week_is_dead(games):
        return []
    scored = []
    for g in eligible:
        p = breakout_prob(game_features(g))
        scored.append((p, g["id"]))
    # Likeliest first; id breaks ties so the bytes are deterministic.
    scored.sort(key=lambda t: (-t[0], t[1]))
    total = sum(p for p, _ in scored)
    k = max(2, min(MAX_PICKS, round(total)))
    return [gid for _, gid in scored[:k]]


def answer_for(data):
    return {"ranked": rank_snapshot(data)}


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        os.makedirs(out_dir, exist_ok=True)
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
        for name in names:
            stem = name[:-3]
            try:
                with open(os.path.join(in_dir, name), "r",
                          encoding="utf-8") as fh:
                    data = json.load(fh)
                answer = answer_for(data)
            except Exception:
                answer = {"ranked": []}
            with open(os.path.join(out_dir, stem + ".out"), "w",
                      encoding="utf-8") as fh:
                fh.write(json.dumps(answer) + "\n")
        return 0
    # Fallback: one snapshot on stdin, answer on stdout.
    raw = sys.stdin.read()
    try:
        answer = answer_for(json.loads(raw))
    except Exception:
        answer = {"ranked": []}
    sys.stdout.write(json.dumps(answer) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
