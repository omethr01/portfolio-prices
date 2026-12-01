# portfolio-prices

Pulls closing prices from Yahoo Finance for the holdings in `tickers.csv` every weekday after the close, and saves them to `prices.csv`. A daily Claude task reads `prices.csv` and updates the All-Accounts Portfolio Tracker sheet.

- `tickers.csv`: one row per holding. `yahoo_symbols` lists the symbols to try in order (`.TO` = TSX, `.NE` = Cboe Canada, where most CDRs trade). Fix a row here if a price comes out wrong.
- `prices.csv`: written by the workflow. `change` is today's close divided by the close on the base date (Nov 20, 2026), the date the tracker's values came from.
- Run it by hand from the Actions tab (Daily prices, Run workflow).

The file holds tickers only, no amounts.
