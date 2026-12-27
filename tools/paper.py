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
c.save()
im = Image.new("RGB", (800, 1040), "white")
with pymupdf.open(path) as d:
    for j, p in enumerate(d):
        pix = p.get_pixmap(matrix=pymupdf.Matrix(0.32, 0.32))
        im.paste(
            Image.frombytes("RGB", (pix.width, pix.height), pix.samples),
            (200 * (j % 4), 260 * (j // 4)),
        )
im.save("outputs/pages.png")
