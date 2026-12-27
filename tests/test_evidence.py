import pytest

from pipeline_economics.evidence import path, search


@pytest.mark.skipif(not path.exists(), reason="PBO file not downloaded")
def test_page():
    r = search("discount rate")[0]
    assert r["page"] == 8 and "8.0%" in r["passage"]
    assert not search("unrelated nanotechnology")
