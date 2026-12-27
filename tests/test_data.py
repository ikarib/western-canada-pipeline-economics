import pytest
from streamlit.testing.v1 import AppTest

from pipeline_economics.__main__ import demo
from pipeline_economics.data import factor, validate


def test_units():
    assert 1000 * factor == pytest.approx(6289.81, abs=0.01)
    x = demo()
    validate(x)
    x.iloc[0, x.columns.get_loc("Discount")] *= -1
    with pytest.raises(ValueError):
        validate(x)


def test_app():
    a = AppTest.from_file("../app.py", default_timeout=45).run()
    assert not a.exception and len(a.metric) == 4
    for name in a.sidebar.radio[0].options[1:]:
        a.sidebar.radio[0].set_value(name).run()
        assert not a.exception

        if (
            name in ("Financial valuation", "CGE analysis")
            and not a.sidebar.toggle[0].value
        ):
            for option in a.main.radio[0].options:
                a.main.radio[0].set_value(option).run()
                assert not a.exception
