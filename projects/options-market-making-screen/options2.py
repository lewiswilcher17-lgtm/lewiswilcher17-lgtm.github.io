from math import log, sqrt, exp
from statistics import NormalDist

N = NormalDist().cdf


class Market:
    def __init__(self, spot, vol, rate, now=0):
        self.spot = spot
        self.vol = vol
        self.rate = rate
        self.now = now  # time in years since the start

    def bump(self, spot=0, vol=0, time=0):
        # a copy of the market with small changes, used for the greeks
        return Market(self.spot + spot, self.vol + vol, self.rate, self.now + time)


class Option:
    def __init__(self, strike, expiry, kind):
        self.strike = strike
        self.expiry = expiry  # a date in years since the start, it never changes
        self.kind = kind  # "call" or "put"

    def payoff(self, spot):
        if self.kind == "call":
            return max(spot - self.strike, 0)
        return max(self.strike - spot, 0)

    def price(self, market):
        K = self.strike
        T = self.expiry - market.now
        if T <= 0:
            return self.payoff(market.spot)
        d1 = (log(market.spot / K) + (market.rate + market.vol**2 / 2) * T) / (market.vol * sqrt(T))
        d2 = d1 - market.vol * sqrt(T)
        if self.kind == "call":
            return market.spot * N(d1) - K * exp(-market.rate * T) * N(d2)
        return K * exp(-market.rate * T) * N(-d2) - market.spot * N(-d1)

    def delta(self, market, h=0.01):
        return (self.price(market.bump(spot=h)) - self.price(market.bump(spot=-h))) / (2 * h)

    def gamma(self, market, h=0.01):
        up = self.price(market.bump(spot=h))
        mid = self.price(market)
        down = self.price(market.bump(spot=-h))
        return (up - 2 * mid + down) / h**2

    def vega(self, market, h=0.0001):
        return (self.price(market.bump(vol=h)) - self.price(market.bump(vol=-h))) / (2 * h) / 100

    def theta(self, market, h=1 / 365):
        return self.price(market.bump(time=h)) - self.price(market)


class Book:
    def __init__(self):
        self.positions = {}  # option -> quantity held
        self.costs = {}  # option -> cash paid for it, negative if sold
        self.cash = 0

    def trade(self, option, quantity, price):
        self.positions[option] = self.positions.get(option, 0) + quantity
        self.costs[option] = self.costs.get(option, 0) + quantity * price
        self.cash -= quantity * price

    def delta(self, market):
        total = 0
        for option, quantity in self.positions.items():
            total += quantity * option.delta(market)
        return total

    def gamma(self, market):
        total = 0
        for option, quantity in self.positions.items():
            total += quantity * option.gamma(market)
        return total

    def vega(self, market):
        total = 0
        for option, quantity in self.positions.items():
            total += quantity * option.vega(market)
        return total

    def theta(self, market):
        total = 0
        for option, quantity in self.positions.items():
            total += quantity * option.theta(market)
        return total

    def value(self, market):
        total = 0
        for option, quantity in self.positions.items():
            total += quantity * option.price(market)
        return total

    def pnl(self, market):
        return self.cash + self.value(market)


class Quoter:
    def __init__(self, half_spread, skew):
        self.half_spread = half_spread
        self.skew = skew

    def quote(self, option, position, market):
        mid = option.price(market) - self.skew * position
        bid = mid - self.half_spread
        ask = mid + self.half_spread
        return bid, ask


class Desk:
    def __init__(self, quoter, market):
        self.book = Book()
        self.quoter = quoter
        self.market = market

    def contract(self, strike, kind, days):
        # a new option that expires the given number of days from now
        return Option(strike, self.market.now + days / 365, kind)

    def net_position(self, option):
        # everything held in this strike and kind, whatever the expiry
        total = 0
        for lot, quantity in self.book.positions.items():
            if lot.strike == option.strike and lot.kind == option.kind:
                total += quantity
        return total

    def quote(self, option):
        return self.quoter.quote(option, self.net_position(option), self.market)

    def buy(self, strike, kind, days, quantity):
        option = self.contract(strike, kind, days)
        bid, ask = self.quote(option)
        self.book.trade(option, quantity, bid)

    def sell(self, strike, kind, days, quantity):
        option = self.contract(strike, kind, days)
        bid, ask = self.quote(option)
        self.book.trade(option, -quantity, ask)

    def settle(self, lot):
        quantity = self.book.positions.pop(lot, 0)
        self.book.costs.pop(lot, 0)
        self.book.cash += quantity * lot.payoff(self.market.spot)

    def advance(self, dt):
        self.market.now += dt
        for lot in list(self.book.positions):
            if lot.expiry <= self.market.now:
                self.settle(lot)

    def lot_rows(self):
        rows = []
        for lot, quantity in self.book.positions.items():
            value = quantity * lot.price(self.market)
            cost = self.book.costs[lot]
            rows.append({
                "strike": lot.strike,
                "kind": lot.kind,
                "days": round((lot.expiry - self.market.now) * 365, 1),
                "position": quantity,
                "fill": round(cost / quantity, 4),
                "value": round(value, 4),
                "pnl": round(value - cost, 4),
                "delta": round(quantity * lot.delta(self.market), 4),
                "gamma": round(quantity * lot.gamma(self.market), 4),
                "vega": round(quantity * lot.vega(self.market), 4),
                "theta": round(quantity * lot.theta(self.market), 4),
            })
        return rows

    def totals(self):
        m = self.market
        return {
            "delta": round(self.book.delta(m), 4),
            "gamma": round(self.book.gamma(m), 4),
            "vega": round(self.book.vega(m), 4),
            "theta": round(self.book.theta(m), 4),
            "cash": round(self.book.cash, 4),
            "pnl": round(self.book.pnl(m), 4),
        }