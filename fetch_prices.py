"""Pull daily closes from Yahoo Finance for every ticker in tickers.csv.

Writes prices.csv with, for each holding:
  ticker, currency, symbol (the Yahoo symbol that worked), base_date, base_close,
  last_date, last_close, change (last_close / base_close), prev_date, prev_close
  (the trading day before last_date, for the daily gain)
plus a USDCAD row with the latest exchange rate.

base_date is the date the tracker's values came from (BASE_DATE below, or the
closest earlier trading day), so change tells the tracker how much each
holding has moved since then.
"""
import csv
import datetime as dt
import sys

import yfinance as yf

BASE_DATE = dt.date(2026, 11, 20)
START = BASE_DATE - dt.timedelta(days=10)


def history(symbol):
    try:
        h = yf.Ticker(symbol).history(start=START.isoformat(), auto_adjust=False)
    except Exception as e:  # network or symbol errors
        print(f"  {symbol}: {e}", file=sys.stderr)
        return None
    h = h["Close"].dropna() if h is not None and len(h) else None
    return h if h is not None and len(h) else None


def closes(h):
    dates = [d.date() for d in h.index]
    base_i = max((i for i, d in enumerate(dates) if d <= BASE_DATE), default=None)
    if base_i is None:
        return None
    prev_i = len(dates) - 2 if len(dates) >= 2 else len(dates) - 1
    return dates[base_i], float(h.iloc[base_i]), dates[-1], float(h.iloc[-1]), dates[prev_i], float(h.iloc[prev_i])


rows, missing = [], []
with open("tickers.csv") as f:
    for r in csv.DictReader(f):
        got = None
        for sym in r["yahoo_symbols"].split("|"):
            h = history(sym.strip())
            if h is not None and (c := closes(h)):
                got = (sym.strip(), *c)
                break
        if got:
            sym, bd, bc, ld, lc, pd_, pc = got
            rows.append([r["ticker"], r["currency"], sym, bd, round(bc, 4), ld, round(lc, 4), round(lc / bc, 6), pd_, round(pc, 4)])
        else:
            missing.append(r["ticker"])
            rows.append([r["ticker"], r["currency"], "", "", "", "", "", "", "", ""])

fx = history("CAD=X")  # USD to CAD
if fx is not None and (c := closes(fx)):
    rows.append(["USDCAD", "CAD", "CAD=X", c[0], round(c[1], 4), c[2], round(c[3], 4), round(c[3] / c[1], 6), c[4], round(c[5], 4)])

with open("prices.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ticker", "currency", "symbol", "base_date", "base_close", "last_date", "last_close", "change", "prev_date", "prev_close"])
    w.writerows(rows)

print(f"{len(rows) - len(missing)} priced, {len(missing)} missing: {', '.join(missing) or 'none'}")
