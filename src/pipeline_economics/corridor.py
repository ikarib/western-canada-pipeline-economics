"""Westridge export transformation and the market for scarce shipping rights."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

cfg = yaml.safe_load(Path("configs/corridor.yaml").read_text())
base_flow = cfg["accepted"]
increment = cfg["potential_dock"] - cfg["legacy_dock"]


@dataclass(frozen=True)
class Corridor:
    capacity: float = base_flow
    premium: float = cfg["premium"]
    barrel: float = cfg["barrel"]
    elasticity: float = cfg["elasticity"]
    foreign: float = cfg["foreign"]
    resource: float = cfg["resource"]

    def __post_init__(self):
        if not (
            self.capacity > 0
            and 0 <= self.premium < self.barrel
            and self.elasticity > 0
            and 0 <= self.foreign <= 1
            and 0 <= self.resource < 1
        ):
            raise ValueError("Invalid export corridor")

    @property
    def initial_rent(self):
        return self.premium * base_flow * 0.365

    def route(self, net_exports: float, log_ratio: float):
        """CET dual and conditional physical volumes per unit of the export bundle."""
        share = base_flow * 0.365 * (self.barrel - self.premium) / net_exports
        if not 0 < share < 1:
            raise ValueError("Export share")
        ratio = np.exp(log_ratio)
        power = 1 + self.elasticity
        index = (1 - share + share * ratio**power) ** (1 / power)
        flow = base_flow * (ratio / index) ** self.elasticity
        other = net_exports * (1 - share) * index ** (-self.elasticity)
        wedge = self.barrel - (self.barrel - self.premium) * ratio
        return index, flow, other, wedge


def accounts(b: pd.DataFrame, c: Corridor) -> pd.DataFrame:
    """Disaggregate benchmark receipts and split extraction capital, retaining SAM balance."""
    from .cge import sam

    s = sam(b)
    names = [*s.index, "Resource", "Rights"]
    s = s.reindex(index=names, columns=names, fill_value=0.0)
    rent = c.initial_rent
    res = (s.loc["Capital", "Extraction"] - rent) * c.resource
    s.loc["Capital", "Extraction"] -= res + rent
    s.loc["Household", "Capital"] -= res + rent
    s.loc["Resource", "Extraction"] = s.loc["Household", "Resource"] = res
    s.loc["Extraction", "Foreign"] -= rent
    s.loc["Rights", "Foreign"] = rent
    s.loc["Household", "Rights"] = rent * (1 - c.foreign)
    s.loc["Foreign", "Rights"] = rent * c.foreign
    s.loc["Saving", "Foreign"] += rent * c.foreign
    s.loc["Saving", "Household"] -= rent * c.foreign
    if abs(s.sum() - s.sum(axis=1)).max() > 1e-5:
        raise ValueError("Corridor SAM")
    return s


def compare(c: Corridor, **options):
    """Hold the benchmark assumptions fixed when varying capacity."""
    from dataclasses import replace

    from .cge import benchmark, solve

    b = benchmark()
    before, _ = solve(b, corridor=replace(c, capacity=base_flow), **options)
    after, m = solve(b, corridor=c, **options)
    after["export_change"] = after.exports - before.exports
    return after, m


def export(out: Path):
    from .cge import benchmark

    accounts(benchmark(), Corridor()).to_csv(out / "corridor_sam.csv")
    rows = []
    for mobile in [False, True]:
        for case, kwargs in [
            ("reference", {}),
            ("foreign half", {"foreign": 0.5}),
            ("lower substitution", {"elasticity": 10}),
            ("higher substitution", {"elasticity": 40}),
            ("half premium", {"premium": cfg["premium"] / 2}),
        ]:
            for add in [0, 10, 30, 60, 100, 200, increment]:
                c = Corridor(capacity=base_flow + add, **kwargs)
                sector, m = compare(c, mobile=mobile)
                if add == increment and case == "reference":
                    sector.to_csv(
                        out
                        / ("corridor_mobile.csv" if mobile else "corridor_specific.csv")
                    )
                rows.append(dict(case=case, mobile=mobile, added=add, **m))
    result = pd.DataFrame(rows)
    result.to_csv(out / "corridor.csv", index=False)
    return result


def audit(out: Path, refresh=False):
    from .audit import check_exhibit

    check_exhibit(
        "bids",
        cfg["url"],
        cfg["sha256"],
        {
            39: [f"{cfg['premium']:.2f}"],
            42: [f"{cfg[k] * 1000:,.0f}" for k in ["accepted", "bid"]],
        },
        out,
        refresh,
    )
