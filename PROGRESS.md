# Validation record
1. Monthly pipeline, descriptive tables, synthetic demo and five dashboard views. Both tests passed after correcting the AppTest relative path. Matched 24-month discount averages 19.54 and 12.86 USD. Delivery ratios above unity require care. Alberta CSV ends in 2015, settlement PDFs extend the panel.
2. Three tests passed. Benchmark HAC interval spans zero. Structural quantities are proxy calibrated.
3. Four tests passed. Future screen NPV -548 million CAD. No validated historical tariff cash flows.
4. Six tests passed. Illustrative SAM balanced and homogeneity checked. Lattice and LSM differ with coarse steps and regression error.
5. Seven tests passed. At one month AR beat MLP on RMSE. PBO direct PDF works after publication mirror returned a non-PDF.
6. Local working release, 27 December 2026. Fifteen Streamlit views tested, Edge screenshot captured, 19-page illustrated working paper, two-page briefing, 46-question interview guide and formula workbook generated. Two lags preferred by AIC and BIC, discount impact -0.69 USD/bbl with interval spanning zero. CER rail whitespace normalized after a parser failure. StatsCan national production included. Monthly exposure, sequential forecast bands and exploratory loss comparisons exported. Retrieval hit 19 of 20 manually reviewed questions in the first three passages. Baseline cash flows reconciled exactly, Excel desktop not tested. Ruff clean and 11 local tests passed. Separate locked installation passed 9 offline tests with 2 source skips. Fresh downloads reproduced monthly.csv SHA256 61A3A6A6F2374DF5DE119F6149069EF58B3954A8505A9CB8CE94DF3A506A611F. See ROADMAP.md for outstanding empirical and publication work.

## Follow-up on 27 December 2026

- Phase 3. Verified seven TMC PDFs against page anchors and pinned hashes. Added historical owner scenarios, fee reconciliation, date-specific NPVs, dashboard controls and nominal Excel tabs. The sign changes between 6% and 8% and between pre-tax and proxy after-tax cash at 8%. Early draws and the legacy counterfactual remain estimated. Separate future-project risk analysis adds path IRRs and grouped Sobol indices. Construction dominates these assumed risks.
- Phase 4. Rebuilt the five-sector 2023 national table from Statistics Canada supply and use. Both closures reproduce the benchmark under three substitution elasticities. The 2% national pipeline productivity scenario yields C$172–178m in EV. No TMX-specific shock identified. The original artificial economy remains in demonstration mode.
- Phase 6. Revised the two-page briefing, 21-page methods paper, workbook and interview notes. Excel cached cash flows and both PV columns reconcile for all 46 years. Formula and style checks passed. Native Excel remains untested. The locked ML workflow completed. Local Ruff and 19 tests passed. See [calibration notes](docs/calibration.md) for sources and replication.

## Decision and corridor extension · 27 December 2026

- Phase 3. Verified the May 25 conditional decision manually after HTTP 403 on automated retrieval. Audited the original March estimate inside a later CER filing. The reference case yields +C$1.85bn at 8% with C$6.2bn pending. Route mix and costs remain assumptions. The combined stress yields −C$3.22bn.
- Phase 4. Added Westridge auction access, resource income and foreign remittances to the national model. Audited bid and premium observations. Reviewed 70 equilibria and both capital closures. Sufficient access eliminates rent. Gross EV depends materially on route substitution. The separate future-project lattice now supports staging and annual decisions with up to 104 transitions per year in the exported comparison.
- Phase 6. Added [research note](docs/decision.md), figure, dashboard controls and branch tests. Fixed a dashboard indentation error exposed by AppTest. Both new PDF audits, locked ML run, Ruff and 26 tests passed locally. Existing PDFs and XLSX retain their previous coverage. No deployment or publication.

## Fresh checkout startup

Streamlit now uses a deterministic synthetic market panel when no monthly CSV exists. Missing demo estimates are cached on demand. Historical panels take precedence and never use synthetic estimates. The fresh-checkout test visits all 15 pages with neither generated directory present. Verified the live overview on a temporary loopback server and passed 27 local tests. Older constant Brent spreads are absorbed by the regression intercept.

## Historical snapshot for Community Cloud

Bundled 203 monthly observations plus model summaries from the December 27 extraction. Local history takes precedence. No manual overrides, raw PDFs or FX series in the release. The builder checks source bytes and URLs. Verified the staged checkout without outputs or synthetic files in a temporary live server. All 30 local tests passed. No remote publishing or deployment performed.
