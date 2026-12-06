"""SPY "sneaky pivot" paper log (The Rumers, video zspMXJVbfAY) - display-only forward test.

Never touches TAKE, any panel rule, data.json or the v2 forward log. Writes only:
  docs/sneaky_log.csv      one row per signal day (from START onward)
  docs/sneaky_summary.json running totals vs the pass/fail rule below

Rules (identical to the 6 Dec 2026 backtest; do not change mid-test):
  Lines     range high/low = previous regular session's high/low (15-min bars, 09:30-16:00 ET)
  Long      bar 1 (09:30) low reaches within 10% of the prior range above the range low;
            bar 2 closes green; entry when a later bar (by 11:00) trades above bar 2's high,
            filled at bar 2's high (or the bar's open if it gaps through);
            stop 0.1% under the lowest low so far; target = range high; else exit at 16:00 close.
  Short     mirror image at the range high.
  Skip      days where bar 1 touches both zones, bar 2 is the wrong colour, or no trigger by 11:00.
  "strong"  tag (logged, also evaluated): bar 1 range >= 1.5x the median 15-min bar range of the
            previous 5 sessions and bar 1 closes toward the line.

Money: $50,000 position per trade, realistic SPY cost 0.01% round trip ($5).
Pass rule, fixed 6 Dec 2026 before the test started: after 50 trades the average net result is
>= +$10 per trade AND the average win is larger than the average loss. Anything else = drop it.

Self-healing: every run re-downloads the last 60 days of 15-min bars and rebuilds the whole log from
START, so a missed run never leaves a gap (Yahoo keeps 60 days of 15-min bars).
"""
import csv
import json
import os
from datetime import datetime, date, timezone
from zoneinfo import ZoneInfo

import numpy as np
import yfinance as yf

ET = ZoneInfo("America/New_York")
START = date(2026, 12, 7)
POSITION = 50_000
COST = 0.0001
TOL = 0.10
LAST_ENTRY = "11:00"
DOCS = os.path.join(os.path.dirname(__file__), "..", "docs")
FIELDS = ["date", "side", "strong", "range_high", "range_low", "entry", "stop", "target", "exit",
          "how", "pnl_gross", "pnl_net"]


def sessions():
    df = yf.download("SPY", period="60d", interval="15m", progress=False, auto_adjust=False, prepost=False)
    if df.empty:
        raise SystemExit("no SPY 15-min data returned")
    if hasattr(df.columns, "levels"):
        df.columns = df.columns.get_level_values(0)
    ny = df.index.tz_convert(ET)
    df = df.assign(d=ny.date, hm=ny.strftime("%H:%M"))
    df = df[(df.hm >= "09:30") & (df.hm < "16:00")]
    now = datetime.now(timezone.utc).astimezone(ET)
    done_today = now.hour * 60 + now.minute >= 16 * 60 + 15
    out = []
    for d, g in df.groupby("d"):
        if d < now.date() or (d == now.date() and done_today):
            out.append((d, g))
    return out


def evaluate(days):
    rows = []
    for k in range(5, len(days)):
        day, g = days[k]
        prev = days[k - 1][1]
        if day < START or len(g) < 10 or len(prev) < 10:
            continue
        RH, RL = float(prev.High.max()), float(prev.Low.min())
        rng = RH - RL
        o, h, l, c = (g[x].to_numpy(float) for x in ["Open", "High", "Low", "Close"])
        hm = g.hm.to_numpy()
        past = np.concatenate([(days[j][1].High - days[j][1].Low).to_numpy(float) for j in range(k - 5, k)])
        typical = float(np.median(past))
        sides = [s for s, ok in [("long", l[0] <= RL + TOL * rng), ("short", h[0] >= RH - TOL * rng)] if ok]
        if len(sides) != 1:
            continue
        side = sides[0]
        if not ((c[1] > o[1]) if side == "long" else (c[1] < o[1])):
            continue
        trig = h[1] if side == "long" else l[1]
        ei = next((j for j in range(2, len(g)) if hm[j] <= LAST_ENTRY and
                   ((side == "long" and h[j] > trig) or (side == "short" and l[j] < trig))), None)
        if ei is None:
            continue
        entry = max(trig, o[ei]) if side == "long" else min(trig, o[ei])
        stop = l[:ei + 1].min() * 0.999 if side == "long" else h[:ei + 1].max() * 1.001
        tgt = RH if side == "long" else RL
        if (side == "long" and (tgt <= entry or stop >= entry)) or (side == "short" and (tgt >= entry or stop <= entry)):
            continue
        px, how = c[-1], "close"
        for j in range(ei, len(g)):
            if (l[j] <= stop) if side == "long" else (h[j] >= stop):
                px, how = stop, "stop"; break
            if (h[j] >= tgt) if side == "long" else (l[j] <= tgt):
                px, how = tgt, "target"; break
        move = (px - entry) if side == "long" else (entry - px)
        gross = POSITION * move / entry
        strong = (h[0] - l[0]) >= 1.5 * typical and ((c[0] < o[0]) if side == "long" else (c[0] > o[0]))
        rows.append({"date": day.isoformat(), "side": side, "strong": int(strong),
                     "range_high": round(RH, 2), "range_low": round(RL, 2), "entry": round(entry, 2),
                     "stop": round(stop, 2), "target": round(tgt, 2), "exit": round(px, 2), "how": how,
                     "pnl_gross": round(gross, 2), "pnl_net": round(gross - POSITION * COST, 2)})
    return rows


def summarise(rows, label):
    p = [r["pnl_net"] for r in rows]
    wins, losses = [x for x in p if x > 0], [x for x in p if x <= 0]
    n = len(p)
    s = {"label": label, "trades": n,
         "win_rate_pct": round(100 * len(wins) / n, 1) if n else None,
         "avg_net_per_trade": round(sum(p) / n, 2) if n else None,
         "total_net": round(sum(p), 2),
         "avg_win": round(sum(wins) / len(wins), 2) if wins else None,
         "avg_loss": round(sum(losses) / len(losses), 2) if losses else None}
    if n >= 50:
        ok = s["avg_net_per_trade"] >= 10 and wins and losses and s["avg_win"] > abs(s["avg_loss"])
        s["verdict"] = "PASS" if ok else "FAIL"
    else:
        s["verdict"] = f"in progress ({n}/50 trades)"
    return s


def load_existing():
    path = os.path.join(DOCS, "sneaky_log.csv")
    if not os.path.exists(path):
        return []
    with open(path) as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["strong"] = int(r["strong"])
        for k in ["range_high", "range_low", "entry", "stop", "target", "exit", "pnl_gross", "pnl_net"]:
            r[k] = float(r[k])
    return rows


def main():
    days = sessions()
    fresh = evaluate(days)
    # Yahoo only keeps ~60 days of 15-min bars: keep logged rows older than the first day this run
    # could evaluate (needs 5 prior sessions), recompute everything from there on.
    first_eval = days[5][0].isoformat() if len(days) > 5 else "9999-12-31"
    kept = [r for r in load_existing() if r["date"] < first_eval]
    rows = kept + fresh
    prev_sessions = 0
    try:
        with open(os.path.join(DOCS, "sneaky_summary.json")) as f:
            prev = json.load(f)
        prev_sessions = prev.get("sessions_observed", 0)
        prev_last = prev.get("last_session")
    except (OSError, ValueError):
        prev_last = None
    with open(os.path.join(DOCS, "sneaky_log.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    traded = [d.isoformat() for d, _ in days if d >= START]
    # sessions counted since START, carried over once days age out of Yahoo's window
    older = prev_sessions - len([d for d in traded if prev_last and d <= prev_last]) if prev_last else 0
    summary = {"strategy": "SPY sneaky pivot paper test (display-only)", "start": START.isoformat(),
               "position_usd": POSITION, "cost_round_trip": "0.01%",
               "pass_rule": "after 50 trades: avg net >= +$10/trade AND avg win > avg loss",
               "sessions_observed": max(older, 0) + len(traded),
               "last_session": traded[-1] if traded else None,
               "all_signals": summarise(rows, "all signals (main test)"),
               "strong_first_bar_only": summarise([r for r in rows if r["strong"]], "strong first bar only")}
    with open(os.path.join(DOCS, "sneaky_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
