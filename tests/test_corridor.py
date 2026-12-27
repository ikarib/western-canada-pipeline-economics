import numpy as np
import pytest

from pipeline_economics.cge import benchmark, solve
from pipeline_economics.corridor import Corridor, accounts, base_flow


@pytest.mark.parametrize("mobile", [True, False])
def test_rights(mobile):
    b = benchmark()
    c = Corridor(foreign=0.4)
    s = accounts(b, c)
    assert np.allclose(s.sum(), s.sum(axis=1), rtol=0, atol=1e-6)
    t, m = solve(b, corridor=c, mobile=mobile)
    assert np.allclose(t.exports, b.Exports)
    assert np.allclose(t.consumption, b.Household)
    assert m["EV"] == pytest.approx(0, abs=1e-6)
    assert m["flow"] == pytest.approx(base_flow)
    assert m["shadow"] == pytest.approx(5.51)
    assert m["rent"] == pytest.approx(base_flow * 0.365 * 5.51)
    for extra in [10, 30, 200, 551]:
        scenario = Corridor(capacity=base_flow + extra, foreign=0.4)
        t, n = solve(b, corridor=scenario, mobile=mobile)
        assert abs(n["slack"] * n["shadow"]) < 1e-7
        assert n["shadow"] >= 0 and n["slack"] >= -1e-7
        assert n["rent"] == pytest.approx(n["domestic_rent"] + n["foreign_rent"])
        assert abs(n["external_error"]) < 1e-6
        assert n["EV"] == pytest.approx(
            solve(b, corridor=scenario, scale=2, mobile=mobile)[1]["EV"]
        )
        assert t.exports.iloc[0] == pytest.approx(
            n["other_exports"] + n["flow"] * 0.365 * c.barrel
        )
        if extra == 200:
            assert n["shadow"] == 0
            slack = n["EV"]
        if extra == 551:
            assert n["EV"] == pytest.approx(slack)


def test_zero_wedge():
    m = solve(benchmark(), corridor=Corridor(premium=0, capacity=200))[1]
    assert m["EV"] == pytest.approx(0, abs=1e-6)
    assert m["rent"] == 0
