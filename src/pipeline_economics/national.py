"""Statistics Canada supply-use aggregation at basic prices. All values in CAD millions."""

import hashlib
import json
import re
from datetime import UTC, datetime
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import requests

URL = "https://www150.statcan.gc.ca/n1/tbl/csv/36100478-eng.zip"
RAW = Path("data/raw/36100478.zip")
CACHE = Path("data/processed/Canada2023.csv")
NAMES = ["Extraction", "Pipelines", "Refineries", "Manufacturing", "Rest"]
FINAL = ["Household", "Government", "Investment", "Exports"]


def extract(refresh: bool = False) -> Path:
    """Stream one national year. Avoid loading the 4 GB long-form file in memory."""
    if CACHE.exists() and not refresh:
        return CACHE
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    RAW.parent.mkdir(parents=True, exist_ok=True)
    if not RAW.exists() or refresh:
        tmp = RAW.with_suffix(".part")
        with requests.get(URL, timeout=150, stream=True) as r, tmp.open("wb") as dest:
            r.raise_for_status()
            for chunk in r.iter_content(2**20):
                dest.write(chunk)
        with ZipFile(tmp) as z:
            z.getinfo("36100478.csv")
        tmp.replace(RAW)
    with RAW.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    vintage = json.loads(Path("data/metadata/sut_vintage.json").read_text())
    tmp = CACHE.with_suffix(".part")
    with ZipFile(RAW) as z, z.open("36100478.csv") as f, tmp.open("wb") as dest:
        dest.write(f.readline())
        for row in f:
            if row.startswith(b'"2023","Canada",'):
                dest.write(row)
    if tmp.stat().st_size < 1000:
        raise ValueError("National extract missing")
    tmp.replace(CACHE)
    RAW.with_suffix(".json").write_text(
        json.dumps(
            {
                "url": URL,
                "sha256": digest,
                "retrieved": datetime.fromtimestamp(
                    RAW.stat().st_mtime, UTC
                ).isoformat(),
                "release": vintage["release"] if vintage["sha256"] == digest else None,
            },
            indent=2,
        )
    )
    return CACHE


def classify(label: str) -> str:
    code = label.split("[")[-1].rstrip("]")
    if code.startswith("BS211"):
        return NAMES[0]
    if code == "BS486A00":
        return NAMES[1]
    if code == "BS324110":
        return NAMES[2]
    if code.startswith(("BS31", "BS32", "BS33")):
        return NAMES[3]
    if code.startswith(("BS", "NP", "GS")):
        return NAMES[4]
    if code.startswith(("PE", "CEN")):
        return FINAL[0]
    if code.startswith("CEG"):
        return FINAL[1]
    if code.startswith(("ME", "CO", "IP", "INV")):
        return FINAL[2]
    if code.startswith(("INTEX", "INTRX")):
        return FINAL[3]
    raise ValueError(label)


def aggregate(path: Path) -> pd.DataFrame:
    """Use domestic make shares to bridge products to industries, retaining net imports by commodity group."""
    raw = pd.read_csv(path, low_memory=False)
    x = raw[
        (raw.Valuation == "Basic price")
        & (raw.REF_DATE == 2023)
        & (raw.GEO == "Canada")
    ]
    if (
        x.empty
        or x.VALUE.isna().any()
        or not x.SCALAR_FACTOR.eq("thousands").all()
        or not x.UOM.eq("Dollars").all()
    ):
        raise ValueError("Coverage or units changed")

    def matrix(kind):
        return (
            x[x["Supply and use"] == kind]
            .pivot(index="Product", columns="Industry", values="VALUE")
            .fillna(0)
            / 1000
        )

    s, u = matrix("Supply"), matrix("Use")
    products = s.index[s.index.str.contains(r"\[") & ~s.index.str.contains("PRM")]
    sectors = s.columns[s.columns.str.contains(r"\[(?:BS|NP|GS)")]
    users = u.columns[u.columns.str.contains(r"\[")]

    def grouped(df):
        return df.T.groupby(classify).sum().T

    make = grouped(s.loc[products, sectors])[NAMES]
    bridge = make.div(make.sum(axis=1).replace(0, np.nan), axis=0).fillna(0)
    for name in bridge.index[bridge.sum(axis=1) == 0]:
        if not re.search(r"MPG331405|MPS4A000[23]", name):
            raise ValueError(name)
        bridge.loc[name, "Rest"] = 1
    use = grouped(u.reindex(index=products, columns=users, fill_value=0))[NAMES + FINAL]
    if not np.allclose(
        use.sum(axis=1),
        s.loc[products, "Total supply at basic prices"],
        rtol=0,
        atol=0.02,
    ):
        raise ValueError(
            (use.sum(axis=1) - s.loc[products, "Total supply at basic prices"])
            .abs()
            .nlargest(8)
        )
    result = bridge.T @ use
    result["Imports"] = bridge.T @ s.loc[products, "International imports [INTIM000]"]
    result["Output"] = make.sum()
    factors = grouped(u.loc[u.index.str.contains("PRM"), sectors])[NAMES]
    for label, codes in [("Labour", "56"), ("Capital", "78"), ("Indirect", "1234")]:
        result[label] = factors.loc[factors.index.str.contains(f"PRM[{codes}]")].sum()
    discrepancy = (
        result.Output
        - result[NAMES].sum()
        - result[["Labour", "Capital", "Indirect"]].sum(axis=1)
    )
    if discrepancy.abs().max() > 0.1:
        raise ValueError(discrepancy)
    result["Rounding"] = discrepancy
    result["Indirect"] += discrepancy
    balance = result.Output + result.Imports - result[NAMES + FINAL].sum(axis=1)
    if balance.abs().max() > 0.1:
        raise ValueError(balance)
    result["Investment"] += balance
    result["Use_rounding"] = balance
    return result
