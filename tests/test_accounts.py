import pandas as pd

from pipeline_economics.accounts import account


def test_fx_volume():
    x = pd.DataFrame(
        {"WCS": [60], "no_expansion": [58], "CAD_USD": [1.35], "Heavy": [100]},
        index=pd.to_datetime(["2024-02-01"]),
    )
    z = account(x[["Heavy", "CAD_USD"]], x[["WCS", "no_expansion"]], 0.5)
    assert abs(z.CAD_month.iloc[0] - 3915000) < 0.001
