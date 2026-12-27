import numpy as np

from pipeline_economics.advanced import economy, option, sam
from pipeline_economics.finance import base


def test_cge():
    m = sam()
    assert np.allclose(m.sum(0), m.sum(1))
    for mobile in [True, False]:
        assert np.allclose(economy(0, mobile)[0].output, 100)
        assert np.allclose(economy(0.02, mobile)[0], economy(0.02, mobile, 2)[0])


def test_option():
    for k in [500, 3500]:
        v = option(dict(base, cost=k))
        assert v["lattice"] >= max(0, v["immediate"])
        assert option(dict(base, cost=k), years=1)["lattice"] == max(
            500 * 0, v["immediate"], option(dict(base, cost=k), years=1)["wait"]
        )
