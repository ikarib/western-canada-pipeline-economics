"""Experimental option and five-industry illustrative economy."""

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from .finance import dcf


def option(a, sigma=0.2, years=5, n=20000, seed=16):
    """CRR and split sample LSM under the same lognormal proxy measure."""
    k = a["cost"]
    s = dcf(a).pv.sum() + k
    if s <= 0 or sigma <= 0:
        raise ValueError("Positive PV and volatility required")
    r = 0.03
    carry = 0.02
    u = np.exp(sigma)
    prob = (np.exp(carry) - 1 / u) / (u - 1 / u)
    if not 0 < prob < 1:
        raise ValueError("Invalid transition")

    def grid(j):
        return s * u ** (2 * np.arange(j + 1) - j)

    v = np.maximum(grid(years) - k, 0)
    boundary = []
    for j in reversed(range(years)):
        hold = np.exp(-r) * ((1 - prob) * v[:-1] + prob * v[1:])
        g = grid(j)
        boundary.append(next(iter(g[g - k > hold]), np.nan))
        v = np.maximum(g - k, hold)
    rng = np.random.default_rng(seed)
    paths = s * np.exp(
        np.cumsum(rng.normal(carry - sigma**2 / 2, sigma, (years, n)), axis=0)
    )
    value = np.maximum(paths[-1] - k, 0)
    train = np.arange(n) < n // 2
    for j in reversed(range(years - 1)):
        value *= np.exp(-r)
        z = paths[j] / k
        mask = train & (z > 1)
        if mask.sum() > 10:
            cont = np.polyval(np.polyfit(z[mask], value[mask], 2), z)
            value = np.where((z > 1) & (paths[j] - k > cont), paths[j] - k, value)
    value *= np.exp(-r)
    return {
        "immediate": s - k,
        "lattice": v[0],
        "wait": hold[0],
        "LSM": s - k if s - k >= value[train].mean() else value[~train].mean(),
        "year1_boundary": boundary[-2] if years > 1 else np.nan,
    }


names = ["Oil", "Transport", "Refining", "Manufacturing", "Services"]
# rows supply inputs to columns, all industries have gross output 100
io = np.array(
    [
        [3, 2, 25, 3, 1],
        [12, 4, 4, 6, 3],
        [3, 8, 2, 4, 2],
        [6, 5, 5, 10, 7],
        [8, 12, 6, 12, 18],
    ],
    float,
)
va = 100 - io.sum(0)
lab = va * np.array([0.35, 0.55, 0.4, 0.6, 0.8])
cap = va - lab
final = 100 - io.sum(1)
share = np.array([0.5, 0.05, 0.2, 0.3, 0.05])


def sam():
    labels = names + ["L", "K", "HH", "Gov", "ROW"]
    m = np.zeros((10, 10))
    m[:5, :5] = io
    m[5:7, :5] = [lab, cap]
    m[7, 5:7] = [lab.sum(), cap.sum()]
    m[8, 7] = 0.2 * va.sum()
    m[:5, 7] = 0.8 * final
    m[:5, 8] = 0.2 * final
    m[9, :5] = m[:5, 9] = 100 * share
    return pd.DataFrame(m, index=labels, columns=labels)


def economy(shock=0.0, mobile=True, scale=1.0):
    """World price numeraire. Fixed endowments, balanced trade."""
    A = np.array([1, 1 + shock, 1, 1, 1])

    def calc(z, report=False):
        x = np.exp(z)
        p, y, w, r = x[:5], 100 * x[5:10], x[10], x[11:]
        # Armington sigma 2 and CET elasticity 2
        b = 1 / ((1 - share) / p + share / scale)
        t = ((1 - share) * p**3 + share * scale**3) ** (1 / 3)
        h = w ** (lab / va) * r ** (cap / va)
        unit = (b @ io + h * va) / 100 / A
        l = y * h * lab / (100 * A * w)
        c = y * h * cap / (100 * A * r)
        income = (
            w * lab.sum() + r @ cap if not mobile else w * lab.sum() + r[0] * cap.sum()
        )
        cons = income * final / va.sum() / b
        absorption = io @ (y / A) / 100 + cons
        domestic = absorption * (1 - share) * (b / p) ** 2
        exports = y * share * (scale / t) ** 2
        imports = absorption * share * (b / scale) ** 2
        residual = np.r_[
            (unit - t) / scale,
            (domestic - y * (1 - share) * (p / t) ** 2) / 100,
            (l.sum() - lab.sum()) / 100,
            ((c - cap).sum() if mobile else c - cap) / 100,
        ]
        if not report:
            return residual
        index = np.prod(b ** (final / va.sum()))
        ev = 0.8 * (income / index - va.sum())
        return pd.DataFrame(
            {
                "output": y,
                "exports": exports,
                "imports": imports,
                "rental": np.broadcast_to(r / scale, 5),
            },
            index=names,
        ), {
            "EV": ev,
            "CV": ev * index / scale,
            "wage": w / index,
            "tax": 0.2 * income / scale,
            "real_GDP": (cons + exports - imports).sum(),
            "external": (exports - imports).sum(),
            "error": abs(residual).max(),
        }

    sol = least_squares(calc, np.zeros(12 if mobile else 16), gtol=1e-12)
    df, m = calc(sol.x, True)
    if not sol.success or m["error"] > 1e-7 or abs(m["external"]) > 1e-5:
        raise RuntimeError("Equilibrium failed")
    return df, m


def staged(
    a: dict,
    sigma: float = 0.2,
    steps: int = 52,
    years: int = 5,
    first_share: float = 0.5,
    first_cost: float = 0.45,
    second_cost: float = 0.65,
    haircut: float = 0.0,
) -> dict:
    """Annual Bermudan rights on an operating PV proxy. Stage two starts no earlier than the next exercise date."""
    s = (dcf(a).pv.sum() + a["cost"]) * (1 - haircut)
    if (
        s <= 0
        or not 0 < first_share < 1
        or min(steps, years) < 1
        or min(first_cost, second_cost, sigma) <= 0
        or not 0 <= haircut < 1
    ):
        raise ValueError("Invalid stage assumptions")
    k = a["cost"]
    u = np.exp(sigma / np.sqrt(steps))
    p = (np.exp(0.02 / steps) - 1 / u) / (u - 1 / u)
    if not 0 < p < 1:
        raise ValueError("Invalid transition")
    discount = np.exp(-0.03 / steps)

    def back(v):
        return discount * ((1 - p) * v[:-1] + p * v[1:])

    for j in range(years * steps, -1, -1):
        price = s * u ** (2 * np.arange(j + 1) - j)
        if j == years * steps:
            full = remaining = flex = np.zeros_like(price)
        else:
            full, remaining, flex = map(back, (full, remaining, flex))
        if j % steps == 0:
            stage = first_share * price - first_cost * k + remaining
            exercise = price - k
            if j == 0:
                wait = float(flex[0])
                action = ["wait", "full", "stage one"][
                    np.argmax([wait, exercise[0], stage[0]])
                ]
            full = np.maximum(full, exercise)
            flex = np.maximum.reduce([flex, exercise, stage])
            remaining = np.maximum(
                remaining, (1 - first_share) * price - second_cost * k
            )
    return {
        "full_only": full.item(),
        "flexible": flex.item(),
        "stage_premium": (flex - full).item(),
        "wait": wait,
        "stage_now": stage.item(),
        "full_now": exercise.item(),
        "action": action,
    }


def stage_grid(a: dict):
    """Keep annual exercise dates fixed when refining transitions."""
    return pd.DataFrame(
        [
            dict(steps=n, haircut=h, **staged(a, steps=n, haircut=h))
            for h in [0.0, 0.1, 0.2]
            for n in [1, 4, 12, 52, 104]
        ]
    )
