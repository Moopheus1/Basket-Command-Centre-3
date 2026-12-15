"""Hourly price log for the open-hour paper test (display-only).

Writes only docs/open_hour_prices.csv: one row per ticker per completed US session, with the
9:30 ET open, the 10:30 ET price (close of the first 60-minute bar) and the session close.
Never touches data.json, any panel file or another forward log. No ratings or results are stored here.
Every run re-downloads the whole window, so a missed run never leaves a gap.
"""
import csv
import os
from datetime import date, datetime
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
FIRST, LAST = date(2026, 11, 2), date(2027, 2, 11)   # starts early so it can be checked against the backtest
TICKERS = ("QQQ ABNB IDXX LIN PLTR CDNS FAST ADSK MPWR MU SHOP CSCO CCEP MAR SNPS WDC ROP "
           "AVGO AMGN VRTX HON").split()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "open_hour_prices.csv")
FIELDS = ["date", "ticker", "open_0930", "price_1030", "close", "bars"]


def rows_for(ticker, df, now, daily):
    """df: 60-minute bars (timezone-aware index). daily: {date: official close}; hourly bars miss
    the last half hour of early-close days, so the close never comes from them."""
    df = df.dropna(subset=["Open", "Close"])
    ny = df.index.tz_convert(ET)
    df = df.assign(d=ny.date, hm=ny.strftime("%H:%M"))
    df = df[(df.hm >= "09:30") & (df.hm < "16:00")].sort_index()
    out = []
    for d, g in df.groupby("d"):
        if not FIRST <= d <= LAST:
            continue
        if g.hm.iloc[0] != "09:30" or len(g) < 2 or d not in daily:
            print("skipped", ticker, d, list(g.hm))
            continue
        if len(g) < 7:   # early close, or Yahoo left bars out: the bars column shows it
            print("short day", ticker, d, list(g.hm))
        if d > now.date() or (d == now.date() and (now.hour, now.minute) < (16, 15)):
            continue
        out.append({"date": d.isoformat(), "ticker": ticker, "open_0930": round(float(g.Open.iloc[0]), 4),
                    "price_1030": round(float(g.Close.iloc[0]), 4),
                    "close": round(daily[d], 4), "bars": len(g)})
    return out


def main():
    import yfinance as yf
    now, rows, missing = datetime.now(ET), [], []
    for t in TICKERS:
        df = yf.Ticker(t).history(period="6mo", interval="60m", auto_adjust=False, prepost=False)
        dd = yf.Ticker(t).history(period="6mo", interval="1d", auto_adjust=False).dropna(subset=["Close"])
        daily = {i.date(): float(c) for i, c in dd["Close"].items()}
        got = rows_for(t, df, now, daily) if not df.empty else []
        rows += got
        if not got:
            missing.append(t)
    if missing:   # keep the last good file rather than save a partial one
        raise SystemExit("no hourly data for: " + ", ".join(missing))
    rows.sort(key=lambda r: (r["date"], TICKERS.index(r["ticker"])))
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows, last session", rows[-1]["date"])


if __name__ == "__main__":
    main()
