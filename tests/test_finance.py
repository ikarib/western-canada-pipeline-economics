import pytest

from pipeline_economics.finance import base, dcf, metrics, risk


def test_finance():
    m = metrics(base)
    for k, v in [("rate", m["IRR"]), ("toll", m["toll"])]:
        assert dcf(dict(base, **{k: v})).pv.sum() == pytest.approx(0, abs=1e-6)
    assert risk(base, 50).equals(risk(base, 50))
