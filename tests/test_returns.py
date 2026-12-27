import numpy as np
import pytest

from pipeline_economics.finance import (
    base,
    conventional_irr,
    metrics,
    paths,
    sensitivity,
    simulate,
)


def test_returns():
    s = simulate(base, np.zeros((4 + base["life"], 1)), True)
    assert s.IRR.iloc[0] == pytest.approx(metrics(base)["IRR"])
    assert s.NPV.iloc[0] == pytest.approx(metrics(base)["NPV"])
    z = paths(base, 500)
    good = z.dropna()
    assert len(good) > 400
    assert ((good.IRR > good.hurdle) == (good.NPV > 0)).all()
    assert np.isnan(conventional_irr(np.array([1]), 0, np.array([[3], [-1]]))[0])


def test_sobol():
    # Shut off operating risks, leaving only build cost at time zero.
    a = base | {"capacity": 0, "opex": 0, "maintenance": 0, "retirement": 0}
    s = sensitivity(a)
    assert s.iloc[0, 0] == 1 and abs(s.iloc[0, 1] - 1) < 0.04
    assert (s.iloc[1:, 1] == 0).all()
