"""Portfolio exposure under the conditional price path, holding volume fixed."""

import pandas as pd


def account(x: pd.DataFrame, cf: pd.DataFrame, share: float = 0.4) -> pd.DataFrame:
    if not 0 <= share <= 1:
        raise ValueError("Exposure must be a fraction")
    t = cf.join(x[["Heavy", "CAD_USD"]]).copy()
    t["kb_per_day"] = share * t.Heavy
    t["USD_per_bbl"] = t.WCS - t.no_expansion
    t["USD_per_day"] = t.USD_per_bbl * t.kb_per_day * 1000
    t["USD_month"] = t.USD_per_day * t.index.days_in_month
    t["CAD_month"] = t.USD_month * t.CAD_USD
    t["USD_cumulative"] = t.USD_month.cumsum(skipna=False)
    return t
