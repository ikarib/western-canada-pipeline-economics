import pytest

from pipeline_economics.data import factor
from pipeline_economics.history import contracts, draws, source, tariffs, valuation


def test_disclosures():
    assert draws().loc[:2023].sum() == pytest.approx(27200)
    assert draws().loc[2025] == 214
    assert contracts(0.8, 0.025).sum() == pytest.approx(57317)
    assert contracts(0.3, 0.02).loc[2031:].sum() == pytest.approx(43811)
    assert tariffs().loc["firm20_large", "CAD_per_bbl"] == pytest.approx(
        68.1729 / factor
    )
    for year, record in source["actual"].items():
        assert valuation()[0].loc[year, "EBITDA"] == record["EBITDA"]


def test_value_boundary():
    z, r = valuation()
    assert z.loc[:2025, "PV2025"].eq(0).all()
    assert valuation(early_shift=-1)[1]["forward_2025"] == r["forward_2025"]
    assert valuation(rate=r["IRR"])[1]["retrospective_2018"] == pytest.approx(
        0, abs=0.0001
    )
    assert valuation(renewal=0)[1]["forward_2025"] < r["forward_2025"]
    higher = valuation(committed=0.9)[0]
    assert higher.loc[2027, "fees"] < z.loc[2027, "fees"]
    assert higher.loc[2027, "additional_firm"] > 0
