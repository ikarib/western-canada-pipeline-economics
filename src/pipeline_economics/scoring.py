"""Sequential absolute-error bands and paired squared-loss comparisons."""

import numpy as np
import pandas as pd
import statsmodels.api as sm


def scores(df: pd.DataFrame, out) -> None:
    df = df.copy()
    df["coverage80"] = np.nan
    df["radius"] = np.nan
    pairs = []
    for (h, name), g in df.groupby(["h", "model"]):
        for j, row in g.iterrows():
            errors = g.loc[g.date <= row.origin, "MAE"]
            if len(errors) >= 8:
                radius = errors.quantile(0.8, interpolation="higher")
                df.loc[j, ["radius", "coverage80"]] = [radius, float(row.MAE <= radius)]
        if name != "walk":
            ref = df.loc[(df.h == h) & (df.model == "walk")].set_index("origin").RMSE
            loss = g.set_index("origin").RMSE - ref
            lag = max(0, int(np.ceil(h / 3)) - 1)
            fit = sm.OLS(loss, np.ones(len(loss))).fit(
                cov_type="HAC",
                cov_kwds={"maxlags": lag, "use_correction": True},
                use_t=True,
            )
            pairs.append(
                [
                    h,
                    name,
                    loss.mean(),
                    fit.tvalues.iloc[0],
                    fit.pvalues.iloc[0],
                    len(loss),
                ]
            )
    pd.DataFrame(
        pairs,
        columns=["h", "model", "MSE_minus_walk", "DM_HAC", "p_exploratory", "origins"],
    ).to_csv(out / "loss_tests.csv", index=False)
    df["regime"] = np.where(df.date < pd.Timestamp("2024-05-01"), "before", "after")
    df.to_csv(out / "predictions.csv", index=False)
    for keys, file in [
        (["h", "model"], "scores"),
        (["regime", "h", "model"], "regimes"),
    ]:
        g = df.groupby(keys)
        tab = g[["MAE", "RMSE", "MASE", "direction", "coverage80"]].mean()
        tab["interval_n"] = g.coverage80.count()
        tab.RMSE = np.sqrt(tab.RMSE)
        tab.to_csv(out / (file + ".csv"))
