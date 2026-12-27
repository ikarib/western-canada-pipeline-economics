"""Generate a two-page management brief from the empirical run."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import pymupdf
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

from pipeline_economics.finance import base, metrics, risk, summary

navy = "#12304A"
teal = "#007E78"
amber = "#BE6A24"
out = Path("outputs")
x = pd.read_csv(out / "monthly.csv", index_col=0, parse_dates=True)
a = x.loc["2022-05":"2024-04"].mean()
b = x.loc["2024-05":"2026-04"].mean()
e = pd.read_csv(out / "intervention.csv").iloc[1]
file = "reports/brief.pdf"
c = Canvas(file, pagesize=(612, 792))
title = "Economic Value of Expanded Western Canadian Crude Oil Market Access"
c.setTitle(title)


def line(y, s, size=11, bold=False, color=navy):
    font = "Helvetica-Bold" if bold else "Helvetica"
    c.setFillColor(color)
    c.setFont(font, size)
    for row in simpleSplit(s, font, size, 520):
        c.drawString(46, y, row)
        y -= size * 1.36
    return y


def page(i, name):
    line(
        749,
        "MARKET ACCESS     /     STRATEGY                                         WESTERN CANADA      0"
        + str(i),
        10,
        True,
        teal,
    )
    line(700, name, 24, True)
    line(
        32,
        "ECONOMICS     /     Research scenario     •     December 2026 vintage                                      "
        + str(i)
        + "  /  2",
        9,
        True,
        teal,
    )


page(1, title)
line(
    612,
    f"Across matched 24-month windows, the WTI discount to WCS measured as WTI minus WCS moved from US${a.Discount:.2f} to US${b.Discount:.2f}/bbl. Canadian crude exports rose by {b.Total - a.Total:,.0f} kb/d. Several shocks coincided with commercial service on 1 May 2024.".replace(
        "WTI discount to WCS measured as WTI minus WCS", "WCS discount to WTI"
    ),
    12,
)


def save(fig, ax, key, y):
    ax.axvline(pd.Timestamp("2024-05-01"), ls=":", color=amber)
    ax.grid(axis="y", alpha=0.2)
    ax.spines[:].set_visible(False)
    ax.legend(frameon=False, ncol=3, fontsize=9, loc="upper left")
    fig.tight_layout()
    fig.savefig(out / (key + ".png"), dpi=180)
    c.drawImage(str(out / (key + ".png")), 39, y, 532, 165)
    plt.close(fig)


fig, ax = plt.subplots(figsize=(8, 2.5))
ax.plot(x.Discount, color=teal, label="WTI less WCS    /    US$ per barrel")
ax.set_ylim(0, 55)
save(fig, ax, "basis", 384)
fig, ax = plt.subplots(figsize=(8, 2.5))
ax.plot(x.Capacity, color=navy, label="Available kb/d")
ax.plot(x.Flow, color=teal, label="Delivered kb/d")
r = ax.twinx()
r.spines[:].set_visible(False)
r.plot(x.Utilization, color=amber, alpha=0.65)
r.set_ylim(0, 180)
r.set_ylabel("Ratio (%)", color=amber)
ax.set_ylim(0, 1250)
save(fig, ax, "capacity", 209)
line(188, "How much can we attribute to TMX?", 15, True, teal)
line(
    166,
    f"The estimated short-run change is {e.beta:+.2f} US$/bbl (95% HAC interval {e.low:+.2f} to {e.high:+.2f}). Window sensitivity and the absence of an untreated comparison market limit attribution. Incremental national benefits remain unquantified.",
)
line(
    98,
    "Sources   Alberta Energy Prices and BVM settlement reports, EIA via FRED and CER throughput and export tables. Orange dots mark startup. Deliveries include products and may exceed reported capacity. Windows run May 2022 to April 2024 and May 2024 to April 2026.",
    9,
)
c.showPage()
page(2, "What would justify another 150 kb/d?")
m = metrics(base)
v = risk(base)
z = summary(v)
line(
    638,
    f"At C$9/bbl and 85% utilization, the illustrative project falls C${abs(m['NPV']):,.0f} million short of the required return. The model breaks even at C${m['toll']:.2f}/bbl with utilization unchanged, or {m['utilization']:.1%} utilization with the toll unchanged.",
    13,
)
fig, ax = plt.subplots(figsize=(8, 2.5))
ax.hist(v / 1000, bins=65, color=teal, label="Paths by owner NPV    /    C$ billion")
ax.axvline(0, color=amber)
ax.legend(frameon=False)
ax.spines[:].set_visible(False)
fig.tight_layout()
fig.savefig(out / "risk.png", dpi=180)
c.drawImage(str(out / "risk.png"), 39, 396, 532, 165)
line(371, "Downside under assumed risks", 15, True, teal)
line(
    348,
    f"Across 10,000 draws, {z.negative:.1%} of NPVs are negative. The central 90% spans C${z.p5 / 1000:.2f} to C${z.p95 / 1000:.2f} billion. Higher construction costs can delay service. A reservation floor cushions volume risk. These frequencies depend on assumed distributions.",
)
line(274, "Commercial recommendation", 15, True, teal)
line(
    251,
    "Defer sanction under this case. Seek binding shipper terms, stress renewal risk and compare debottlenecking costs. Reconcile any proposed charges to the CER settlement (C41001, 28 September 2026). A cost-of-service calculation alone cannot establish recoverability.",
)
h = pd.read_csv(out / "tmx_scenarios.csv", index_col=0).loc["reference"]
line(187, "TMX hindsight comparison", 15, True, teal)
line(
    165,
    f"Using TMC reports and a legacy pipeline baseline, estimated expansion NPV at end-2018 is -C${-h.retrospective_2018 / 1000:.2f} billion at 8% nominal. At end-2025, remaining incremental cash flows are worth C${h.forward_2025 / 1000:.2f} billion excluding sunk costs. Both depend on taxes and renewals. See methods, p. 20.",
    10,
)
line(
    103,
    "Hypothetical addition only. C$3.5 billion invested today, two idle years, 25 operating years, 65% committed floor, C$60 million annual operations and C$15 million maintenance, C$80 million closure. Real unlevered cash flows, 24% tax proxy and 7% discount rate.",
    10,
)
c.showPage()
c.save()
with pymupdf.open(file) as doc:
    for i, p in enumerate(doc):
        p.get_pixmap(matrix=pymupdf.Matrix(0.68, 0.68)).save(f"outputs/check{i}.png")
