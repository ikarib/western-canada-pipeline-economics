"""Conditional May 2017 investment screen, ACT/365.25 and nominal CAD millions."""

from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq

from .audit import check_exhibit

data = yaml.safe_load(Path("configs/sanction.yaml").read_text())
decision = data["decision"]
estimate = data["estimate"]
defaults = data["assumed"]


def audit(out: Path, refresh=False):
    """Pin the refiled exhibit. Use only the embedded 2017 report."""
    items = ["02-03-2017", "7,418.3", "585.2"] + [
        f"{v:.2f}" for pair in estimate["tolls"].values() for v in pair
    ]
    check_exhibit(
        "cpcn",
        estimate["archive"],
        estimate["sha256"],
        {83: items, 84: ["Annual Spend Forecast"]},
        out,
        refresh,
    )


def screen(**options) -> tuple[pd.DataFrame, dict]:
    """Model fixed service revenue net of legacy cash. Variable charges pass through."""
    if options.keys() - defaults.keys():
        raise ValueError("Unknown input")
    a = defaults | options
    fid = decision["date"]
    if fid != date(2017, 5, 25) or max(estimate["date"], decision["cash_as_of"]) > fid:
        raise ValueError("Outside decision information set")
    routes = a["routes"]
    if (
        routes.keys() != estimate["tolls"].keys()
        or min(routes.values()) < 0
        or not np.isclose(sum(routes.values()), 1)
        or not all(
            0 <= a[k] <= 1 for k in ["large", "long", "spot_fill", "renewal", "tax"]
        )
        or not 0 <= a["interim_spend"] < decision["remaining_cash"]
        or a["rate"] < 0
        or a["delay"] < 0
        or a["life"] < 20
        or a["overrun"] < 0
    ):
        raise ValueError("Invalid assumptions")
    toll = sum(w * np.array(estimate["tolls"][name]) for name, w in routes.items())
    short, long = toll.reshape(2, 2) @ np.array([1 - a["large"], a["large"]])
    weights = np.array(estimate["spending"], float)
    weights[0] -= estimate["through_march"] - estimate["through_2016"]
    draws = decision["remaining_cash"] * weights / weights.sum()
    if a["interim_spend"] >= draws[0]:
        raise ValueError("Interim draw exceeds first period")
    draws[0] -= a["interim_spend"]
    draws *= 1 + a["overrun"]
    first = decision["completion"].year + 1 + a["delay"]
    years = np.arange(fid.year, first + a["life"])
    t = np.array([(date(int(y), 12, 31) - fid).days / 365.25 for y in years])
    age = years - first
    growth = np.where(age >= 0, (1 + a["escalation"]) ** age, 0)
    billed = decision["firm"] * 0.365 * growth
    spot = (
        (decision["capacity"] - decision["firm"])
        * a["spot_fill"]
        * 0.365
        * growth
        * toll[0]
    )
    contracted = renewed = np.zeros(len(years))
    for duration, share, price in [(15, 1 - a["long"], short), (20, a["long"], long)]:
        contracted = contracted + billed * share * price * (age < duration)
        renewed = renewed + billed * share * price * (age >= duration) * a["renewal"]
    revenue = contracted + renewed + spot
    spend = np.zeros(len(years))
    spend[[0, 1, 2, first - fid.year]] = draws
    op = growth * a["fixed_cost"]
    maintenance = growth * a["sustaining"]
    legacy = growth * a["legacy_cash"]
    depreciation = (age >= 0) * draws.sum() / a["life"]
    tax = a["tax"] * np.maximum(revenue - op - depreciation, 0)
    cash = revenue - op - maintenance - legacy - tax - spend
    pv = cash / (1 + a["rate"]) ** t

    def npv(r):
        return (cash / (1 + r) ** t).sum()

    irr = (
        brentq(npv, -0.5, 2)
        if (cash[age >= 1] >= 0).all() and npv(-0.5) * npv(2) < 0
        else np.nan
    )
    frame = pd.DataFrame(
        {
            "year": years,
            "years_from_FID": t,
            "construction": spend,
            "firm": contracted,
            "renewed": renewed,
            "spot": spot,
            "opex": op,
            "sustaining": maintenance,
            "legacy_after_tax": legacy,
            "tax": tax,
            "cash": cash,
            "pv": pv,
        }
    )
    return frame, {
        "NPV": pv.sum(),
        "IRR": irr,
        "PV_build": (spend / (1 + a["rate"]) ** t).sum(),
        "first_year_revenue": revenue[age == 0][0],
        "break_even_level_FCF": (spend / (1 + a["rate"]) ** t).sum()
        / ((1 + a["rate"]) ** (-t[age >= 0])).sum(),
    }


def export(out: Path) -> pd.DataFrame:
    out.mkdir(parents=True, exist_ok=True)
    screen()[0].to_csv(out / "sanction_cash.csv", index=False)
    cases = {
        "reference": {},
        "6 percent": {"rate": 0.06},
        "10 percent": {"rate": 0.10},
        "no spot": {"spot_fill": 0},
        "no renewal": {"renewal": 0},
        "two-year delay": {"delay": 2},
        "30 percent overrun": {"overrun": 0.3},
        "combined downside": {"delay": 2, "overrun": 0.3, "spot_fill": 0, "renewal": 0},
        "interim 100m spent": {"interim_spend": 100},
    }
    table = pd.DataFrame({k: screen(**v)[1] for k, v in cases.items()}).T
    table.to_csv(out / "sanction_cases.csv")
    return table
