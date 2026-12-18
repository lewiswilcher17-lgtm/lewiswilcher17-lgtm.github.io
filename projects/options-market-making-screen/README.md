# Options market-making screen

A Python simulation of an options market maker's desk. It quotes options, fills trades at its own bid and ask, tracks the resulting positions and Greeks, settles options at expiry, and shows everything on a live screen.

The market is simulated: the underlying follows a random walk with constant volatility. It is not connected to any real market data or broker.

![Screenshot of the screen](screenshot.png)

## What it does

- **Pricing.** Black-Scholes prices for European calls and puts.
- **Greeks.** Delta, gamma, vega (per volatility point) and theta (per day), calculated by bumping an input and repricing, then summed across positions for the portfolio.
- **Quoting.** Bid and ask are the theoretical value, shifted down when the desk is long and up when it is short, plus or minus a half spread (mid = theo - skew x position).
- **Positions and P&L.** Each trade is its own position with a fixed expiry date. The screen shows fill price, value, P&L and Greeks for each one, and cash and P&L for the whole book.
- **Time.** A market clock advances every second. Expired options settle into cash, so the result is locked in.
- **Screen.** An input bar (days to expiry, call or put, strike, quantity), live positions and portfolio tables, and a chart of the underlying through time.

## Run it

```
pip install dash dash-ag-grid
python screen.py
```

Then open http://127.0.0.1:8050 in a browser. Tested on Python 3.11.

## Structure

- `options.py` holds the model: `Market`, `Option`, `Book`, `Quoter` and `Desk`. It has no web code, so it can be tested on its own.
- `screen.py` holds the Dash app: layout, one callback and the chart.

## Limits

- Flat volatility, constant rate and no dividends.
- European calls and puts only.
- Quote skew uses the net position in a strike and call or put across all expiries.
- Market data is random, so prices say nothing about real markets.

## Next

Barrier options, trading the underlying to hedge delta, and a skew based on the book's total vega.
