"""National supply-use calibrated equilibrium. CAD millions at benchmark prices."""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from .corridor import Corridor
from .national import NAMES, aggregate, extract


def sam(b: pd.DataFrame) -> pd.DataFrame:
    """Entries are receipts of rows from columns. Saving and net taxes close budgets."""
    goods = ["Goods " + i for i in NAMES]
    labels = (
        NAMES
        + goods
        + ["Labour", "Capital", "Household", "Government", "Saving", "Foreign"]
    )
    s = pd.DataFrame(0.0, index=labels, columns=labels)
    s.loc[goods, NAMES] = b[NAMES].to_numpy()
    s.loc[NAMES, goods] = np.diag(b.Output - b.Exports)
    s.loc[NAMES, "Foreign"] = b.Exports
    s.loc["Foreign", goods] = b.Imports.to_numpy()
    for name in ["Labour", "Capital"]:
        s.loc[name, NAMES] = b[name]
        s.loc["Household", name] = b[name].sum()
    s.loc["Government", NAMES] = b.Indirect
    s.loc[goods, "Household"] = b.Household.to_numpy()
    s.loc[goods, "Government"] = b.Government.to_numpy()
    s.loc[goods, "Saving"] = b.Investment.to_numpy()
    s.loc["Government", "Household"] = b.Government.sum() - b.Indirect.sum()
    s.loc["Saving", "Foreign"] = b.Imports.sum() - b.Exports.sum()
    s.loc["Saving", "Household"] = b.Investment.sum() - s.loc["Saving", "Foreign"]
    if (s.sum(0) - s.sum(1)).abs().max() > 1e-5:
        raise ValueError("SAM imbalance")
    return s


def mean_price(p, q, weight, power):
    """Normalized CES dual price or CET revenue index, including Cobb-Douglas limit."""
    if abs(power) < 1e-9:
        return p**weight * q ** (1 - weight)
    return (weight * p**power + (1 - weight) * q**power) ** (1 / power)


def solve(
    b: pd.DataFrame,
    shock: float = 0.0,
    mobile: bool = False,
    arm: float = 2.0,
    cet: float = 2.0,
    sigma: float = 1.0,
    scale: float = 1.0,
    corridor: Corridor | None = None,
) -> tuple[pd.DataFrame, dict]:
    """Solve log prices and output. Trade balance fixed in world units. Fixed government and investment quantities."""
    if min(arm, cet, sigma, scale, 1 + shock) <= 0 or b.index.tolist() != NAMES:
        raise ValueError("Invalid calibration or elasticities")
    sam(b)
    X, M, E, L, K, H, G, I, T = (
        b[k].to_numpy()
        for k in [
            "Output",
            "Imports",
            "Exports",
            "Labour",
            "Capital",
            "Household",
            "Government",
            "Investment",
            "Indirect",
        ]
    )
    gross_exports = E.copy()
    resource = 0.0
    if corridor:
        X, E, K = X.copy(), E.copy(), K.copy()
        X[0] -= corridor.initial_rent
        E[0] -= corridor.initial_rent
        K[0] -= corridor.initial_rent
        resource = K[0] * corridor.resource
        K[0] -= resource
    D = X - E
    if np.min(np.r_[X, M, E, L, K, H, D]) <= 0:
        raise ValueError("Nonpositive calibration share")
    Z = b[NAMES].to_numpy()
    A = np.array([1, 1 + shock, 1, 1, 1])
    foreign = (M - gross_exports).sum()
    size = 12 if mobile else 16
    binding = False
    fixed_ratio = (
        np.log(corridor.barrel / (corridor.barrel - corridor.premium))
        if corridor
        else 0
    )

    def evaluate(logz, report=False):
        z = np.exp(logz)
        p, y, w, r = z[:5], X * z[5:10], z[10], z[11:size]
        # Solve in units of the external numeraire, scaling prices explicitly.
        p, w, r = p * scale, w * scale, r * scale
        B = mean_price(p, scale, D / (D + M), 1 - arm)
        world = np.full(5, float(scale))
        if corridor:
            idx, q, other, wedge = corridor.route(
                E[0], logz[-1] if binding else fixed_ratio
            )
            world[0] *= idx
            if not binding:
                wedge = 0.0
        P = mean_price(p, world, D / X, 1 + cet)
        v = mean_price(w, r, L / (L + K), 1 - sigma)
        # Output-based net levies stay proportional to the revenue price.
        va = v * (L + K)
        unit_resource = scale
        if resource:
            # Fixed resource supply eliminates its rental rate analytically.
            share = resource / (L[0] + K[0] + resource)
            unit_resource = v[0] * (y[0] / X[0]) ** (1 / (1 - share))
            va[0] = (
                (L[0] + K[0] + resource) * v[0] ** (1 - share) * unit_resource**share
            )
        unit = (B @ Z + va) / X / A + P * T / X
        mult = y / X / A
        l = mult * L * (v / w) ** sigma
        k = mult * K * (v / r) ** sigma
        if resource:
            adjust = (unit_resource / v[0]) ** share
            l[0] *= adjust
            k[0] *= adjust
        exports = E * y / X * (world / P) ** cet
        rent = remit = initial_remit = 0.0
        if corridor:
            bundles = exports[0] / E[0]
            flow = q * bundles
            exports[0] = other * bundles + flow * 0.365 * corridor.barrel
            rent = flow * 0.365 * wedge
            remit = corridor.foreign * rent
            initial_remit = corridor.foreign * corridor.initial_rent
        levy = P * T * y / X
        transfer = B @ G - levy.sum()
        saving = B @ I - scale * (foreign + initial_remit)
        income = w * L.sum() + (r * K).sum() - transfer - saving
        income += unit_resource * resource + scale * (rent - remit)
        C = H / H.sum() * income / B
        use = Z @ mult + C + I + G
        domestic = use * D / (D + M) * (B / p) ** arm
        imports = use * M / (D + M) * (B / scale) ** arm
        residual = np.r_[
            (unit - P) / scale,
            (domestic - D * y / X * (p / P) ** cet) / D,
            l.sum() / L.sum() - 1,
            k.sum() / K.sum() - 1 if mobile else k / K - 1,
        ]
        if binding:
            residual = np.r_[residual, flow / corridor.capacity - 1]
        if not report:
            return residual
        cpi = np.exp(np.log(B) @ (H / H.sum()))
        gdp = (C + I + G + exports - imports).sum()
        initial = (H + I + G + gross_exports - M).sum()
        table = pd.DataFrame(
            {
                "output": y,
                "output_change_pct": 100 * (y / X - 1),
                "exports": exports,
                "imports": imports,
                "labour": l,
                "capital": k,
                "rental": r / scale,
                "domestic_price": p / scale,
                "consumption": C,
            },
            index=NAMES,
        )
        details = {}
        if corridor:
            details = {
                "capacity": corridor.capacity,
                "flow": flow,
                "shadow": wedge,
                "rent": rent,
                "domestic_rent": rent - remit,
                "foreign_rent": remit,
                "resource_income": unit_resource * resource / scale,
                "slack": corridor.capacity - flow,
                "other_exports": other * bundles,
            }
        return table, {
            **details,
            "EV": income / cpi - H.sum(),
            "CV": (income - H.sum() * cpi) / scale,
            "real_wage": w / cpi,
            "real_GDP": gdp,
            "GDP_change_pct": 100 * (gdp / initial - 1),
            "indirect": levy.sum() / scale,
            "net_household_levy": transfer / scale,
            "private_saving": saving / scale,
            "government_error": (levy.sum() + transfer - B @ G) / scale,
            "external_error": (imports - exports).sum()
            - foreign
            + remit
            - initial_remit,
            "household_error": (income - B @ C) / scale,
            "residual": abs(residual).max(),
        }

    def fit(count):
        result = least_squares(
            evaluate, np.zeros(count), gtol=1e-13, ftol=1e-13, xtol=1e-13
        )
        table, m = evaluate(result.x, True)
        return result, table, m

    result, table, m = fit(size)
    if corridor and m["slack"] < -1e-8:
        binding = True
        result, table, m = fit(size + 1)
    if corridor and (
        min(m["slack"], m["shadow"]) < -1e-7 or abs(m["slack"] * m["shadow"]) > 1e-6
    ):
        raise RuntimeError("Corridor complementarity")
    if (
        not result.success
        or m["residual"] > 1e-8
        or max(
            abs(m[i]) for i in ["government_error", "external_error", "household_error"]
        )
        > 1e-4
        or (table.consumption <= 0).any()
    ):
        raise RuntimeError(m)
    return table, m


def benchmark() -> pd.DataFrame:
    return pd.read_csv("data/metadata/canada2023.csv", index_col=0)


def export(out: Path, refresh: bool = False, rebuild: bool = False):
    b = aggregate(extract(refresh)) if rebuild or refresh else benchmark()
    if rebuild and not np.allclose(b, benchmark(), rtol=1e-9, atol=1e-6):
        raise ValueError(
            "SUT vintage changed. Inspect revisions before replacing the benchmark."
        )
    out.mkdir(exist_ok=True, parents=True)
    b.to_csv(out / "national_io.csv")
    sam(b).to_csv(out / "national_sam.csv")
    rows = []
    for mobile in [False, True]:
        for shock in [0, 0.01, 0.02]:
            for sigma in [1] if not shock else [0.6, 1, 1.4]:
                t, m = solve(b, shock, mobile, sigma=sigma)
                if not shock and not np.allclose(t.output, b.Output):
                    raise ValueError("Benchmark")
                if sigma == 1 and shock == 0.02:
                    t.to_csv(out / ("mobile.csv" if mobile else "specific.csv"))
                    if not mobile:
                        t.to_csv(out / "cge.csv")
                rows.append(dict(mobile=mobile, shock=shock, sigma=sigma, **m))
    frame = pd.DataFrame(rows)
    frame.to_csv(out / "national_results.csv", index=False)
    return frame
