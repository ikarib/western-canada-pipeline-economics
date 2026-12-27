import pytest

from pipeline_economics.data import build, raw, validate


@pytest.mark.skipif(not (raw / "tm").exists(), reason="No public data cache")
def test_snapshot():
    x = build()
    validate(x)
    assert x.loc["2024-05-01", "WCS"] == pytest.approx(65.59)
    assert 400 < x.loc["2024-05-01", "Flow"] < 430
    assert x.loc["2010":"2025", "Discount"].count() == 192
    if "Rail_exports" in x:
        assert x.loc["2025-12-01", "Rail_exports"] > 0
    if "Production" in x:
        assert 3000 < x.loc["2024-05-01", "Production"] < 6000
