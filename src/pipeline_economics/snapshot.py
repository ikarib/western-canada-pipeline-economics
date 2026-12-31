"""Build the small historical release from hash-checked public-source cache entries."""

import argparse
import hashlib
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from .analysis import intervention
from .data import build, raw, sources, validate
from .forecast import forecast

DEST = Path("data/dashboard")
FIELDS = [
    "WCS",
    "WTI",
    "BRENT",
    "Flow",
    "Capacity",
    "Total",
    "Other",
    "Heavy",
    "Rail_exports",
    "Production",
] + ["PADD I", "PADD II", "PADD III", "PADD IV", "PADD V"]


def provenance() -> list[dict]:
    """Reject manual overrides, unlisted reports and changed source bytes."""
    if Path("data/manual/wcs.csv").exists():
        raise ValueError(
            "Build a public snapshot in a checkout without manual WCS data"
        )
    resources = json.loads((raw / "bvm").read_bytes())["result"]
    if resources["license_id"] != "OGLA":
        raise ValueError("Review Alberta licence")
    urls = {
        r["url"]
        for r in resources["resources"]
        if r["url"].endswith(".pdf") and r["url"].startswith("https://open.alberta.ca/")
    }
    files = {
        raw / k: sources[k]
        for k in (
            "wti",
            "brent",
            "tm",
            "rail",
            "trade",
            "total",
            "production",
            "bvm",
            "oil",
        )
    }
    files.update({raw / url.split("/")[-1]: url for url in sorted(urls)})
    if set(raw.glob("*.pdf")) - files.keys():
        raise ValueError("Unlisted price report")
    records = []
    for path, url in files.items():
        meta = json.loads(path.with_suffix(".json.meta").read_bytes())
        with path.open("rb") as handle:
            digest = hashlib.file_digest(handle, "sha256").hexdigest()
        if meta["url"] != url or meta["sha256"] != digest:
            raise ValueError(f"Source mismatch for {path.name}")
        records.append({"url": url, "sha256": digest, "retrieved": meta["retrieved"]})
    return records


def publish_files(ml: bool = False):
    """Write reviewed inputs and derived dashboard tables locally. No remote operations."""
    records = provenance()
    x = build()
    validate(x)
    if x[FIELDS].count().min() == 0 or x.Discount.isna().any():
        raise ValueError(
            "Incomplete release. Check coverage before replacing the snapshot."
        )
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        x[FIELDS].to_csv(folder / "monthly.csv")
        estimates, conditional = intervention(x)
        estimates.to_csv(folder / "intervention.csv", index=False)
        conditional.to_csv(folder / "conditional.csv")
        forecast(x, folder, ml)
        files = ["monthly.csv", "intervention.csv", "conditional.csv", "scores.csv"]
        for name in files:
            path = folder / name
            path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n"))
        hashes = {
            name: hashlib.sha256((folder / name).read_bytes()).hexdigest()
            for name in files
        }
        manifest = {
            "retrieved": max(r["retrieved"] for r in records),
            "ml": ml,
            "files": hashes,
            "sources": records,
        }
        DEST.mkdir(parents=True, exist_ok=True)
        for name in files:
            shutil.copyfile(folder / name, DEST / name)
        (DEST / "manifest.json").write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf8"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ml", action="store_true")
    publish_files(parser.parse_args().ml)
