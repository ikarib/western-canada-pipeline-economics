"""Incremental retrospective TMX screen, nominal CAD millions, December year-ends."""

import calendar
from pathlib import Path

import numpy as np
import numpy_financial as nf
import pandas as pd
import yaml

from .data import factor

source = yaml.safe_load(Path("configs/history.yaml").read_text())
defaults = source["assumed"]


def tariffs() -> pd.DataFrame:
    t = pd.Series(source["tariff_fixed"], name="fixed_m3").to_frame()
    t["variable_m3"] = source["tariff_variable"]
    t["CAD_per_bbl"] = (t.fixed_m3 + t.variable_m3) / factor
    return t


def draws(shift: int = 0) -> pd.Series:
    """Allocate the pre-2021 residual by gross spend weights. Consolidate prior costs in 2018."""
    c = source["construction"]
    d = pd.Series(c["direct"], dtype=float)
    residual = c["cumulative_2023"] - d.loc[:2023].sum()
    gross = c["gross_2020"]
    weights = (
        np.array(
            [
                gross - c["gross_2019_draw"] - c["gross_2020_draw"],
                c["gross_2019_draw"],
                c["gross_2020_draw"],
            ]
        )
        / gross
    )
    d.loc[2025] -= c["credit_2025"]
    d.loc[2026] = c["cleanup_2026"]
    return (
        pd.concat(
            [pd.Series(residual * weights, index=np.arange(2018, 2021) + shift), d]
        )
        .groupby(level=0)
        .sum()
    )


def contracts(long_share: float, escalation: float) -> pd.Series:
    """Allocate the undisaggregated balance across service months without changing its sum."""
    r = source["rpo"]
    w = pd.Series(
        {
            y: (1 + escalation) ** (y - 2030) * alive(y, long_share)
            for y in range(2031, 2045)
        }
    )
    return pd.concat(
        [
            pd.Series({y: v for y, v in r.items() if isinstance(y, int)}),
            w * r["thereafter"] / w.sum(),
        ]
    )


def alive(y: int, long_share: float) -> float:
    def term(end):
        return 1 if y < end else (4 / 12 if y == end else 0)

    return (1 - long_share) * term(2039) + long_share * term(2044)


def valuation(**options) -> tuple[pd.DataFrame, dict]:
    """Value expanded and legacy systems on the same basis, with a tax shield proxy."""
    if options.keys() - defaults.keys():
        raise ValueError("Unknown assumption")
    a = defaults | options
    if not (
        0 <= a["long_share"] <= 1
        and 0.8 <= a["committed"] <= 0.9
        and 0 <= a["utilization"] <= 1
        and 0 <= a["tax"] < 1
        and a["rate"] >= 0
        and a["end"] >= 2044
        and a["early_shift"] in (-1, 0, 1)
    ):
        raise ValueError("Invalid assumptions")
    cost = draws(a["early_shift"])
    rpo = contracts(a["long_share"], a["escalation"])
    rate = a["rate"]
    cap = a["capacity"]
    actual = source["actual"]
    # Infer blended fee component from recognized fee income. Spot fixed charge is a route proxy.
    spot = source["tariff_fixed"]["spot"] / factor / (1 + a["escalation"])
    unit = (actual[2025]["fees"] - spot * a["spot_2025"] * 0.365) / (
        0.365 * a["supplied_2025"]
    )
    if unit < 0:
        raise ValueError("Fee bridge implies negative residual")
    records = []
    for y in range(int(cost.index.min()), a["end"] + 1):
        infl = (1 + a["inflation"]) ** (y - 2025)
        escal = (1 + a["escalation"]) ** (y - 2025)
        legacy = source["legacy"]
        old_ebitda = (
            legacy["ebitda"] * infl * (1 + a["inflation"]) ** 2 * a["legacy_scale"]
            if y >= 2024
            else 0
        )
        old_cap = (
            legacy["capital"] * infl * (1 + a["inflation"]) ** 2 * a["legacy_scale"]
            if y >= 2024
            else 0
        )
        booked = renewed = extra = fee = adj = other = opex = maint = 0.0
        if y in actual:
            v = actual[y]
            booked, fee, adj, other, opex, maint = [
                v[k]
                for k in [
                    "firm",
                    "fees",
                    "regulatory",
                    "ancillary",
                    "opex",
                    "maintenance",
                ]
            ]
        if y >= 2026:
            days = (365 + calendar.isleap(y)) / 1000
            volume = a["throughput_2026"] if y == 2026 else cap * a["utilization"]
            share = 0.8 if y == 2026 else a["committed"]
            booked = rpo.get(y, 0)
            # Renew expired service at a fraction of the escalated 2030 annual run rate.
            full = rpo[2030] * (1 + a["escalation"]) ** (y - 2030)
            renewed = full * (1 - alive(y, a["long_share"])) * a["renewal"]
            extra = full * (share / 0.8 - 1)
            fee = days * (
                volume * unit * infl + max(volume - cap * share, 0) * spot * escal
            )
            other = actual[2025]["ancillary"] * infl
            opex = actual[2025]["opex"] * infl
            maint = a["maintenance_2026"] * (1 + a["inflation"]) ** (y - 2026)
        ebitda = booked + renewed + extra + fee + adj + other - opex
        margin = ebitda - old_ebitda
        investment = cost.get(y, 0)
        # Equal annual depreciation proxy for the observed build, no carryforward assumed.
        shield = cost.loc[:2025].sum() / 40 if 2024 <= y <= 2063 else 0
        tax = max(0, margin - shield) * a["tax"]
        closing = a["retirement"] if y == a["end"] else 0
        pretax = margin - maint + old_cap - investment - closing
        cash = pretax - tax
        records.append(
            {
                "year": y,
                "construction": investment,
                "firm": booked,
                "renewal": renewed,
                "additional_firm": extra,
                "fees": fee,
                "regulatory": adj,
                "ancillary": other,
                "opex": opex,
                "EBITDA": ebitda,
                "legacy_EBITDA": old_ebitda,
                "maintenance": maint,
                "legacy_capital": old_cap,
                "closure": closing,
                "pretax": pretax,
                "tax_proxy": tax,
                "cash": cash,
                "PV2018": cash / (1 + rate) ** (y - 2018),
                "PV2025": cash / (1 + rate) ** (y - 2025) if y > 2025 else 0,
            }
        )
    x = pd.DataFrame(records).set_index("year")
    return x, {
        "retrospective_2018": x.PV2018.sum(),
        "forward_2025": x.PV2025.sum(),
        "pretax_2018": (x.pretax / (1 + rate) ** (x.index - 2018)).sum(),
        "IRR": nf.irr(x.cash),
        "cost_to_2025": x.loc[:2025, "construction"].sum(),
    }


def export_history(out: Path) -> pd.DataFrame:
    x, _ = valuation()
    x.to_csv(out / "tmx_annual.csv")
    tariffs().to_csv(out / "tmx_tariffs.csv")
    cases = {
        "reference": {},
        "lower hurdle": {"rate": 0.06},
        "higher hurdle": {"rate": 0.10},
        "no renewal revenue": {"renewal": 0},
        "full renewal": {"renewal": 1},
        "90% reserved sensitivity": {"committed": 0.9},
        "earlier spend": {"early_shift": -1},
        "later spend": {"early_shift": 1},
        "strong legacy": {"legacy_scale": 1.5},
        "no shield tax burden (pretax)": {"tax": 0},
    }
    results = pd.DataFrame(
        {name: valuation(**args)[1] for name, args in cases.items()}
    ).T
    results.to_csv(out / "tmx_scenarios.csv")
    return results
