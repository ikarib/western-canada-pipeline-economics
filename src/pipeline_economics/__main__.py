"""Reproduce from the repository root."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .data import build, cut, derive, download, raw, validate


def demo():
    rng = np.random.default_rng(17)
    x = pd.DataFrame(index=pd.date_range("2010-01", "2025-12", freq="MS"))
    x["WTI"] = 70 + rng.normal(0, 7, len(x))
    x["BRENT"] = x.WTI + 4
    x["WCS"] = x.WTI - rng.normal(15, 3, len(x))
    x["Capacity"] = np.where(x.index >= cut, 890, 300)
    x["Flow"] = x.Capacity * rng.uniform(0.7, 0.99, len(x))
    x["Total"] = 3500
    x["Other"] = rng.uniform(80, 300, len(x))
    x["Heavy"] = 2600
    return derive(x)


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "action", choices=["download", "validate", "run-all", "historical", "calibrate"]
    )
    p.add_argument("--refresh", action="store_true")
    p.add_argument("--demo", action="store_true")
    p.add_argument("--ml", action="store_true")
    p.add_argument(
        "--audit", action="store_true", help="Fetch and verify the TMC source PDFs"
    )
    a = p.parse_args()
    from .cge import export as national
    from .history import export_history

    if a.action == "historical":
        from .audit import audit

        dest = Path("outputs")
        dest.mkdir(exist_ok=True)
        if a.audit or a.refresh:
            audit(dest, a.refresh)
        print(export_history(dest))
        return
    if a.action == "calibrate":
        print(national(Path("outputs"), a.refresh, rebuild=True))
        return
    if a.action == "download":
        download(a.refresh)
        return
    if not a.demo and not raw.exists():
        p.error("Run download first or use --demo")
    x = demo() if a.demo else build()
    check = validate(x)
    print(check)
    if a.action == "validate":
        return
    out = Path("data/synthetic" if a.demo else "outputs")
    out.mkdir(parents=True, exist_ok=True)
    x.to_csv(out / "monthly.csv")
    check.to_csv(out / "coverage.csv")
    x.groupby(np.where(x.index >= cut, "post", "pre")).describe(
        percentiles=[0.05, 0.25, 0.5, 0.75, 0.95]
    ).T.to_csv(out / "statistics.csv")
    x.groupby(x.index.month).mean().to_csv(out / "seasonal.csv")
    x.loc[x.Utilization > 100].to_csv(out / "review.csv")
    print(x.loc["2022-05":"2026-04"].groupby(lambda d: d >= cut).mean().T)
    from .analysis import run

    run(x, out)
    from .finance import export

    export(out)
    from .advanced import economy, option, sam
    from .finance import base

    if a.demo:
        sam().to_csv(out / "illustrative_sam.csv")
        economy(0.02)[0].to_csv(out / "cge.csv")
    pd.Series(option(base)).to_csv(out / "option.csv")
    from .forecast import forecast

    forecast(x, out, a.ml)
    if not a.demo:
        export_history(out)
        national(out)


if __name__ == "__main__":
    main()
