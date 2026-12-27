"""Typeset the methods discussion and numerical exhibits."""

from pathlib import Path

import pandas as pd
import pymupdf
from PIL import Image
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

sections = (
    Path("docs/interview_preparation.md").read_text(encoding="utf8").split("## ")[1:]
)
# Split exact level-two headings, retaining the numbered questions.
sections = (
    Path("docs/interview_preparation.md")
    .read_text(encoding="utf8")
    .split("\n## ")[1:16]
)
path = "reports/methods.pdf"
c = Canvas(path, pagesize=(612, 792))
c.setTitle("Western Canadian pipeline expansion | Methods and evidence")


def write(y, s, size=11, font="Helvetica", ink="#17334C"):
    c.setFillColor(ink)
    c.setFont(font, size)
    for l in simpleSplit(s, font, size, 510):
        c.drawString(50, y, l)
        y -= size * 1.42
    return y


def heading(i, title):
    write(
        748,
        "WESTERN CANADIAN PIPELINE EXPANSION    /    METHODS AND EVIDENCE",
        10,
        "Helvetica-Bold",
        "#007E78",
    )
    write(700, title, 22, "Helvetica-Bold")
    write(
        33,
        f"ISKANDER KARIBZHANOV     /     DECEMBER 2026     /     WORKING PAPER      {i:02d}",
        9,
    )


for i, section in enumerate(sections, 1):
    head, *ps = section.split("\n### ")
    title, eq = head.strip().split("\n\n")
    heading(i, title)
    y = write(649, eq.strip("`"), 11, "Courier-Bold", "#007E78") - 23
    for p in ps[:3]:
        question, body = p.strip().split("\n\n", 1)
        y = write(y, question.split(". ", 1)[1], 13, "Helvetica-Bold") - 4
        y = write(y, body, 12, "Times-Roman") - 20
    print(i, int(y))
    assert y > 255
    from exhibits import exhibit

    exhibit(i, c)
    c.showPage()
for i, (label, f) in enumerate(
    [
        ("Market evidence", "basis"),
        ("Delivery ratio and available capacity", "capacity"),
        ("Owner risk under the assumed process", "risk"),
    ],
    16,
):
    heading(i, label)
    c.drawImage("outputs/" + f + ".png", 40, 464, 530, 166)
    if i == 16:
        z = pd.read_csv("outputs/intervention.csv").iloc[:6][
            ["p", "n", "AIC", "BIC", "beta", "low", "high", "LjungBox"]
        ]
        note = "The dotted line marks 1 May 2024. Impact coefficient and HAC endpoints in USD per barrel. Ljung-Box reports the lag-12 p-value. Source: Alberta Energy Prices and BVM, EIA via FRED."
    elif i == 17:
        z = pd.read_csv("outputs/monthly.csv", index_col=0, parse_dates=True).loc[
            "2019":, ["Flow", "Capacity", "Utilization", "Total", "Heavy"]
        ]
        z = (
            z.groupby(z.index.year)
            .mean()
            .reset_index()
            .rename(columns={"Month": "Year"})
        )
        note = "CER monthly data, arithmetic annual means in kb/d except utilization in percent. 2026 ends in September. Total and Heavy cover national exports. Deliveries include refined products."
    else:
        z = pd.read_csv("outputs/risk.csv").rename(columns={"Unnamed: 0": "Statistic"})
        note = "Nested draws, constant CAD millions except negative fraction. ES5 averages the bottom five percent. MCSE measures precision for the mean. Inputs in configs/valuation.yaml."
    y = write(420, note) - 20
    for l in z.round(3).to_string(index=False).splitlines():
        c.setFont("Courier", 10)
        c.drawString(50, y, l)
        y -= 17
    c.showPage()
heading(19, "References and replication")
y = 646
for ref in [
    "Alberta Energy. Energy Prices, dataset 6dc97b50-5bbb-482d-8dd5-c9b23cd770dc and Bitumen Valuation Methodology Components, page 1 of annual releases. EIA via FRED, MCOILWTICO and MCOILBRENTEU. Bank of Canada Valet, FXUSDCAD.",
    "Canada Energy Regulator. Trans Mountain Expanded System pipeline profile, throughput and capacity data, crude exports by destination and type. See data/metadata/sources.json for machine-readable addresses.",
    "Canada Energy Regulator. RH-002-2023 proceeding history and settlement C41001. See docs/sources.md for event dates, links and interpretation.",
    "Pipeline Capacity Rationing and Crude Oil Price Differentials: The Case of Western Canada. The Energy Journal 41(1), 2020. DOI 10.5547/01956574.41.1.wwal.",
    "Longstaff and Schwartz (2001). Valuing American Options by Simulation: A Simple Least-Squares Approach. Review of Financial Studies 14, 113-147.",
    "Office of the Parliamentary Budget Officer. Trans Mountain Pipeline - 2024 Report, 8 November 2024. Historical valuation context only.",
    "Replication: version 0.1.0, 27 December 2026 extract. Use the ML extra for all rankings. Generated exhibits update with the files in outputs. Narrative findings refer to the original snapshot and require review after refresh.",
]:
    y = write(y, ref) - 17
c.showPage()


def supplement(i, title, lead, frame, sections):
    heading(i, title)
    y = write(650, lead, 12, "Times-Roman") - 13
    for row in frame.to_string().splitlines():
        y = write(y, row, 10, "Courier-Bold", "#007E78")
    for heading_text, body in sections:
        y = write(y - 20, heading_text, 13, "Helvetica-Bold") - 4
        y = write(y, body, 12, "Times-Roman")
    assert y > 42, y
    c.showPage()


h = pd.read_csv("outputs/tmx_scenarios.csv", index_col=0)
x = h.iloc[[1, 0, 2, 3, 5], :3] / 1000
x.index = ["6%", "8% reference", "10%", "8% no renewals", "8% reserved 90%"]
x.columns = ["NPV 2018", "PV 2025", "Pre-tax 2018"]
supplement(
    20,
    "What did the owner buy?",
    f"Incremental value in nominal C$ billions relative to continued legacy operation. End-2018 values include the build. End-2025 values include remaining flows only. The reference IRR is {h.iloc[0].IRR:.2%}. These scenarios use hindsight and cannot measure the original investment committee's expected return.",
    x.round(3),
    [
        (
            "Cost and discounting",
            "TMC reported C$27.2 billion of direct costs through 2023. Add 2024 construction and 2025 spending net of contractor credits for approximately C$28.79 billion through 2025. Including financing in the cash outlay while discounting unlevered flows would charge capital twice. Allocate early costs by gross spending shares and include forecast cleanup in 2026.",
        ),
        (
            "Revenue at risk",
            "The C$57.317 billion remaining performance obligation at December 2025 anchors contracted revenue. Allocate the tail by active service months and escalation. Assume 80% renewal revenue. Variable and spot charges enter separately. Increasing reservations at fixed throughput can displace premium spot sales. Actual settlement economics require revised pricing and contract details.",
        ),
        (
            "From EBITDA to cash",
            "Subtract the inflation-adjusted legacy operating margin and incremental sustaining investment. Apply 24.8% to positive incremental EBITDA less straight-line depreciation over 40 years. The tax basis and usable loss pools are uncertain. Annual cash ends in 2063 with zero residual value. At 8%, the sign depends on tax treatment.",
        ),
        (
            "Evidence",
            "TMC management reports 2020, 2022, 2023, 2025 and Q1 2026, 2025 financial statements pp. 19-20 and Interim Tariff 123. See docs/calibration.md for page references, assumptions and reproduction commands.",
        ),
    ],
)
n = pd.read_csv("outputs/national_results.csv")
n = n[(n.sigma == 1) & (n.shock > 0)].copy()
n["Closure"] = n.mobile.map({True: "Mobile", False: "Specific"})
supplement(
    21,
    "A Canadian benchmark for welfare analysis",
    "Adapted from Statistics Canada, table 36-10-0478-01, Canada 2023, basic prices. This does not constitute an endorsement by Statistics Canada of this product. Shock is proportional productivity growth in crude and other pipelines. EV and CV are gains in C$ millions. Real wage is an index.",
    n.set_index("Closure")[["shock", "EV", "CV", "real_wage", "GDP_change_pct"]].round(
        6
    ),
    [
        (
            "From products to industries",
            "Allocate each product by its domestic production shares across five activities. Apply this bridge to imports too, so the synthetic industry mix of foreign supply mirrors domestic output. Retain inventory drawdowns. The 16-account matrix balances through residual household saving and a net payment to government.",
        ),
        (
            "Prices and quantities",
            "A CES value-added bundle combines capital and labour. Its unit cost and intermediate prices enter fixed cost shares. Divide resource cost by productivity, then add the net output levy. Equate this cost to CET revenue per unit. Armington substitution and export transformation elasticities equal two by assumption. Both endowments are fixed.",
        ),
        (
            "Welfare accounting",
            "With Cobb-Douglas demand, let Y be disposable spending and B the exact consumer index relative to world prices. EV = Y/B - Y0 and CV = Y - B times Y0 in world units. With fixed investment, public quantities and external balance, consumption bears the adjustment. GDP here excludes final product levies.",
        ),
        (
            "Interpretation",
            "A free productivity improvement releases inputs across the entire category. TMX used real resources and changed route constraints. Inferring its welfare contribution would require a dated investment path, route exposure, rent ownership and a capacity wedge. Adding owner NPV to EV would mix different experiments.",
        ),
    ],
)
c.save()
im = Image.new("RGB", (800, 1560), "white")
with pymupdf.open(path) as d:
    for j, p in enumerate(d):
        pix = p.get_pixmap(matrix=pymupdf.Matrix(0.32, 0.32))
        im.paste(
            Image.frombytes("RGB", (pix.width, pix.height), pix.samples),
            (200 * (j % 4), 260 * (j // 4)),
        )
im.save("outputs/pages.png")
