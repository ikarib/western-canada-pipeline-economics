import numpy as np
import pytest

from pipeline_economics.cge import benchmark, sam, solve
from pipeline_economics.national import NAMES


@pytest.mark.parametrize("mobile", [False, True])
def test_national(mobile):
    b = benchmark()
    s = sam(b)
    assert np.allclose(s.sum(), s.sum(axis=1), rtol=0, atol=0.00001)
    assert b.Output.sum() == pytest.approx(5227611.615)
    assert b.Output.sum() - b[NAMES].sum().sum() == pytest.approx(2794068.803)
    for sigma in [0.6, 1, 1.4]:
        x, m = solve(b, mobile=mobile, sigma=sigma)
        for label in ("Output", "Exports", "Imports", "Capital", "Labour"):
            assert np.allclose(x[label.lower()], b[label])
        assert abs(m["EV"]) < 1e-6
        t, g = solve(b, 0.02, mobile, sigma=sigma)
        u, h = solve(b, 0.02, mobile, sigma=sigma, scale=2)
        assert np.allclose(t, u) and abs(g["EV"] - h["EV"]) < 1e-5
        assert abs(g["external_error"]) < 1e-5
        assert g["EV"] > 0


def test_unbalanced():
    b = benchmark()
    b.loc["Extraction", "Exports"] += 1
    with pytest.raises(ValueError):
        sam(b)
