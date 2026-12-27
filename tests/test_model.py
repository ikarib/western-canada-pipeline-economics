import numpy as np
import pytest

from pipeline_economics.__main__ import demo
from pipeline_economics.analysis import equilibrium, scenarios


def test_equilibrium():
    a = equilibrium(60, 3400, 300)
    assert a["supply"] == pytest.approx(a["quantity"])
    assert a["Pacific"] <= 300 and a["shadow"] > 0
    assert equilibrium(60, 3400, 890) == pytest.approx(equilibrium(60, 3400, 1000))
    z = scenarios(demo())
    r = z.price * z.quantity
    assert np.allclose(z.daily_kUSD, 0.4 * (r - r.iloc[0]))
