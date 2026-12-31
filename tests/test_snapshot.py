import hashlib
import json
from pathlib import Path
from shutil import copytree

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from pipeline_economics.data import derive, validate
from pipeline_economics.snapshot import DEST, FIELDS, provenance


def test_snapshot_integrity():
    meta = json.loads((DEST / "manifest.json").read_bytes())
    for name, digest in meta["files"].items():
        assert hashlib.sha256((DEST / name).read_bytes()).hexdigest() == digest
    panel = pd.read_csv(DEST / "monthly.csv", index_col=0, parse_dates=True)
    assert panel.columns.tolist() == FIELDS
    validate(derive(panel))
    assert panel.Discount.count() >= 180
    cf = pd.read_csv(DEST / "conditional.csv", index_col=0, parse_dates=True)
    pd.testing.assert_series_equal(cf.WCS, panel.loc[cf.index, "WCS"])


def test_manual_override_rejected(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    Path("data/manual").mkdir(parents=True)
    Path("data/manual/wcs.csv").touch()
    with pytest.raises(ValueError, match="manual"):
        provenance()


def test_github_default(tmp_path, monkeypatch):
    root = Path.cwd()
    for name in ["configs", "data/metadata", "data/dashboard", "reports"]:
        copytree(root / name, tmp_path / name)
    monkeypatch.chdir(tmp_path)
    app = AppTest.from_file(str(root / "app.py"), default_timeout=60).run()
    assert not app.exception and not app.sidebar.toggle[0].value
    assert any("Historical snapshot" in item.value for item in app.sidebar.caption)
    assert len(app.metric) == 4
    for page in app.sidebar.radio[0].options[1:]:
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception, page
        if page in ["Forecasting", "Econometric analysis"]:
            assert app.dataframe
    app.sidebar.toggle[0].set_value(True).run()
    assert "Synthetic" in app.warning[0].value
