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
    return paths(a, n, seed, returns=False)["NPV"]


def paths(a, n=10000, seed=42, returns=True):
    """Sample common independent drivers for project NPV and conventional cash-flow IRR."""
    shocks = np.random.default_rng(seed).standard_normal((4 + a["life"], n))
    return simulate(a, shocks, returns)


def simulate(a: dict, shocks: np.ndarray, returns: bool) -> pd.DataFrame:
    cost, toll, op, rate = shocks[:4]
    n = len(cost)
    flows = []
    I = a["cost"] * np.exp(0.18 * cost)
    r = np.clip(a["rate"] + 0.012 * rate, 0.01, 0.2)
    delay = a["delay"] + (cost > 1)
    value = -I
    demand = np.zeros(n)
    for t in range(1, a["life"] + 1):
        demand = 0.8 * demand + 0.6 * shocks[3 + t]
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
        if returns:
            flows.append(cf)
    result = pd.DataFrame({"NPV": value, "hurdle": r})
    if returns:
        result["IRR"] = conventional_irr(I, delay, np.asarray(flows))
    return result


def conventional_irr(cost, delay, flows):
    """Bracket a unique IRR only on paths with nonnegative operating flows after closure costs."""

    def npv(rate):
        pv = 0
        for flow in flows[::-1]:
            pv = (pv + flow) / (1 + rate)
        return pv / (1 + rate) ** delay - cost

    low = np.full(len(cost), -0.95)
    high = np.full(len(cost), 10.0)
    valid = (flows >= 0).all(axis=0) & (npv(low) >= 0) & (npv(high) <= 0)
    for _ in range(40):
        mid = (low + high) / 2
        above = npv(mid) > 0
        low, high = np.where(above, mid, low), np.where(above, high, mid)
    return np.where(valid, (low + high) / 2, np.nan)


def sensitivity(a: dict, n: int = 10000, seed: int = 114) -> pd.DataFrame:
    """Jansen pick-freeze estimators. Group the entire demand innovation path."""
    A, B = np.random.default_rng(seed).standard_normal((2, 4 + a["life"], n))

    def evaluate(s):
        return simulate(a, s, False).NPV.to_numpy()

    x, y = evaluate(A), evaluate(B)
    var = np.var(np.r_[x, y])
    if var == 0:
        raise ValueError("Zero output variance")
    rows = {}
    for j, name in enumerate(
        [
            "Build cost and delay",
            "Toll",
            "Operating cost innovation",
            "Discount rate",
            "Demand innovations",
        ]
    ):
        c = A.copy()
        group = j if j < 4 else slice(4, None)
        c[group] = B[group]
        z = evaluate(c)
        rows[name] = [
            1 - np.mean((y - z) ** 2) / (2 * var),
            np.mean((x - z) ** 2) / (2 * var),
        ]
    return pd.DataFrame.from_dict(
        rows, orient="index", columns=["First order", "Total effect"]
    )


def returns_summary(p: pd.DataFrame) -> pd.Series:
    d = p.dropna(subset=["IRR"])
    return pd.Series(
        {
            "paths": len(p),
            "bracketed": len(d),
            "share_above_own_hurdle": (d.IRR > d.hurdle).mean(),
            **{f"p{i}": d.IRR.quantile(i / 100) for i in [5, 10, 50, 90, 95]},
        }
    )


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
    p = paths(base)
    p.to_csv(out / "risk_paths.csv", index=False)
    returns_summary(p).to_csv(out / "risk_returns.csv")
    sensitivity(base).to_csv(out / "sobol.csv")
    v = p.NPV
    print(metrics(base), summary(v))
    pd.DataFrame({n: summary(v.iloc[:n]) for n in [1000, 5000, 10000]}).to_csv(
        out / "risk.csv"
    )
