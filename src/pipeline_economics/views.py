import pandas as pd
import plotly.express as px
import streamlit as st

from .advanced import economy, option, sam
from .analysis import scenarios
from .evidence import search
from .finance import base, dcf, metrics, risk, summary

extra = [
    "Econometric analysis",
    "Counterfactual analysis",
    "Producer economics",
    "Regulatory economics",
    "Financial valuation",
    "Risk and uncertainty",
    "Real options",
    "CGE analysis",
    "Forecasting",
    "Regulatory research",
]


def render(page, x, out):
    i = extra.index(page)
    if st.button("Reset assumptions"):
        st.session_state.clear()
        st.rerun()
    if i in [0, 1, 8]:
        path = (
            out
            / ["intervention.csv", "conditional.csv", "scores.csv"][
                {0: 0, 1: 1, 8: 2}[i]
            ]
        )
        if not path.exists():
            st.info("No estimates available. Check coverage and run-all.")
            return
        z = pd.read_csv(path)
        if i == 0:
            st.write(
                "Change in discount, US$/bbl. Six-lag HAC bounds. Last three columns report diagnostic p-values. A post indicator cannot isolate capacity shocks."
            )
            st.dataframe(z)
        if i == 1:
            st.write(
                "Hold observed innovations and controls fixed. Remove the dynamic intervention term. This conditional path depends on identification assumptions."
            )
            st.plotly_chart(
                px.line(
                    z, x="Month", y=["WCS", "no_expansion"], labels={"value": "US$/bbl"}
                )
            )
        if i == 8:
            h = st.select_slider("Months ahead", [1, 3, 6, 12])
            st.caption(
                "Quarterly forecast origins • latest revised monthly series • lower RMSE is better"
            )
            st.plotly_chart(
                px.bar(
                    z[z.h == h].sort_values("RMSE"),
                    x="model",
                    y="RMSE",
                    color_discrete_sequence=["#00847E"],
                )
            )
            st.dataframe(z[z.h == h])
    elif i == 2:
        st.warning(
            "Illustrative routing • heavy exports proxy for supply • route shares assumed"
        )
        if x[["WCS", "Heavy"]].loc["2024-05":].dropna().empty:
            return
        z = scenarios(
            x,
            st.slider("Future Pacific capacity · kb/d", 890, 1400, 1040),
            st.slider("Exposed portfolio share", 0.0, 1.0, 0.4),
            es=st.slider("Supply elasticity", 0.05, 1.0, 0.25),
            ed=st.slider("Demand elasticity magnitude", 0.5, 4.0, 1.5),
            rail=st.slider("Rail · US$/bbl", 10, 35, 16),
            growth=st.slider("Supply shift", -0.2, 0.4, 0.0),
        )
        st.plotly_chart(
            px.bar(
                z, y=["Midwest", "Gulf", "Pacific", "Rail"], labels={"value": "kb/d"}
            )
        )
        st.dataframe(z.T)
        st.caption(
            "Price and Pacific shadow in US$/bbl. Rent, surplus and freight in thousands of US$/day. Only revenue effects are scaled by portfolio share."
        )
    elif 3 <= i <= 6:
        st.warning(
            "Hypothetical future addition • real CAD millions • unlevered • no approved tariff implied"
        )
        a = base.copy()
        for key, label, lo, hi in [
            ("capacity", "kb/d", 50, 400),
            ("cost", "CAD m", 500, 9000),
            ("opex", "CAD m/year", 10, 200),
            ("toll", "CAD/bbl", 3, 20),
            ("rate", "real", 0.02, 0.15),
            ("utilization", "fraction", 0.1, 1.0),
            ("committed", "fraction", 0.0, 1.0),
            ("delay", "years", 0, 6),
        ]:
            a[key] = st.sidebar.slider(key + " · " + label, lo, hi, base[key])
        z = dcf(a)
        if i == 3:
            st.write(
                "Straight-line depreciation, average rate base and grossed-up return. The firm floor bills reserved capacity even when unused."
            )
            st.dataframe(
                z[
                    [
                        "year",
                        "firm",
                        "spot",
                        "rate_base",
                        "requirement",
                        "indicative_toll",
                    ]
                ]
            )
            st.markdown(
                "[CER settlement and proceeding history](https://www.cer-rec.gc.ca/en/applications-hearings/view-applications-projects/trans-mountain-application-interim-tolls/index.html)"
            )
        if i == 4:
            st.dataframe(pd.Series(metrics(a), name="Results"))
            st.plotly_chart(px.bar(z, x="year", y="cash"))
            st.dataframe(z)
            st.download_button("Cash flows", z.to_csv(index=False), "cash.csv")
            from pathlib import Path

            st.download_button(
                "Baseline Excel model (original assumptions)",
                Path("reports/valuation.xlsx").read_bytes(),
                "valuation.xlsx",
            )
        if i == 5:
            v = risk(a, st.select_slider("Paths", [1000, 10000, 50000, 100000], 10000))
            st.plotly_chart(px.histogram(v, x="NPV", nbins=70))
            st.dataframe(summary(v))
        if i == 6:
            st.write(
                "Five annual exercise dates plus today. Illustrative traded asset proxy for operating value. No crude price hedge assumed."
            )
            if z.pv.sum() + a["cost"] <= 0:
                st.warning("Positive operating value required.")
                return
            st.dataframe(
                pd.Series(option(a, st.slider("Annual volatility", 0.05, 0.45, 0.2)))
            )
    elif i == 7:
        st.warning("Illustrative economy • arbitrary benchmark units")
        df, values = economy(
            st.slider("Transport productivity", -0.1, 0.1, 0.02),
            st.checkbox("Mobile capital", True),
        )
        st.dataframe(df)
        st.dataframe(pd.Series(values))
        st.dataframe(sam())
    else:
        st.write(
            "Local passage search • 2024 PBO assessment only. Verify against subsequent regulatory decisions."
        )
        rows = search(st.text_input("Keywords", "discount rate"))
        if not rows:
            st.info("Insufficient evidence or report unavailable.")
        for r in rows:
            st.markdown(
                f"[{r['title']}]({r['source']}) · {r['publication']} · PDF page {r['page']}"
            )
            st.info(r["passage"])
