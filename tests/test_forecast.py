import numpy as np

from pipeline_economics.forecast import predict


def test_origin():
    y = np.random.default_rng(3).normal(size=110)
    a = predict(y[:100], 3)
    y[100:] += 100
    assert a == predict(y[:100], 3)
    assert a["seasonal"] == y[90]
