"""Conditional intervention and illustrative export allocation."""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.optimize import brentq
from statsmodels.stats.diagnostic import (
    acorr_ljungbox,
    breaks_cusumolsresid,
    het_breuschpagan,
)
from statsmodels.tsa.stattools import adfuller, coint, kpss

from .data import cut


def intervention(x):
    y = x.Discount
    X = pd.DataFrame(
        {"const": 1, "oil": x.WTI.diff(), "world": x.BRENT - x.WTI}, index=y.index
    )
    for m in range(2, 13):
        X[str(m)] = (x.index.month == m).astype(float)
    for i in range(1, 7):
        X[f"L{i}"] = y.shift(i)
    rows = []
    for start, date, end in [
        ("2010", cut, x.index.max()),
        ("2016", cut, x.index.max()),
        ("2021", cut, x.index.max()),
        ("2010", cut - pd.DateOffset(months=3), x.index.max()),
        ("2010", cut + pd.DateOffset(months=3), x.index.max()),
        ("2010", pd.Timestamp("2022-05-01"), cut - pd.DateOffset(months=1)),
    ]:
        Z = (
            X.assign(post=(X.index >= date).astype(float))
            .join(y)
            .loc[start:end]
            .dropna()
        )
        for lag in range(1, 7):
            w = Z.drop(columns=["Discount"] + [f"L{i}" for i in range(lag + 1, 7)])
            # Older synthetic panels have a constant Brent premium, absorbed by the intercept.
            if np.ptp(w["world"].to_numpy()) < 1e-10:
                w = w.drop(columns="world")
            model = sm.OLS(Z.Discount, w).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
            lo, hi = model.conf_int().loc["post"]
            rows.append(
                {
                    "start": start,
                    "date": str(date.date()),
                    "placebo": end < cut,
                    "p": lag,
                    "n": model.nobs,
                    "AIC": model.aic,
                    "BIC": model.bic,
                    "beta": model.params.post,
                    "low": lo,
                    "high": hi,
                    "LjungBox": acorr_ljungbox(model.resid, lags=[12]).iloc[0, 1],
                    "BP": het_breuschpagan(model.resid, w)[1],
                    "CUSUM": breaks_cusumolsresid(model.resid)[1],
                }
            )
            if len(rows) == 2:
                delta = []
                for d in x.index:
                    delta.append(
                        model.params.post * (d >= cut)
                        + model.params.L1 * (delta[-1] if delta else 0)
                        + model.params.L2 * (delta[-2] if len(delta) > 1 else 0)
                    )
                cf = x[["WCS"]].assign(no_expansion=x.WCS + delta)
    return pd.DataFrame(rows), cf.loc[cut:]


def equilibrium(
    price: float,
    quantity: float,
    capacity: float,
    es=0.25,
    ed=1.5,
    rail=16.0,
    growth=0.0,
):
    """Units USD/bbl and kb/d. Local linear destination demand."""
    if min(price, quantity, es, ed) <= 0 or capacity < 0 or growth <= -1:
        raise ValueError("Invalid primitives")
    base = quantity * np.array([0.53, 0.25, 0.19, 0.03])
    costs = np.array([6.0, 10.0, 9.0, rail])
    slope = price / (ed * base)
    intercept = price + base * slope + np.array([6, 10, 9, 16])
    caps = np.array([0.57 * quantity, 0.30 * quantity, capacity, 0.15 * quantity])

    def flows(p):
        return np.clip((intercept - costs - p) / slope, 0, caps)

    p = brentq(
        lambda p: quantity * (1 + growth) * (p / price) ** es - flows(p).sum(),
        0,
        intercept.max(),
    )
    q = flows(p)
    shadow = np.maximum(0, intercept - slope * q - costs - p)
    return {
        "price": p,
        "quantity": q.sum(),
        "supply": quantity * (1 + growth) * (p / price) ** es,
        "Midwest": q[0],
        "Gulf": q[1],
        "Pacific": q[2],
        "Rail": q[3],
        "shadow": shadow[2],
        "rent": q @ shadow,
        "freight": q @ costs,
        "surplus": p * q.sum() / (1 + es),
    }


def scenarios(x, capacity=1040, share=0.4, **kwargs):
    ref = x.loc[cut:, ["WCS", "Heavy"]].dropna().mean()
    z = pd.DataFrame(
        {
            k: equilibrium(ref.WCS, ref.Heavy, c, **kwargs)
            for k, c in {
                "original": 300,
                "partial": 595,
                "full": 890,
                "future": capacity,
            }.items()
        }
    ).T
    a = z.iloc[0]
    z["price_effect"] = (z.price - a.price) * a.quantity * share
    z["quantity_effect"] = (z.quantity - a.quantity) * a.price * share
    z["interaction"] = (z.price - a.price) * (z.quantity - a.quantity) * share
    z["daily_kUSD"] = z.iloc[:, -3:].sum(axis=1)
    z["annual_mUSD"] = z.daily_kUSD * 365 / 1000
    return z


def run(x, out):
    if (
        x[["Discount", "BRENT"]].dropna().shape[0] >= 100
        and x.loc[cut:, "Discount"].count() > 6
    ):
        table, cf = intervention(x)
        table.to_csv(out / "intervention.csv", index=False)
        cf.to_csv(out / "conditional.csv")
        from .accounts import account

        port = account(x, cf)
        port.to_csv(out / "portfolio.csv")
        port[["USD_month", "CAD_month"]].resample("YS").sum(min_count=12).to_csv(
            out / "complete_years.csv"
        )
        z = x[["Discount", "WTI", "WCS"]].dropna()
        pd.Series(
            {
                "ADF": adfuller(z.Discount)[1],
                "KPSS": kpss(z.Discount)[1],
                "EngleGranger": coint(z.WTI, z.WCS)[1],
            }
        ).to_csv(out / "tests.csv")
    if not x.loc[cut:, ["WCS", "Heavy"]].dropna().empty:
        scenarios(x).to_csv(out / "routes.csv")
