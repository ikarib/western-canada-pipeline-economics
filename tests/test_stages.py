import pytest

from pipeline_economics.advanced import option, staged
from pipeline_economics.finance import base


def test_stage_choices():
    m = staged(base, steps=1)
    assert m["full_only"] == pytest.approx(option(base)["lattice"])
    for steps in [1, 12, 52]:
        m = staged(base, steps=steps)
        assert m["flexible"] == max(m["wait"], m["stage_now"], m["full_now"])
        assert m["flexible"] >= m["full_only"] >= max(0, m["full_now"])
        assert staged(base, steps=steps, haircut=0.2)["flexible"] <= m["flexible"]
        assert staged(base, steps=steps, first_cost=10)[
            "stage_premium"
        ] == pytest.approx(0)
