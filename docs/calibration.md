# Two economic questions with different units

The [decision supplement](decision.md) adds a May 2017 information set, a constrained export route and staged investment. This page describes the hindsight valuation and the separate nationwide experiment.

**Is the expansion valuable to its owner?** The owner comparison uses nominal after-tax incremental cash in C$ millions. **How would Canada gain from more efficient pipeline services?** The second experiment uses a 2023 national production network and a hypothetical productivity change. Its welfare metric values a single year's consumption at benchmark prices. Adding these answers would combine different interventions, units and beneficiaries.

## Reproduction

From the repository root run

    uv run python -m pipeline_economics historical --audit
    uv run python -m pipeline_economics calibrate
    uv run pytest

The first command verifies SHA-256 and checks selected text on physical PDF pages against [the issuer inventory](../data/metadata/financial_vintage.csv). Page anchors detect changes, while interpretation and transcription remain manual. Omit --audit for offline valuation. The second downloads the [large Canadian archive](https://www150.statcan.gc.ca/n1/tbl/csv/36100478-eng.zip) once, streams Canada 2023 and compares the reaggregation with [the frozen table](../data/metadata/canada2023.csv). Use --refresh on either command to obtain fresh source files. Check [the archive vintage](../data/metadata/sut_vintage.json) before accepting revisions. Standard empirical run-all uses the bundled calibration and financial inputs. The synthetic demo stays separate.

## Incremental owner cash

[Inputs](../configs/history.yaml) and [model](../src/pipeline_economics/history.py) use end-of-year timing. The earliest date is a valuation convention. Information published after both valuation dates enters the reconstruction. This cannot measure a 2018 purchaser's expected return, original sanction economics, the entire system's sale value or realised equity performance.

|Source and physical pages|Use in model|
|---|---|
|[2020 management report](https://docs.transmountain.com/TMC-12.31.20-Management-Report-Final.pdf?mtime=20210430190814) 3, 9|Gross cumulative C$6.1bn and 2019–20 gross draws determine relative weights only. Consolidate earlier expenditure in 2018.|
|[2022 management report](https://docs.transmountain.com/TMC-12.31.22-Management-Report-Final.pdf) 10, 16 and [2023 report](https://docs.transmountain.com/Corporate-Reports/TMC-12.31.23-Management-Report-V7-final.pdf) 3, 5, 10|Subtract 2021–23 direct draws from rounded 27,200 to allocate 5,424.606 to earlier years. Separate 4,400 financing. Benchmark legacy EBITDA 189.203 and existing system capital 108.513.|
|[2025 management report](https://docs.transmountain.com/Corporate-Reports/TMC-12.31.25-Management-Report-Final_EN.pdf) 5–7, 10|2024 direct 1,379 and carrying 785. 2025 gross 336 less credits 122. Approximate cumulative direct 28,793 or 33,978 with carrying charges. EBITDA 1,346 and 2,310 for 2024 and 2025. Reinvestment includes software.|
|[2025 accounts](https://docs.transmountain.com/Corporate-Reports/TMC-12.31.25-Financial-Statements-Final_EN.pdf) 14, 19–20, 23|Firm revenue 1,514 and 2,584. Variable and uncommitted revenue 321 and 318. Regulatory adjustments −17 and 36. Ancillary income 64 and 66. Keep the signs in reported earnings. Remaining obligations 57,317 at year end.|
|[Q1 2026 report](https://docs.transmountain.com/Corporate-Reports/TMC-03.31.26-Management-Report-Final_EN.pdf) 5, 10|Scenario uses 787.5 kb/d midpoint, 170 sustaining and 300 cleanup. All are prospective. Final construction cost remains open.|
|[Interim Tariff 123](https://docs.transmountain.com/Tolls-and-Tariffs/Interim-Tariff-No.-123.pdf) 1–6|Effective 1 May 2026, Edmonton to Westridge tank-metered heavy. Add variable 5.1274 C$/m³ to each fixed rate and divide by 6.28981 bbl/m³. Spot C$14.06/bbl versus C$10.84 for 20 years at least 75 kb/d. Excludes losses and terminal extras.|

### Contract mechanics

Approximately 80% reserved, 15- and 20-year take-or-pay contracts with make-up provisions. A barrel of unused capacity can still earn fixed revenue. Recognition and collection may differ. Use 2,606, 2,623, 2,696, 2,756 and 2,825 in 2026–30. Allocate the 43,811 balance proportionally to active contract months weighted by 2.5% annual escalation. Assume 20% short and 80% long cohorts with four active months in their final years 2039 and 2044. Replace expired revenue at 80% of the escalated 2030 run rate. Neither the split nor renewal rate is observed.

Avoid adding a full tariff to already contracted revenue. Deflate the proxy spot fixed rate one year and deduct its value on 32 kb/d from 2025 fee revenue. Divide the remainder by throughput of 761 kb/d times 365 days. Apply that blended residual to future physical barrels with 2% inflation. Add escalated spot fixed charges only on throughput above reservations. This proxy misses actual route mix, seasonal timing, make-up rights and unused space reallocation. Assume 90% physical utilization from 2027. Hold ancillary revenue and operating costs constant in real terms. Future regulatory adjustments are zero.

The [CER record for RH-002-2023](https://www.cer-rec.gc.ca/en/applications-hearings/view-applications-projects/trans-mountain-application-interim-tolls/index.html) records settlement approval on 28 September 2026. [TMC's announcement](https://www.newsfile-prod.tmx.cloud/release/316534/Canada-Energy-Regulator-Approves-Settlement-for-Trans-Mountain-Pipeline-System) motivates 90% reservations from 2027 as a sensitivity. Price the extra block at the escalated firm run rate and deduct displaced premium spot service. The lower NPV follows from this pricing assumption. It cannot establish the settlement's realised effect. No separate optimization investments enter this case.

### Discounting

Subtract indexed legacy EBITDA from system EBITDA from 2024. Deduct the difference between expanded and indexed legacy reinvestment. Subtract direct construction and positive taxable margin times 24.8%. Taxable margin equals incremental EBITDA less 1/40 of the observed direct build annually from 2024 to 2063. This stylized tax shield ignores actual capital cost allowance classes, asset commissioning detail and use of consolidated tax losses. Working capital changes, terminal proceeds and net retirement costs default to zero. The unlevered appraisal excludes acquisition price, debt service and financial carrying charges.

Sum discounted cash from 2018 inclusive for the retrospective case and from 2026 for the end-2025 operating case. At 8% nominal, retrospective NPV moves from +C$0.32bn before tax to −C$3.87bn after the tax proxy. Moving the early spending allocation a year earlier or later gives −4.26 or −3.50 billion. Losing renewal revenue gives −8.59 billion. These are one-at-a-time sensitivities. The baseline forward +C$27.78bn omits sunk outlays. Inspect outputs/tmx_annual.csv, tmx_scenarios.csv and tmx_tariffs.csv. The workbook Disclosures tab includes both transcribed and Python-projected inputs. TMX recomputes taxes and present values. Rebuild with Python to change underlying cohort allocations.

## Risk of the hypothetical 150 kb/d project

This is the real-dollar future addition from configs/valuation.yaml. In outputs/risk_paths.csv each simulated NPV has its own discount rate. Forty vectorized bisections solve for IRR on [−95%, 1,000%] only when post-build net flows are nonnegative and the root is bracketed. Other paths retain NPV and a missing IRR. Check the denominator in risk_returns.csv. All 10,000 baseline paths qualify. The median real IRR is 5.44% and 24.52% clear the sampled hurdle.

For outputs/sobol.csv generate two independent input matrices A and B. Replace one driver group in A with its counterpart in B to form C. Jansen total effects use the mean squared difference between outputs A and C divided by twice the pooled variance. First-order effects subtract the analogous B versus C ratio from one. Treat all annual demand innovations as one group. The build shock affects expenditure, operating cost and delay jointly. Its estimated total effect is 0.586, compared with 0.219 for the discount rate. Sampling noise can place a first-order estimate above its total effect. The distributions are scenario choices, so these shares do not estimate historical risk attribution.

## National equilibrium

Adapted from Statistics Canada, [table 36-10-0478-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3610047801), Canada 2023, released 5 November 2026 under the [open licence](https://www.statcan.gc.ca/en/terms-conditions/open-licence). This does not constitute an endorsement by Statistics Canada of this product.

[Aggregation](../src/pipeline_economics/national.py) works in basic prices and converts thousands to millions. BS211 covers oil and gas extraction, BS486A00 crude and other pipelines, BS324110 refineries, remaining BS31–33 manufacturing, and all other producers the residual sector. Exclude subtotals. Absent sparse entries count as zero, explicit missing values fail. For product p use the share of its domestic make produced in sector i to allocate each use and imports to i. Assign three products without domestic make to Rest. This assumption can misallocate imported products. Check all product balances before aggregating. Retain re-exports, household-serving nonprofits and signed inventory changes. Rounding discrepancies below C$0.1m per sector enter investment and net levies with the adjustments shown separately.

PRM5–6 supply labour compensation, PRM7–8 capital including mixed income and PRM1–4 indirect net levies. Gross output is C$5,227,611.615m including C$8,963.170m in pipelines. Output less intermediate consumption is C$2,794,068.803m in this accounting convention. The expenditure index omits final product taxes and differs from headline market-price GDP. The 16-account SAM records row receipts from payer columns. Household transfers finance public purchases net of levies. Private saving finances investment net of foreign saving. These residuals close accounts and do not estimate statutory household tax rates.

[Equilibrium](../src/pipeline_economics/cge.py) uses a normalized price aggregator
\(M_a(p,q;s)=[sp^a+(1-s)q^a]^{1/a}\), with geometric limit at zero. Cost shares at unit prices identify s. Use powers 1−σ for labour and capital, 1−η for domestic and imported goods, and 1+τ for domestic and exported output. Differentiation gives conditional demands and supplies. η and τ equal two by assumption. σ ranges from 0.6 to 1.4. Divide intermediate and factor requirements by productivity, maintaining the output tax share.

Solve zero profits, domestic goods clearing, full employment and aggregate or sectoral capital clearing by least squares in logs. World prices set the numeraire. Investment and public quantities and the external deficit in world units are fixed. External clearing follows by Walras' law and is independently checked. Normalize disposable spending Y and Cobb-Douglas CPI B in world units. EV = Y/B − Y₀ and CV = Y − BY₀ with positive numbers denoting gains.

A 2% productivity increase for the whole pipeline sector at σ = 1 gives EV of C$178.3m with specific capital and C$172.2m with mobile capital. Pipeline output rises 2.34% and 4.00% respectively. Mobility changes trade and tax wedges, so a larger sector response need not imply higher aggregate welfare. These comparative statics exclude construction costs. Translating route capacity into welfare requires a separately estimated capacity constraint, its rent recipients, substitution across routes, foreign ownership and the opportunity cost of construction. See outputs/national_sam.csv, national_io.csv, national_results.csv, specific.csv and mobile.csv.
