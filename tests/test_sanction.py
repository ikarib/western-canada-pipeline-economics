from datetime import date

import pytest

from pipeline_economics.sanction import estimate, screen


def test_vintage(monkeypatch):
    monkeypatch.setitem(estimate, "date", date(2017, 5, 26))
    with pytest.raises(ValueError):
        screen()


def test_cash_boundary():
    t, m = screen()
    assert t.construction.sum() == pytest.approx(6200)
    assert t.loc[t.year < 2020, "firm"].sum() == 0
    assert (t.cash / (1 + m["IRR"]) ** t.years_from_FID).sum() == pytest.approx(
        0, abs=1e-6
    )
    assert screen(delay=2)[1]["NPV"] < m["NPV"]
    assert screen(overrun=0.3)[1]["NPV"] < m["NPV"]
    assert screen(interim_spend=100)[0].construction.sum() == pytest.approx(6100)
    assert m["break_even_level_FCF"] * (
        1 / (1.08 ** t.years_from_FID[t.year >= 2020])
    ).sum() == pytest.approx(m["PV_build"])


def test_contracts():
    f, _ = screen(
        long=0,
        large=0,
        spot_fill=0,
        renewal=0,
        routes={"Kamloops": 0, "Sumas": 0, "Burnaby": 0, "Westridge": 1},
    )
    assert f.firm.max() > 0 and (f.firm > 0).sum() == 15
    assert f.loc[f.year == 2020, "firm"].item() == pytest.approx(707.5 * 0.365 * 6.32)
    assert (f.spot + f.renewed).sum() == 0
    assert (screen(long=1)[0].firm > 0).sum() == 20
