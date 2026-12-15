"""One-off: daily closes since START for every symbol in prices.csv (plus CAD=X).

Writes history.csv: date, then one column per Yahoo symbol. Run by hand from the
Actions tab (Price history). Used to rebuild the tracker's Daily history tab.
"""
import csv
import yfinance as yf

START = "2026-08-01"
syms = []
with open("prices.csv") as f:
    for r in csv.DictReader(f):
        s = r["symbol"].strip()
        if s and s not in syms:
            syms.append(s)
if "CAD=X" not in syms:
    syms.append("CAD=X")

data = yf.download(syms, start=START, auto_adjust=False, progress=False, group_by="column")["Close"]
data = data.sort_index()
data.index = [d.date().isoformat() for d in data.index]
data.to_csv("history.csv", index_label="date", float_format="%.4f")
missing = [s for s in syms if s not in data.columns or data[s].dropna().empty]
print(f"{len(data)} days, {len(syms)} symbols, missing: {', '.join(missing) or 'none'}")
