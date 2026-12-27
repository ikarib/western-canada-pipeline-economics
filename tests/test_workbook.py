import numpy as np
import pytest
from openpyxl import load_workbook

from pipeline_economics.finance import dcf, metrics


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
