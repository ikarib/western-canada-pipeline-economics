"""Constant CAD millions, hypothetical incremental project."""

from pathlib import Path

import numpy as np
import numpy_financial as nf
import pandas as pd
import yaml
from scipy.optimize import brentq

base = yaml.safe_load(Path("configs/valuation.yaml").read_text())


def dcf(a):
    n = a["life"]
    t = np.arange(n + a["delay"] + 1)
    active = t > a["delay"]
    dep = active * a["cost"] / n
    rb = np.where(active, a["cost"] - np.cumsum(dep) + dep / 2, 0)
    volume = a["capacity"] * 0.365
    firm = active * volume * a["committed"]
    spot = active * volume * max(0, a["utilization"] - a["committed"])
    revenue = (firm + spot) * a["toll"]
    op = active * a["opex"]
    taxes = np.maximum(0, revenue - op - dep) * a["tax"]
    rr = op + dep + rb * a["rate"] / (1 - a["tax"])
    capex = (t == 0) * a["cost"] + active * a["maintenance"]
    close = (t == t[-1]) * a["retirement"]
    cash = revenue - op - taxes - capex - close
    pv = cash / (1 + a["rate"]) ** t
    return pd.DataFrame(
        {
            "year": t,
            "firm": firm,
            "spot": spot,
            "revenue": revenue,
            "opex": op,
            "dep": dep,
            "tax": taxes,
            "capex": capex,
            "close": close,
            "rate_base": rb,
            "requirement": rr,
            "indicative_toll": rr / np.where(active, firm + spot, np.nan),
            "cash": cash,
            "pv": pv,
        }
    )


def metrics(a):
    x = dcf(a)

    def root(key, hi):
        def f(v):
            return dcf(dict(a, **{key: v})).pv.sum()

        return 0 if f(0) >= 0 else brentq(f, 0, hi) if f(hi) >= 0 else np.nan

    def pay(s):
        return next(iter(x.year[s.cumsum() >= 0]), np.nan)

    return {
        "NPV": x.pv.sum(),
        "IRR": nf.irr(x.cash),
        "payback": pay(x.cash),
        "discounted": pay(x.pv),
        "toll": root("toll", 100),
        "utilization": root("utilization", 1),
    }


def risk(a, n=10000, seed=42):
    rng = np.random.default_rng(seed)
    cost, toll, op, rate = rng.standard_normal((4, n))
    I = a["cost"] * np.exp(0.18 * cost)
    r = np.clip(a["rate"] + 0.012 * rate, 0.01, 0.2)
    delay = a["delay"] + (cost > 1)
    value = -I
    demand = np.zeros(n)
    for t in range(1, a["life"] + 1):
        demand = 0.8 * demand + 0.6 * rng.standard_normal(n)
        util = np.clip(a["utilization"] + 0.1 * demand, a["committed"], 1)
        margin = a["capacity"] * 0.365 * util * a["toll"] * np.exp(0.1 * toll) - a[
            "opex"
        ] * np.exp(0.12 * op + 0.04 * cost)
        cf = (
            margin
            - a["tax"] * np.maximum(0, margin - I / a["life"])
            - a["maintenance"]
            - (t == a["life"]) * a["retirement"]
        )
        value += cf / (1 + r) ** (delay + t)
    return pd.Series(value, name="NPV")


def summary(v):
    return pd.Series(
        dict(
            mean=v.mean(),
            negative=(v < 0).mean(),
            ES5=v[v <= v.quantile(0.05)].mean(),
            MCSE=v.sem(),
            **{f"p{i}": v.quantile(i / 100) for i in [5, 10, 50, 90, 95]},
        )
    )


def export(out):
    dcf(base).to_csv(out / "cash.csv", index=False)
    v = risk(base)
    print(metrics(base), summary(v))
    pd.DataFrame({n: summary(v.iloc[:n]) for n in [1000, 5000, 10000]}).to_csv(
        out / "risk.csv"
    )
