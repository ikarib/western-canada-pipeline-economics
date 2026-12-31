import pytest
from streamlit.testing.v1 import AppTest

from pipeline_economics.data import demo, factor, validate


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


def test_empty_checkout(tmp_path, monkeypatch):
    from pathlib import Path
    from shutil import copytree

    root = Path.cwd()
    for name in ["configs", "data/metadata", "reports"]:
        copytree(root / name, tmp_path / name)
    monkeypatch.chdir(tmp_path)
    a = AppTest.from_file(str(root / "app.py"), default_timeout=90).run()
    assert not a.exception and len(a.metric) == 4
    assert a.sidebar.toggle[0].value and a.sidebar.toggle[0].disabled
    assert "Synthetic" in a.warning[0].value
    for name in a.sidebar.radio[0].options[1:]:
        a.sidebar.radio[0].set_value(name).run()
        assert not a.exception, name
        if name in [
            "Econometric analysis",
            "Oil markets",
            "Forecasting",
            "Methodology",
        ]:
            assert a.dataframe, name
        if name == "Counterfactual analysis":
            assert a.get("plotly_chart")
    assert not Path("outputs").exists() and not Path("data/synthetic").exists()
