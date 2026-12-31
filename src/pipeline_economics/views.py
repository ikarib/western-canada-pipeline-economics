import pandas as pd
import plotly.express as px
import streamlit as st

from .advanced import economy, option, sam
from .analysis import scenarios
from .evidence import search
from .finance import base, dcf, metrics, summary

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


@st.cache_data(max_entries=2, show_spinner="Estimating synthetic intervention models…")
def demo_estimates(x):
    from .analysis import intervention

    table, cf = intervention(x)
    return table, cf.reset_index()


@st.cache_data(max_entries=2, show_spinner="Evaluating synthetic forecasts…")
def demo_scores(x):
    from pathlib import Path
    from tempfile import TemporaryDirectory

    from .forecast import forecast

    with TemporaryDirectory() as folder:
        output = Path(folder)
        forecast(x, output)
        path = output / "scores.csv"
        return pd.read_csv(path) if path.exists() else pd.DataFrame()


def render(page, x, out):
    i = extra.index(page)
    if st.button("Reset assumptions"):
        st.session_state.clear()
        st.rerun()
    investment = ""
    if i == 4 and out.name in {"outputs", "dashboard"}:
        investment = st.radio(
            "Investment",
            ["May 2017 sanction", "Historical TMX", "Hypothetical addition"],
            horizontal=True,
        )
    if i in [0, 1, 8]:
        path = (
            out
            / ["intervention.csv", "conditional.csv", "scores.csv"][
                {0: 0, 1: 1, 8: 2}[i]
            ]
        )
        if path.is_file():
            z = pd.read_csv(path)
        elif out.name == "synthetic":
            z = demo_scores(x) if i == 8 else demo_estimates(x)[i]
        else:
            z = pd.DataFrame()
        if z.empty:
            st.info("No estimates available. Check coverage and run-all.")
            return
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
    elif investment == "May 2017 sanction":
        sanction_view()
    elif investment == "Historical TMX":
        from pathlib import Path

        from .history import valuation

        st.caption(
            "Nominal CAD millions • annual TMC results to 2025 • projected from 2026"
        )
        hurdle = st.slider("Nominal discount rate", 0.04, 0.12, 0.08, 0.005)
        roll = st.slider("Revenue retained on renewal", 0.0, 1.0, 0.8)
        floor = st.radio(
            "Firm share from 2027",
            [0.8, 0.9],
            format_func=lambda v: (
                "Original book (80%)" if v == 0.8 else "Settlement sensitivity (90%)"
            ),
        )
        annual, m = valuation(rate=hurdle, renewal=roll, committed=floor)
        for col, label, key in zip(
            st.columns(3),
            ["NPV at end 2018", "Forward PV at end 2025", "Nominal IRR"],
            ["retrospective_2018", "forward_2025", "IRR"],
        ):
            col.metric(label, f"{m[key]:.2%}" if key == "IRR" else f"C${m[key]:,.0f}M")
        st.warning(
            "Hindsight appraisal relative to continuing the original system. Early draws, tax basis, service mix and renewals are modelled. The 90% case substitutes firm revenue for spot business at proxy rates."
        )
        fig = px.bar(
            annual.reset_index(),
            x="year",
            y="cash",
            title="Incremental free cash flow • C$M",
        )
        fig.add_vline(x=2025.5, line_dash="dot")
        st.plotly_chart(fig)
        st.dataframe(annual)
        st.download_button("Selected annual series", annual.to_csv(), "history.csv")
        st.download_button(
            "Excel with baseline TMX valuation",
            Path("reports/valuation.xlsx").read_bytes(),
            "valuation.xlsx",
        )
        st.markdown(
            "[TMC 2025 accounts, PDF pp. 19–20](https://docs.transmountain.com/Corporate-Reports/TMC-12.31.25-Financial-Statements-Final_EN.pdf#page=19)"
        )
    elif 3 <= i <= 6:
        if i == 3 and out.name in {"outputs", "dashboard"}:
            from .history import tariffs

            st.subheader("Interim Tariff 123 • May 2026")
            st.caption(
                "Edmonton to Westridge heavy crude, tank metered. Small commitments below 75,000 b/d. Fixed and variable in CAD/m³. Excludes loss allowance and terminal extras."
            )
            st.dataframe(tariffs())
            st.markdown(
                "[Published schedules, pp. 2–6](https://docs.transmountain.com/Tolls-and-Tariffs/Interim-Tariff-No.-123.pdf)"
            )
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
            from .finance import paths, returns_summary, sensitivity

            n = st.select_slider("Paths", [1000, 10000, 50000, 100000], 10000)
            p = paths(a, n)
            v = p.NPV
            st.plotly_chart(px.histogram(v, x="NPV", nbins=70))
            st.dataframe(summary(v))
            st.caption(
                "Real IRR fractions conditional on nonnegative operating cash flows including closure and a bracketed root. Compare with each path's own hurdle."
            )
            st.dataframe(returns_summary(p))
            st.caption(
                "Sobol indices for NPV by independent shock group. Sampling noise can produce small negative estimates."
            )
            st.plotly_chart(px.bar(sensitivity(a, n), barmode="group"))
            st.download_button("Simulated returns", p.to_csv(index=False), "paths.csv")
        if i == 6:
            st.write(
                "Five annual exercise dates plus today. Illustrative traded asset proxy for operating value. No crude price hedge assumed."
            )
            if z.pv.sum() + a["cost"] <= 0:
                st.warning("Positive operating value required.")
                return
            from .advanced import staged

            vol = st.slider("Annual volatility", 0.05, 0.45, 0.2)
            st.dataframe(pd.Series(option(a, vol)))
            st.subheader("Staged exercise • weekly transitions, annual decisions")
            st.caption(
                "First half uses 45% of full cost. Second half requires another 65% from the next decision onward. Values in real C$M. The haircut is an assumed loss in operating value."
            )
            st.dataframe(
                pd.Series(
                    staged(
                        a,
                        sigma=vol,
                        haircut=st.slider("Operating value haircut", 0.0, 0.4, 0.0),
                    ),
                    dtype=str,
                )
            )
    elif i == 7 and out.name in {"outputs", "dashboard"}:
        from . import cge

        if (
            st.radio(
                "Experiment",
                ["Westridge access", "National productivity"],
                horizontal=True,
            )
            == "Westridge access"
        ):
            corridor_view()
            return
        b = cge.benchmark()
        st.markdown(
            "[Statistics Canada 2023 supply and use](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3610047801) • five-sector calibration • 2023 CAD millions"
        )
        st.warning(
            "Scenario for crude and other pipelines nationwide. Extraction includes conventional gas. No historical TMX welfare claim."
        )
        t, m = cge.solve(
            b,
            shock=st.slider("Pipeline productivity", -0.1, 0.1, 0.02),
            mobile=st.checkbox("Mobile capital"),
            sigma=st.slider("Labour-capital elasticity", 0.3, 2.0, 1.0),
            arm=st.slider("Armington elasticity", 0.5, 5.0, 2.0),
            cet=st.slider("Export transformation elasticity", 0.5, 5.0, 2.0),
        )
        c1, c2 = st.columns(2)
        c1.metric("Equivalent variation", f"C${m['EV']:,.2f}M")
        c2.metric("Real expenditure change", f"{m['GDP_change_pct']:.4f}%")
        st.plotly_chart(
            px.bar(
                t,
                y="output_change_pct",
                labels={"output_change_pct": "Output change (%)"},
            )
        )
        st.dataframe(t)
        st.dataframe(pd.Series(m, name="Outcome"))
        st.download_button("Sector results", t.to_csv(), "sectors.csv")
        st.download_button("Calibrated SAM", cge.sam(b).to_csv(), "canada_sam.csv")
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


def sanction_view():
    from .sanction import decision, estimate, screen

    st.caption("25 May 2017 • conditional on IPO completion • nominal C$ millions")
    st.markdown(
        f"[Decision]({decision['url']}) · [2017 shipper estimate, pp. 83–84]({estimate['archive']}#page=83)"
    )
    st.warning(
        "Reconstruction using the March cash estimate and assumed commercial terms. No internal sponsor hurdle or realised construction data enter the model."
    )
    a, b = st.columns(2)
    opts = {
        "rate": a.slider("Nominal hurdle", 0.04, 0.15, 0.08, 0.005),
        "delay": a.slider("Additional years to service", 0, 5, 0),
        "overrun": a.slider("Remaining cost overrun", 0.0, 1.0, 0.0),
        "spot_fill": b.slider("Spot space filled", 0.0, 1.0, 0.5),
        "renewal": b.slider("Expired commitments retained", 0.0, 1.0, 0.5),
        "fixed_cost": b.slider(
            "First year fixed operating cost • C$M", 150, 650, 350, 25
        ),
    }
    x, m = screen(**opts)
    a, b, d = st.columns(3)
    a.metric("Conditional NPV", f"C${m['NPV']:,.0f}M")
    b.metric(
        "Annual IRR", f"{m['IRR']:.2%}" if pd.notna(m["IRR"]) else "Nonstandard flows"
    )
    d.metric("Level cash needed per year", f"C${m['break_even_level_FCF']:,.0f}M")
    st.plotly_chart(
        px.bar(x, x="year", y="cash", title="Incremental after-tax cash • C$M")
    )
    st.caption(
        "707.5 kb/d contracted across the expanded system. Assumed mix, costs, legacy cash and tax. Last 2017 estimate of remaining cash used here is dated March 31."
    )
    st.dataframe(x)
    st.download_button("Sanction cash flows", x.to_csv(index=False), "sanction.csv")


def corridor_view():
    from .cge import benchmark
    from .corridor import Corridor, accounts, base_flow, cfg, compare, increment

    st.caption("Canada 2023 • auctioned Westridge access • annual C$ millions")
    st.markdown(
        f"[Trans Mountain bid evidence, pp. 39–42]({cfg['url']}#page=39) · [Canadian supply and use](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3610047801)"
    )
    st.warning(
        "Scenario for contestable export rights. The bid premium proxies scarcity. Firm service is excluded. Gross household benefit before expansion costs."
    )
    a, b = st.columns(2)
    add = a.slider("Extra contestable access • kb/d", 0, int(increment), 30)
    elasticity = a.slider("Route transformation elasticity", 2, 45, 25)
    foreign = b.slider("Foreign share of rent", 0.0, 1.0, 0.0)
    mobile = b.checkbox("Mobile non-resource capital")
    premium = b.slider(
        "Initial scarcity value • C$/bbl", 0.0, 8.0, cfg["premium"], 0.01
    )

    def scenario(extra):
        return Corridor(
            capacity=base_flow + extra,
            elasticity=elasticity,
            foreign=foreign,
            premium=premium,
        )

    c = scenario(add)
    t, m = compare(c, mobile=mobile)
    a, b, d = st.columns(3)
    a.metric("Flow • kb/d", f"{m['flow']:.2f}")
    b.metric("Shadow • C$/bbl", f"{m['shadow']:.2f}")
    d.metric("Household EV", f"C${m['EV']:.2f}M")
    rows = [
        dict(added=k, **compare(scenario(k), mobile=mobile)[1])
        for k in sorted({0, 10, 30, 60, 100, 150, 200, 300, 400, 551, add})
    ]
    fig = px.line(
        pd.DataFrame(rows),
        x="added",
        y=["EV", "domestic_rent", "foreign_rent"],
        markers=True,
        labels={
            "added": "Extra access • kb/d",
            "value": "C$M / year",
            "variable": "Measure",
        },
    )
    fig.add_vline(x=add, line_dash="dot")
    st.plotly_chart(fig)
    st.caption(
        "EV measures a change. Rent series show levels. Adding them would double count income."
    )
    st.dataframe(t)
    st.dataframe(pd.Series(m, name="Equilibrium"))
    st.download_button(
        "Capacity sweep", pd.DataFrame(rows).to_csv(index=False), "corridor.csv"
    )
    st.download_button(
        "Benchmark accounts", accounts(benchmark(), c).to_csv(), "rights_sam.csv"
    )
