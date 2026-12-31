"""Monthly observations. Preserve source bytes and per-file provenance."""

import calendar
import hashlib
import json
import re
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pymupdf
import requests

raw = Path("data/raw")
cut = pd.Timestamp("2024-05-01")
factor = 6.28981077
sources = json.loads(Path("data/metadata/sources.json").read_text())


def download(refresh=False):
    raw.mkdir(parents=True, exist_ok=True)

    def fetch(pair):
        key, url = pair
        path = raw / key
        if path.exists() and not refresh:
            return
        try:
            r = requests.get(url, timeout=45)
            r.raise_for_status()
            if b"<html" in r.content[:500].lower():
                raise ValueError("HTML response")
            meta = {
                "url": url,
                "retrieved": datetime.now(UTC).isoformat(),
                "modified": r.headers.get("Last-Modified"),
                "sha256": hashlib.sha256(r.content).hexdigest(),
            }
            path.write_bytes(r.content)
            path.with_suffix(".json.meta").write_text(json.dumps(meta, indent=2))
        except (requests.RequestException, ValueError, OSError) as e:
            print("Unavailable", key, e)

    with ThreadPoolExecutor(5) as pool:
        list(pool.map(fetch, sources.items()))
        if (raw / "bvm").exists():
            links = [
                r["url"]
                for r in json.loads((raw / "bvm").read_bytes())["result"]["resources"]
            ]
            list(
                pool.map(
                    fetch,
                    [
                        (u.split("/")[-1], u)
                        for u in links
                        if u.endswith(".pdf")
                        and u.startswith("https://open.alberta.ca/")
                    ],
                )
            )


def prices():
    values = {}
    if (raw / "oil").exists():
        a = pd.read_csv(raw / "oil")
        for row in a[(a.Type == "WCS") & (a.Unit == "$US/bbl")].itertuples():
            values[pd.to_datetime(row.When, format="%m/%d/%Y")] = float(row.Alberta)
    for file in raw.glob("*.pdf"):
        with pymupdf.open(file) as doc:
            s = doc[0].get_text()
        if "Page 1" not in s or "Settlement" not in s:
            continue
        year = re.search(r"(?m)^(\d{4})\s*$", s)
        if not year:
            continue
        for mon, fx, p in re.findall(
            r"(?m)^([A-Z][a-z]{2})\s+(\d\.\d{4,6})\s+(-?\d+\.\d{2})\b", s
        ):
            date = pd.Timestamp(int(year[1]), list(calendar.month_abbr).index(mon), 1)
            if date in values and abs(values[date] - float(p)) > 0.02:
                print("BVM overrides", date, values[date], p)
            values[date] = float(p)
    manual = Path("data/manual/wcs.csv")
    if manual.exists():
        values.update(
            pd.read_csv(manual, index_col=0, parse_dates=True).wcs.dropna().to_dict()
        )
    return pd.Series(values, name="WCS", dtype=float)


def build():
    items = [prices()]
    for key in ["wti", "brent"]:
        if (raw / key).exists():
            items.append(
                pd.read_csv(raw / key, index_col=0, parse_dates=True)
                .iloc[:, 0]
                .rename(key.upper())
            )
    if (raw / "fx").exists():
        obs = json.loads((raw / "fx").read_bytes())["observations"]
        items.append(
            pd.Series(
                {
                    pd.Timestamp(i["d"]): float(i["FXUSDCAD"]["v"])
                    for i in obs
                    if "FXUSDCAD" in i
                },
                name="CAD_USD",
            )
            .resample("MS")
            .mean()
        )
    if (raw / "tm").exists():
        t = pd.read_csv(raw / "tm", parse_dates=["Date"])
        g = t.groupby("Date")
        items.extend(
            [
                g["Throughput (1000 m3/d)"].sum(min_count=1).mul(factor).rename("Flow"),
                g["Available Capacity (1000 m3/d)"]
                .max()
                .mul(factor)
                .rename("Capacity"),
            ]
        )
    for key in ["trade", "total"]:
        if (raw / key).exists():
            t = pd.read_csv(raw / key, na_values=["Confidential"])
            t["date"] = pd.to_datetime(t.Period, format="%m/%d/%Y")
            z = (
                t.pivot(index="date", columns=t.columns[3], values=t.columns[5]).astype(
                    float
                )
                / 1000
            )
            items.append(
                z.drop(columns="Total") if key == "trade" else z[["Total", "Heavy"]]
            )
    if (raw / "rail").exists():
        rail = pd.read_csv(raw / "rail", encoding="latin1", thousands=",")
        if "bbl per day" not in rail.columns[-1]:
            raise ValueError("Rail units changed")
        rail.index = pd.to_datetime(
            rail.Year.astype(str) + rail.Month.str.strip(), format="%Y%B"
        )
        items.append(rail.iloc[:, -1].astype(float).div(1000).rename("Rail_exports"))
    if (raw / "production").exists():
        with zipfile.ZipFile(raw / "production") as archive:
            panel = pd.read_csv(archive.open("25100063.csv"), low_memory=False)
        p = panel[
            (panel.GEO == "Canada")
            & (panel["Supply and disposition"] == "Crude oil production")
            & (panel.UOM == "Barrels")
        ].copy()
        if p.empty or not p.SCALAR_FACTOR.eq("units").all():
            raise ValueError("Production basis changed")
        p.index = pd.to_datetime(p.REF_DATE, format="%Y-%m")
        items.append((p.VALUE / p.index.days_in_month / 1000).rename("Production"))
    x = pd.concat(items, axis=1).sort_index().loc["2010":].asfreq("MS")
    x = x[x.index < pd.Timestamp.today().to_period("M").start_time]
    return derive(x)


def derive(x):
    for k in [
        "WTI",
        "WCS",
        "BRENT",
        "Flow",
        "Capacity",
        "Total",
        "Other",
        "Heavy",
        "CAD_USD",
    ]:
        if k not in x:
            x[k] = np.nan
    x["Discount"] = x.WTI - x.WCS
    x["Brent_basis"] = x.BRENT - x.WCS
    x["Utilization"] = 100 * x.Flow / x.Capacity.where(x.Capacity > 0)
    x["Spare"] = x.Capacity - x.Flow
    s = x.Other / x.Total
    x["Other_pct"] = 100 * s
    x["HHI2"] = s**2 + (1 - s) ** 2
    x["Mean12"] = x.Discount.rolling(12).mean()
    x["SD12"] = x.Discount.rolling(12).std()
    x["Correlation12"] = x.WCS.rolling(12).corr(x.WTI)
    return x.rename_axis("Month")


def validate(x):
    if not x.index.equals(pd.date_range(x.index.min(), x.index.max(), freq="MS")):
        raise ValueError("Monthly grid")
    if (x[["Flow", "Capacity", "Total", "Other", "CAD_USD"]] < 0).any().any() or (
        x.Other > x.Total
    ).any():
        raise ValueError("Invalid volumes or FX")
    if not np.allclose(x.Discount, x.WTI - x.WCS, equal_nan=True):
        raise ValueError("Basis convention")
    if not x[["Flow", "Discount", "Total"]].count().any():
        raise ValueError("No usable series")
    return x.agg(["count", "min", "max"]).T.assign(
        last=x.apply(lambda c: c.last_valid_index())
    )


def statistics(x: pd.DataFrame) -> pd.DataFrame:
    """Use the same descriptive windows in the CLI and dashboard."""
    return (
        x.groupby(np.where(x.index >= cut, "post", "pre"))
        .describe(percentiles=[0.05, 0.25, 0.5, 0.75, 0.95])
        .T
    )


def demo():
    rng = np.random.default_rng(17)
    x = pd.DataFrame(index=pd.date_range("2010-01", "2025-12", freq="MS"))
    x["WTI"] = 70 + rng.normal(0, 7, len(x))
    x["WCS"] = x.WTI - rng.normal(15, 3, len(x))
    x["Capacity"] = np.where(x.index >= cut, 890, 300)
    x["Flow"] = x.Capacity * rng.uniform(0.7, 0.99, len(x))
    x["Total"] = 3500
    x["Other"] = rng.uniform(80, 300, len(x))
    x["Heavy"] = 2600
    x["BRENT"] = x.WTI + rng.normal(4, 1, len(x))
    return derive(x)
