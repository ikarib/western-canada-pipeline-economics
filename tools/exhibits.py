"""Small multiples for the working paper."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from pipeline_economics.advanced import option
from pipeline_economics.analysis import equilibrium
from pipeline_economics.finance import base, dcf, metrics


def exhibit(i, c):
    x = pd.read_csv("outputs/monthly.csv", parse_dates=True, index_col=0)
    z = pd.read_csv("outputs/intervention.csv")
    routes = pd.read_csv("outputs/routes.csv", index_col=0)
    fig, ax = plt.subplots(figsize=(8, 2.7))
    colors = ["#00847e", "#153552", "#c36e28"]

    def trend(data):
        data.plot(ax=ax, color=colors)
        ax.axvline(pd.Timestamp("2024-05-01"), color=colors[2], ls=":")
        ax.set_xlabel("")
        ax.legend(frameon=False, ncol=3, fontsize=8)

    def bars(s):
        s.plot.bar(ax=ax, color=colors[0], rot=0)
        ax.set_xlabel("")

    if i == 1:
        trend(x[["WCS", "WTI", "BRENT"]])
    if i == 2:
        trend(x[["Discount", "Brent_basis"]])
    if i == 3:
        trend(x[["SD12"]])
    if i == 4:
        bars(x[["WCS", "WTI", "Flow", "Other", "Total", "CAD_USD"]].count())
    if i == 5:
        trend(x[["Other_pct"]])
    if i == 6:
        d = z.iloc[:6]
        ax.errorbar(
            d.p, d.beta, yerr=d.high - d.beta, fmt="o", color=colors[0], capsize=5
        )
        ax.axhline(0, color=colors[1], ls=":")
        ax.set_xlabel("Lags")
    if i == 7:
        trend(pd.read_csv("outputs/conditional.csv", index_col=0, parse_dates=True))
    if i == 8:
        k = np.arange(200, 1101, 10)
        ax.plot(
            k,
            [
                equilibrium(routes.price.full, routes.quantity.full, t)["shadow"]
                for t in k
            ],
            color=colors[0],
        )
        ax.set_xlabel("Pacific capacity, kb/d")
    if i == 9:
        routes[["price_effect", "quantity_effect", "interaction"]].plot.bar(
            ax=ax, stacked=True, color=colors, rot=0
        )
        ax.legend(frameon=False, fontsize=8)
    if i == 10:
        ax.plot(dcf(base).year, dcf(base).indicative_toll, color=colors[0])
    if i == 11:
        bars(
            pd.Series(
                {
                    f"{j}%": metrics(dict(base, rate=j / 100))["NPV"]
                    for j in range(4, 11)
                }
            )
        )
    if i == 12:
        d = pd.read_csv("outputs/risk.csv", index_col=0).T
        ax.errorbar(
            d.index,
            d.p50,
            yerr=[d.p50 - d.p5, d.p95 - d.p50],
            fmt="o",
            capsize=8,
            color=colors[0],
        )
    if i == 13:
        d = pd.DataFrame({v: option(base, v / 100) for v in [10, 15, 20, 25, 30, 35]}).T
        d[["lattice", "LSM"]].plot(ax=ax, color=colors, marker="o")
    if i == 14:
        pd.DataFrame(
            {
                k: pd.read_csv(f"outputs/{m}.csv", index_col=0).output_change_pct
                for k, m in [("Mobile", "mobile"), ("Fixed", "specific")]
            }
        ).plot.bar(ax=ax, color=colors, rot=0)
    if i == 15:
        d = pd.read_csv("outputs/scores.csv")
        d.pivot(index="h", columns="model", values="RMSE")[
            ["walk", "AR", "elastic"]
        ].plot.bar(ax=ax, color=colors, rot=0)
        ax.set_xlabel("")
    caption = [
        "Monthly benchmarks   /   US$ per barrel",
        "Discounts against WTI and Brent   /   US$ per barrel",
        "Trailing 12-month standard deviation of discount   /   US$ per barrel",
        "Published monthly observations available in panel",
        "Other destinations   /   percent of total crude exports",
        "Conditional coefficient and 95% HAC interval   /   US$ per barrel",
        "WCS and conditional no-expansion path   /   US$ per barrel",
        "Illustrative marginal Pacific rent   /   US$ per barrel",
        "Exposed revenue vs original capacity   /   thousand US$ per day",
        "Indicative cost recovery by project year   /   CAD per barrel",
        "Owner NPV by real hurdle rate   /   CAD million",
        "Median and 5th to 95th percentiles by path count   /   CAD million",
        "Option value by annual volatility (%)   /   CAD million",
        "Sector output change (%) under a 2% productivity shock",
        "RMSE by forecast horizon in months   /   US$ per barrel",
    ][i - 1]
    ax.set_title(caption, loc="left", fontsize=11, color=colors[1])
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", alpha=0.15)
    fig.tight_layout()
    file = f"outputs/figure{i}.png"
    fig.savefig(file, dpi=165)
    plt.close(fig)
    c.drawImage(file, 44, 74, 524, 177)
