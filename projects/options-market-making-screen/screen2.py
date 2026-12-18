import random
from math import sqrt

import dash_ag_grid as dag
import plotly.graph_objects as go
from dash import Dash, Input, Output, ctx, dcc, html

from options2 import Market, Quoter, Desk

desk = Desk(Quoter(0.05, 0.01), Market(100, 0.2, 0.05))
history_days = [0.0]
history_spot = [desk.market.spot]

lot_columns = ["strike", "kind", "days", "position", "fill", "value", "pnl", "delta", "gamma", "vega", "theta"]
total_columns = ["delta", "gamma", "vega", "theta", "cash", "pnl"]


def grid(grid_id, columns, rows):
    return dag.AgGrid(
        id=grid_id,
        rowData=rows,
        columnDefs=[{"field": c} for c in columns],
        dashGridOptions={"domLayout": "autoHeight"},
        style={"height": None},
    )


def field(label, component):
    return html.Div([html.Label(label), component], style={"display": "flex", "flexDirection": "column"})


def make_chart():
    fig = go.Figure(go.Scatter(x=history_days[-2000:], y=history_spot[-2000:], mode="lines"))
    fig.update_layout(
        title="Underlying",
        xaxis_title="Day",
        yaxis_title="Spot",
        height=300,
        margin={"l": 50, "r": 10, "t": 40, "b": 40},
        uirevision="keep",
    )
    return fig


app = Dash(__name__)
app.layout = [
    html.Div([
        field("Days to expiry", dcc.Input(id="days", type="number", value=30, min=1, style={"width": "90px"})),
        field("Call or put", dcc.Dropdown(id="kind", options=["call", "put"], value="call", clearable=False, style={"width": "100px"})),
        field("Strike", dcc.Input(id="strike", type="number", value=100, min=1, style={"width": "90px"})),
        field("Quantity", dcc.Input(id="quantity", type="number", value=10, min=1, style={"width": "90px"})),
        html.Button("Buy at bid", id="buy"),
        html.Button("Sell at ask", id="sell"),
        field("Days per second", dcc.Dropdown(id="speed", options=[0.1, 0.5, 1, 5], value=1, clearable=False, style={"width": "100px"})),
        html.Div(id="spot"),
    ], style={"display": "flex", "gap": "12px", "alignItems": "flex-end"}),
    html.Div(id="quote"),
    html.H4("Positions"),
    grid("lots", lot_columns, desk.lot_rows()),
    html.H4("Portfolio"),
    grid("totals", total_columns, [desk.totals()]),
    dcc.Graph(id="chart", figure=make_chart(), config={"displayModeBar": False}),
    dcc.Interval(id="timer", interval=1000),
]


@app.callback(
    Output("lots", "rowData"),
    Output("totals", "rowData"),
    Output("spot", "children"),
    Output("quote", "children"),
    Output("chart", "figure"),
    Input("timer", "n_intervals"),
    Input("buy", "n_clicks"),
    Input("sell", "n_clicks"),
    Input("days", "value"),
    Input("kind", "value"),
    Input("strike", "value"),
    Input("quantity", "value"),
    Input("speed", "value"),
)
def update(n, buys, sells, days, kind, strike, quantity, speed):
    valid = days and strike and quantity and days > 0 and strike > 0 and quantity > 0

    if ctx.triggered_id == "buy" and valid:
        desk.buy(strike, kind, days, quantity)
    elif ctx.triggered_id == "sell" and valid:
        desk.sell(strike, kind, days, quantity)
    elif ctx.triggered_id == "timer":
        dt = speed / 365
        desk.market.spot += random.gauss(0, desk.market.spot * desk.market.vol * sqrt(dt))
        desk.advance(dt)
        history_days.append(desk.market.now * 365)
        history_spot.append(desk.market.spot)

    if valid:
        bid, ask = desk.quote(desk.contract(strike, kind, days))
        theo = desk.contract(strike, kind, days).price(desk.market)
        quote_text = f"Quote for this option: bid {bid:.4f}, theo {theo:.4f}, ask {ask:.4f}"
    else:
        quote_text = "Enter days, strike and quantity above zero"

    spot_text = f"Spot: {desk.market.spot:.2f}  Day: {desk.market.now * 365:.1f}"
    return desk.lot_rows(), [desk.totals()], spot_text, quote_text, make_chart()


if __name__ == "__main__":
    app.run()