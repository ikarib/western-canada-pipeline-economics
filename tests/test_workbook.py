import numpy as np
import pytest
from openpyxl import load_workbook

from pipeline_economics.finance import dcf, metrics
from pipeline_economics.history import valuation


def test_workbook():
    w = load_workbook("reports/valuation.xlsx", data_only=True)
    fields = [
        "capacity",
        "cost",
        "opex",
        "maintenance",
        "toll",
        "utilization",
        "committed",
        "rate",
        "tax",
        "life",
        "delay",
        "retirement",
    ]
    a = {key: w["Assumptions"][f"C{j}"].value for j, key in enumerate(fields, 6)}
    m = metrics(a)
    assert w["Dashboard"]["C6"].value == pytest.approx(m["NPV"])
    assert w["Dashboard"]["C7"].value == pytest.approx(m["IRR"])
    assert np.allclose(
        [w["Forecast"][f"O{i + 21}"].value for i in range(28)], dcf(a).cash
    )


def test_tmx_workbook():
    w = load_workbook("reports/valuation.xlsx", data_only=True)
    flows, metrics = valuation()
    assert [w["TMX"][f"B{i}"].value for i in range(11, 57)] == flows.index.tolist()
    for col, name in zip("QRS", ["cash", "PV2018", "PV2025"], strict=True):
        assert [w["TMX"][f"{col}{i}"].value for i in range(11, 57)] == pytest.approx(
            flows[name].to_numpy()
        )
    for i, name in enumerate(["retrospective_2018", "forward_2025", "IRR"], 26):
        assert w["Dashboard"][f"C{i}"].value == pytest.approx(metrics[name])
