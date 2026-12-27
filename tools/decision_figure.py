"""Regenerate the evidence note after both scenario exports."""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

if __name__ == "__main__":
    plt.rcParams.update(
        {
            "svg.hashsalt": "tmx",
            "font.size": 10,
            "text.color": "#15324b",
            "axes.labelcolor": "#15324b",
            "ytick.color": "#15324b",
            "xtick.color": "#15324b",
        }
    )
    h = pd.read_csv("outputs/sanction_cases.csv", index_col=0)
    q = pd.read_csv("outputs/corridor.csv").query(
        "case=='reference' and not mobile and added<=200"
    )
    kink = q.iloc[-1].copy()
    kink["added"] -= kink["slack"]
    q = pd.concat([q, kink.to_frame().T]).sort_values("added")
    fig, (ax, b) = plt.subplots(1, 2, figsize=(12, 4.1), layout="constrained")
    v = (
        h.loc[
            [
                "reference",
                "two-year delay",
                "30 percent overrun",
                "no spot",
                "combined downside",
            ],
            "NPV",
        ]
        / 1000
    )
    ax.barh(
        [
            "Reference",
            "Two-year delay",
            "30% overrun",
            "No spot service",
            "Combined stress",
        ],
        v,
        color=["#007e78" if j >= 0 else "#b5522b" for j in v],
        height=0.58,
    )
    ax.invert_yaxis()
    ax.axvline(0, lw=0.8, color="#15324b")
    ax.set_xlim(-4.6, 3.2)
    for j, x in enumerate(v):
        ax.text(
            x + (0.12 if x >= 0 else -0.12),
            j,
            f"{x:+.2f}",
            ha="left" if x >= 0 else "right",
            va="center",
        )
    ax.set_title(
        "2017  /  Investment decision",
        loc="left",
        fontweight="bold",
        pad=14,
        color="#15324b",
    )
    ax.set_xlabel("NPV at 8%  ·  nominal C$ billion")
    b.set_title(
        "2023  /  Westridge access scenario",
        loc="left",
        fontweight="bold",
        pad=14,
        color="#15324b",
    )
    for key, name, color in [
        ("rent", "Annual rent", "#b5522b"),
        ("EV", "Equivalent variation", "#007e78"),
    ]:
        b.plot(q.added, q[key], marker="o", ms=5, label=name, color=color, lw=2)
    b.legend(frameon=False, loc="center right")
    b.set_xlabel("Additional contestable capacity  ·  kb/d")
    b.yaxis.set_major_formatter(FuncFormatter(lambda v, pos: f"C${v:.0f}M"))
    for a in [ax, b]:
        a.spines[:].set_visible(False)
        a.tick_params(length=0, pad=8)
        a.grid(axis="x" if a == ax else "y", alpha=0.2)
        a.set_axisbelow(True)
    fig.savefig("reports/decision.png", dpi=180)
    fig.savefig("outputs/decision_preview.png", dpi=80)
