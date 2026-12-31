import json
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Community Cloud may install dependencies without installing the local src-layout package.
source_dir = str(Path(__file__).resolve().parent / "src")
if source_dir not in sys.path:
    sys.path.insert(0, source_dir)

from pipeline_economics.data import demo as make_demo
from pipeline_economics.data import derive, sources, statistics, validate
from pipeline_economics.views import extra, render

st.set_page_config(page_title="Western Canada | Market access", layout="wide")
st.sidebar.title("Western Canada")
pages = [
    "Executive overview",
    "Oil markets",
    "Pipeline capacity",
    "International trade",
    "Methodology",
]
pages.extend(extra)
page = st.sidebar.radio("Research", pages)


@st.cache_data(show_spinner=False)
def sample_panel():
    return make_demo()


local = Path("outputs")
snapshot = Path("data/dashboard")
historical = local if (local / "monthly.csv").is_file() else snapshot
available = (historical / "monthly.csv").is_file()
demo = st.sidebar.toggle(
    "Synthetic demonstration", value=not available, disabled=not available
)
out = Path("data/synthetic") if demo else historical
panel = out / "monthly.csv"
if demo:
    st.warning("Synthetic demonstration • no historical market observations")
    if not available:
        st.sidebar.caption(
            "To enable historical markets, run these commands from the project root and refresh."
        )
        st.sidebar.code(
            "uv run python -m pipeline_economics download\nuv run python -m pipeline_economics run-all"
        )
if panel.is_file():
    x = pd.read_csv(panel, index_col=0, parse_dates=True)
    csv_data = panel.read_bytes()
    if out == snapshot:
        manifest = json.loads((out / "manifest.json").read_bytes())
        x = derive(x)
        st.sidebar.caption(
            f"Historical snapshot | retrieved {manifest['retrieved'][:10]}"
        )
        st.sidebar.caption(
            f"Prices through {x.Discount.last_valid_index():%b %Y} | deliveries through {x.Flow.last_valid_index():%b %Y}"
        )
        st.sidebar.markdown((out / "NOTICE.md").read_text(encoding="utf8"))
    else:
        label = "Local demonstration" if demo else "Local historical data"
        st.sidebar.caption(
            f"{label} | built {pd.Timestamp.fromtimestamp(panel.stat().st_mtime).date()}"
        )
else:
    x = sample_panel()
    csv_data = x.to_csv().encode()
    st.sidebar.caption("Generated locally • synthetic market data")
st.caption("MARKET ACCESS    /    WESTERN CANADIAN CRUDE    •    " + page.upper())
st.title(page if page != pages[0] else "What changed after TMX?")
st.sidebar.download_button(
    "Download monthly CSV", csv_data, "synthetic_monthly.csv" if demo else "monthly.csv"
)


def chart(keys, title, unit):
    z = x[[k for k in keys.split() if k in x]].dropna(how="all")
    if z.empty:
        st.info("No observations for " + title)
        return
    fig = px.line(
        z,
        title=title,
        color_discrete_sequence=[
            "#008e88",
            "#193859",
            "#d38838",
            "#784999",
            "#537983",
            "#974e55",
        ],
    )
    fig.add_vline(x="2024-05-01", line_dash="dot", line_color="#d38838")
    fig.update_layout(
        hovermode="x unified",
        height=355,
        legend_title="",
        legend_orientation="h",
        xaxis_title="",
        yaxis_title=unit,
        margin={"l": 8, "r": 10, "t": 55, "b": 10},
    )
    st.plotly_chart(fig)


if page == pages[0]:
    st.write(
        "Compare the 24 months on either side of May 2024. Changes include concurrent market shocks."
    )
    a = x.loc["2022-05":"2024-04"]
    b = x.loc["2024-05":"2026-04"]
    for col, key, label in zip(
        st.columns(4),
        ["Discount", "Flow", "Utilization", "Other_pct"],
        [
            "WTI − WCS · US$/bbl",
            "Deliveries · kb/d",
            "Delivery ratio · %",
            "Other exports · %",
        ],
    ):
        col.metric(
            label,
            f"{b[key].mean():,.2f}",
            f"{b[key].mean() - a[key].mean():+.2f}",
            delta_color="off",
        )
        col.caption(f"Months before / after   {a[key].count()} / {b[key].count()}")
    left, right = st.columns(2)
    with left:
        chart("Discount Mean12", "Heavy crude discount", "US$/bbl")
    with right:
        chart("Flow Capacity", "Trans Mountain system", "kb/d")
    st.info(
        "The dotted line marks commercial service. Heavy sour processing costs and ordinary freight can sustain a discount even with spare capacity."
    )
elif page == pages[1]:
    chart("WCS WTI BRENT", "Benchmark prices", "US$/bbl")
    chart(
        "Discount Brent_basis SD12",
        "Discounts and 12-month WTI basis volatility",
        "US$/bbl",
    )
    st.dataframe(
        statistics(x).reset_index(), alt="Market statistics before and after May 2024"
    )
elif page == pages[2]:
    chart(
        "Capacity Flow Spare", "Available capacity, deliveries and difference", "kb/d"
    )
    chart("Utilization", "Delivery-to-capacity ratio", "%")
    st.warning(
        "Delivery points include refined products. Timing and measurement differences can produce ratios above 100%. The residual is an accounting proxy."
    )
elif page == pages[3]:
    if "Production" in x:
        chart("Production Total", "Canadian crude production and exports", "kb/d")
    if "Rail_exports" in x:
        chart("Rail_exports", "Crude oil exported by rail", "kb/d")
    chart("Total Heavy Other", "Canadian exports", "kb/d")
    chart("PADD II PADD III PADD V Other", "Selected CER destinations", "kb/d")
    chart("HHI2", "Concentration across Other and all remaining exports", "0–1")
    st.write(
        "Suppressed cells remain blank. This aggregation cannot identify Asian buyers."
    )
elif page == pages[4]:
    st.write(
        "Monthly WTI spot less provincial WCS settlement proxy. Different pricing windows can move this spread. No interpolation. One cubic metre equals 6.28981 barrels."
    )
    st.dataframe(
        validate(x).reset_index(),
        alt="Monthly coverage, ranges and last available dates",
    )
    for k, u in sources.items():
        st.markdown(f"[{k}]({u})")
else:
    render(page, x, out)
