# Sources, interpretation and release checks

## Source register

[Catalogue](../data/metadata/sources.json) and [dictionary](../data/metadata/dictionary.csv). Raw files are local. Adjacent .meta files record UTC retrieval, server modification where provided and SHA-256. A modification header need not be a release date. This is a latest-vintage panel. No revision history is inferred.

- [Alberta Energy Prices](https://open.canada.ca/data/en/dataset/6dc97b50-5bbb-482d-8dd5-c9b23cd770dc) stops in April 2015 for CSV. The XLSX ended in August 2015. Economic Dashboard was inaccessible during retrieval. Use the CSV for early coverage and [Alberta BVM](https://www.alberta.ca/bitumen-valuation-methodology-components) settlement fields for the modern layout. The November 2026 value is 61.62 US$/bbl on page 1 of the 21 December report. This administrative benchmark proxy can differ from spot assessments. Copy the template to data/manual/wcs.csv for authorized monthly USD/bbl overrides. Keep its original vintage and license locally. Never distribute restricted data.
- [EIA WTI](https://fred.stlouisfed.org/series/MCOILWTICO) and [Brent](https://fred.stlouisfed.org/series/MCOILBRENTEU) via FRED. [Valet](https://www.bankofcanada.ca/valet/docs) FXUSDCAD begins in 2017. CAD = USD times CAD/USD. Multiply kb/d by days in month and 1,000 to obtain barrels.
- [CER deliveries](https://open.canada.ca/data/en/dataset/dc343c43-a592-4a27-8ee7-c77df56afb34) summed across Burnaby, Sumas and Westridge. Use available system capacity once. [CER exports](https://open.canada.ca/data/en/dataset/0b7bf4b3-423a-45d0-a92b-e69be0b81ce4) suppress some district values. No confidential cell is reconstructed. [Pipeline review](https://www.cer-rec.gc.ca/en/data-analysis/facilities-we-regulate/canadas-pipeline-system/2026/crude-oil/index.html) describes rail substitution.
- [PBO report](https://www.pbo-dpb.ca/en/publications/RP-2425-021-S--trans-mountain-pipeline-2024-report--reseau-pipelines-trans-mountain-rapport-2024) of 8 November 2024 predates the toll settlement. PDF page numbers in the tool are physical, counting the cover. The [FinEvalKit README](https://github.com/ikarib/FinEvalKit) informed separation of retrieval and numerical checks. No code or benchmark scores were imported.

## Institutional timeline

[Statistics Canada 25-10-0063-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=2510006301) supplies national crude oil production from January 2016 through October 2026. Divide monthly barrels by calendar days and 1,000. [CER rail exports](https://www.cer-rec.gc.ca/open/energy/canadian-crude-oil-exports-rail-monthly.csv) run from January 2012 through September 2026. Trim whitespace in month names and divide reported bbl/day by 1,000. These are contextual series. National crude output and exports differ in product coverage and can diverge due to stocks, domestic use and trade.

The portfolio table holds heavy exports fixed and multiplies the two-lag conditional price gap by an assumed 40% exposure. Daily USD is converted to monthly amounts using calendar days and to CAD using the monthly average FX. Complete years require twelve observations. Do not interpret this as observed receipts. Structural route scenarios allow quantities to move separately.

Forecast bands use the expanding 80th percentile of absolute errors with realized targets through the origin, after eight resolved errors. Coverage is descriptive with a small denominator. The paired squared-error loss test against the walk uses a constant regression with HAC bandwidth equal to the number of overlapping quarterly origins. Treat its t probabilities as exploratory. Regime splits refer to target dates.

Retrieval treats any listed physical page as relevant and verifies literal passage membership separately. The desired number appears among the candidate numbers in 12 of 13 numeric cases. This is an upper bound on extraction accuracy. The 2024 PBO publication has SHA-256 a7778c59dbff2de312a6ceeb4def836f1f1962d9fb82e20de1cebba27b99e50b in this run.

- [2018 bottleneck and 2 December curtailment announcement](https://www.cer-rec.gc.ca/en/data-analysis/energy-commodities/crude-oil-petroleum-products/report/archive/2018-western-canadian-crude/2018wstrncndncrd-eng.pdf) changed expectations for January 2019 deliveries.
- [20 April 2020](https://www.eia.gov/todayinenergy/detail.php?id=43495) negative WTI near-contract pricing reflected severe storage pressure.
- [October 2021 Line 3](https://apps.cer-rec.gc.ca/PPS/en/pipeline-profiles/enbridge-canadian-mainline) restored alternative capacity. [7–29 December 2022 Keystone interruption](https://www.cer-rec.gc.ca/en/data-analysis/energy-markets/market-snapshots/2023/market-snapshot-oil-throughputs-reach-record-high-2022.html) tightened access with partial restart during December.
- [CER profile](https://apps.cer-rec.gc.ca/PPS/en/pipeline-profiles/trans-mountain-expanded-system) documents 1 May 2024 commissioning and historical nameplate values. [CER market snapshot](https://www.cer-rec.gc.ca/en/data-analysis/energy-markets/market-snapshots/2025/market-snapshot-oil-pipeline-throughputs-for-2024-and-the-first-half-of-2025-remain-high.html) discusses possible diversion after February 2025 tariff announcements.
- [CER proceeding history and linked filings](https://www.cer-rec.gc.ca/en/applications-hearings/view-applications-projects/trans-mountain-application-interim-tolls/index.html) covers the 2013 negotiated methodology, preliminary November 2023 interim approval, RH-002-2023 and 28 September 2026 settlement approval C41001. The CER oversees interprovincial pipeline tolls and service. Obtain the effective tariff and schedules before treating any cost as recoverable. A negotiated methodology can allocate specific overruns to the owner while allowing other adjustments. The example assumes no automatic pass-through.
- [Pipeline Capacity Rationing and Crude Oil Price Differentials](https://doi.org/10.5547/01956574.41.1.wwal) motivates separating scarcity from grade.

## Limitations register

| Risk | Consequence | Next check |
|---|---|---|
|Publication lags and pricing windows|Forecasts are pseudo-real-time|Rebuild release vintages and compare trade-month quotes|
|Endogenous expansion and common shocks|Unstable intervention estimates|Refinery outages, heavy import substitutes, leads and donors|
|National heavy exports used as supply proxy|Illustrative incidence only|Estimate Western Canadian marketed volumes and contract exposures|
|Single constrained Pacific arc|Overstates capacity available to one grade|Account for competing products, batching and marine restrictions|
|Static annual project terms|No historical enterprise valuation|Reconcile capital draws and dated tariff schedules|
|Synthetic SAM|No Canadian welfare inference|Aggregate Statistics Canada supply-use tables to five sectors, bridge products to industries, allocate taxes, imports and margins, reconcile factor accounts and balance to national totals before solving|
|Nontraded option risk|No unique risk-neutral price|Calibrate risk premia and expiry, refine lattice and compare policies|
|Single report and keyword matching|Retrieval can miss a controlling order|Review authority, version, exact page and contradicting evidence|

## Reproduction checklist

1. Preserve uv.lock, source hashes and configuration. Record any overrides.
2. Validate the monthly grid and read coverage.csv, review.csv and the suppression counts.
3. Run tests and examine lag diagnostics. ADF rejects a unit root for this discount. KPSS reports 0.10 at its upper table boundary. An Engle-Granger rejection alone cannot establish stable cointegrating coefficients across breaks.
4. Reconcile DCF and Monte Carlo assumptions. Verify the SAM, numeraire change and external balance. Never sum producer revenue, operator NPV and household EV.
5. Rebuild PDFs and dashboard capture. Check every reported month, interval and unit before public release.
