"""Replay checks against original PDF pages without redistributing source files."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import pymupdf
import requests

urls = json.loads(Path("data/metadata/tmx_documents.json").read_text())
checks = {
    "m20": {
        3: ["$6.1 billion", "$12.6 billion", "$1.5 billion"],
        9: ["3,312,009", "1,249,307"],
    },
    "m22": {10: ["8,496,647", "5,006,140"], 16: ["80 per cent"]},
    "m23": {3: ["$27.2", "$4.4 billion"], 5: ["189,203"], 10: ["8,272,607", "108,513"]},
    "m25": {
        5: ["761,000", "32,000"],
        6: ["335", "263", "995", "607"],
        7: ["2,310", "1,346"],
        10: ["336", "1,379", "785", "(122)", "214", "(117)", "(106)"],
    },
    "f25": {
        14: ["take or pay", "15-", "20-"],
        19: ["2,584", "1,514", "318", "321", "(17)", "3,004", "1,882"],
        20: ["2,606", "2,623", "2,696", "2,756", "2,825", "43,811", "57,317"],
        23: ["24.8%", "$4.2 billion"],
    },
    "m26": {5: ["2.5%"], 10: ["775,000", "800,000", "$170", "$300"]},
    "t123": {
        1: ["May 1, 2026"],
        **{
            j: [v, "5.1274"]
            for j, v in enumerate(
                ["83.3033", "75.7303", "70.0505", "68.1573", "63.0455"], 2
            )
        },
    },
}


def audit(out: Path, refresh=False):
    out.mkdir(exist_ok=True, parents=True)
    expected = pd.read_csv("data/metadata/financial_vintage.csv", index_col="key")
    rows = []
    for key, url in urls.items():
        file = Path("data/raw") / (key + ".bin")
        file.parent.mkdir(exist_ok=True, parents=True)
        if not file.exists() or refresh:
            response = requests.get(url, timeout=75)
            response.raise_for_status()
            if not response.content.startswith(b"%PDF"):
                raise ValueError(url)
            data = response.content
        else:
            data = file.read_bytes()
        with pymupdf.open(stream=data, filetype="pdf") as pdf:
            for page, anchors in checks[key].items():
                text = " ".join(pdf[page - 1].get_text(sort=True).split())
                missing = [v for v in anchors if v not in text]
                if missing:
                    raise ValueError((key, page, missing))
        if hashlib.sha256(data).hexdigest() != expected.loc[key, "sha256"]:
            raise ValueError(
                f"Source changed for {key}. Review revision before updating financial_vintage.csv."
            )
        if refresh or not file.exists():
            file.write_bytes(data)
        rows.append(
            {
                "key": key,
                "url": url,
                "retrieved": datetime.fromtimestamp(
                    file.stat().st_mtime, UTC
                ).isoformat(),
                "sha256": hashlib.sha256(data).hexdigest(),
                "pages": ",".join(map(str, checks[key])),
            }
        )
    pd.DataFrame(rows).to_csv(out / "financial_sources.csv", index=False)


def check_exhibit(key, url, sha, pages, out, refresh=False):
    """Check the exact PDF and anchors before refreshing the local cache."""
    p = Path("data/raw") / (key + ".bin")
    p.parent.mkdir(exist_ok=True, parents=True)
    if refresh or not p.exists():
        response = requests.get(url, timeout=90)
        response.raise_for_status()
        raw = response.content
    else:
        raw = p.read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError(f"Review changed exhibit {key}")
    with pymupdf.open(stream=raw, filetype="pdf") as pdf:
        for page, items in pages.items():
            text = " ".join(pdf[page - 1].get_text().split())
            for item in items:
                if item not in text:
                    raise ValueError((page, item))
    if refresh or not p.exists():
        p.write_bytes(raw)
    pd.DataFrame(
        [
            {
                "source": url,
                "sha256": sha,
                "retrieved": datetime.fromtimestamp(p.stat().st_mtime, UTC).isoformat(),
                "pages": ",".join(map(str, pages)),
            }
        ]
    ).to_csv(out / f"{key}_source.csv", index=False)
