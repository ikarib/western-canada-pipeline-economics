# Sanction, market access and the option to stage investment

[Financial code](../src/pipeline_economics/sanction.py) · [Corridor](../src/pipeline_economics/corridor.py) · [Equilibrium](../src/pipeline_economics/cge.py) · [National accounts and hindsight comparison](calibration.md)

![2017 investment sensitivity and annual Westridge access rents and equivalent variation](../reports/decision.png)

The left panel asks whether an investor would proceed given the remaining cash requirement in 2017. The right panel asks how households would benefit if a specific export bottleneck were relaxed in a static 2023 economy. Annual rent is a level, EV a change. Neither enters the owner NPV. The previously issued PDF and Excel materials cover the earlier hindsight and productivity exercises. This note and the application extend them.

## What could a decision maker know on 25 May 2017?

[Kinder Morgan's announcement](<https://ir.kindermorgan.com/news/news-details/2017/Kinder-Morgan-Inc-Makes-Final-Investment-Decision-on-Trans-Mountain-Expansion-Project/default.aspx>) made the investment conditional on closing the IPO. It reported C$7.4bn of project cost, C$6.2bn remaining cash at March 31, 707.5 kb/d committed on 15- and 20-year terms across 890 kb/d, and expected completion in December 2019. The offering covered a broader business. Its issue price cannot value the expansion on its own.

The [March 2017 CPCN estimate](<https://docs2.cer-rec.gc.ca/ll-eng/llisapi.dll/fetch/2000/90465/92835/552980/4301738/4369664/4369665/4475314/C30694-18_C28631-21_Refiled_Per_CER_Ruling_4_-_July_15_2024_PS_CPM-1.1%28c%29-Part_12_Part2_of_2_-_A9C5G5.pdf?nodeid=4475430&vernum=-2#page=83>) is a contemporaneous shipper document preserved inside a later regulatory filing. Physical PDF pages 83–84 reproduce report pages 6–7. Tables 1.0.1 and 1.0.2 and Figure 1.0.1 are the cost and fixed toll inputs. [The March 9 release](https://ir.kindermorgan.com/news/news-details/2017/Trans-Mountain-Completes-Final-Cost-Estimate-Review-with-Shippers-Maintains-Strong-Commercial-Support-for-Expansion-Project/default.aspx) confirms the commercial review. This reconstruction uses information available to the sponsor and shippers, without assuming every document was public at the IPO. Later revisions, eventual operation dates and retrospectively reported guidance are excluded. The current issuer web page was checked manually. Direct scripted access returned HTTP 403. The audit verifies the archived report, with chart values transcribed visually.

### Cost boundary and date arithmetic

CPCN total C$7,418.3m includes financing and a firm service fee credit. Its remaining estimate is C$6,833.2m. Page 106 reports a 7.025% financing allowance rate for 2016–19. It does not establish the owner's investment hurdle. Avoid double counting financing by taking the issuer's remaining **cash** estimate as the unlevered spending proxy. Do not infer sunk direct cash as C$7.4bn less C$6.2bn.

The annual forecast including financing gives 480 through 2016, then 958, 3,014, 2,618 and 348 million for 2017, 2018, 2019 and later. Deduct the March estimate of year-to-date cost (585.2 less 480) from 2017. Normalize the four remaining weights to 6,200. Place the tail in the first service year. No April–May ledger was available. Treat all March remaining cash as pending in the reference case. Deducting C$100m already spent raises NPV by about C$87m. Year-end flows use elapsed days from May 25 divided by 365.25. This convention understates the PV of intra-year draws. In a delay, only final spending follows service. The model allows no automatic revenue recovery of overruns.

### Commercial reconstruction

[Inputs and sources](../configs/sanction.yaml) separate disclosures and judgement. The model blends Edmonton fixed tolls over Kamloops, Burnaby, Westridge and Sumas with weights 5%, 15%, 60% and 20%. Assume half of firm volume receives the large-volume rate and three quarters takes the longer term. For example, Westridge fixed tolls range from C$5.26 to C$6.32 per barrel. Variable charges offset variable expense. Use 365 billing days and assume half of unreserved space sells at the short-term small-volume fixed rate. This is a proxy for spot service. Expired firm volume retains 50% of revenue. Unrenewed space remains idle. The gross 707.5 kb/d commitment exceeds the incremental 590 kb/d because it covers both lines.

In the first full year, 2020, modelled gross fixed-charge receipts are C$1,569.2m. Deduct C$350m of assumed system fixed cost, C$50m sustaining investment and C$150m after-tax cash forgone on the original system. Grow operating amounts by 2% annually. Charge 26% against positive expanded operating income after straight-line depreciation of remaining cash over 30 years. Omit pre-existing tax basis, financing, working capital changes and net retirement value. A 30-year revenue horizon and these costs, renewal rates and tax rules are analyst choices. No confidential shipper book or internal investment case was obtained.

|Assumption|NPV on 25 May 2017, nominal C$bn|
|---|---:|
|Reference at 8%|1.852|
|6% / 10%|3.526 / 0.663|
|No spot revenue|0.209|
|No firm renewal|0.557|
|Two years late|0.860|
|30% cost increase|0.399|
|Delay and overrun, no spot or renewals|−3.224|

The reference annual IRR is 11.49%. Suppress it when operating flows change sign after the first full year or a root is unbracketed. The more defensible commercial question is how much cash is required. Discounted build costs of C$5,340m divided by the deferred 30-year annuity factor require **C$579.55m of level annual incremental free cash** at 8%, after operating costs and tax and before deducting the build. This threshold requires no route mix. None of these deterministic scenarios assigns a probability to permit delays or IPO failure. Differences from the end-2018 hindsight analysis also reflect different dates, horizons, tax bases and sunk costs.

## Allocating scarce Westridge export rights

[Trans Mountain's reissued response of 19 November 2024](https://docs2.cer-rec.gc.ca/ll-eng/llisapi.dll/Open/4504248#page=39), pp. 39–43, gives 2023 bids of 55,583 b/d, accepted bids of 27,408 b/d and a volume-weighted premium of C$5.51/bbl. Premiums were refunded through shipper credits. The average accepted bid is an imperfect proxy for a marginal shadow price in a discriminatory auction. Accepted awards proxy effective scarce access. They need not equal physical deliveries or engineering capacity. Annual aggregation misses simultaneous slack and constrained months. The [CER overview](https://www.cer-rec.gc.ca/en/data-analysis/facilities-we-regulate/canadas-pipeline-system/2026/crude-oil/) gives 79 kb/d formerly set aside and 630 kb/d potential post-expansion marine access. The 551 kb/d difference is an upper stress on available rights. The experiment never assigns that difference to actual auction sales. Firm shipments and other routes stay in the residual bundle.

### Calibration and solver

1. Value the auction tranche using the 2023 mean of monthly WCS times CAD/USD, C$79.5935 per barrel. This is a heavy-crude origin value proxy, with no observed cargo mix. A flow q in kb/d at premium λ creates annual rent R = 0.365 q λ in C$ millions. The benchmark gives C$55.12m.
2. Split R out of extraction export receipts and capital income in the [2023 SAM](calibration.md). Rights owners receive the difference between gross and net receipts. This incidence convention is modelled. The other new account is a fixed domestic natural resource receiving 30% of remaining extraction capital income by assumption. Cobb-Douglas combines this factor with the original labour-capital CES composite. If the resource share of value added is h, fixed supply implies resource rent per unit equals the composite price times relative extraction output raised to 1/(1−h). Non-resource capital remains either specific or mobile.
3. Write P for the gross barrel price, E for benchmark gross extraction exports and q₀ for initial access. The net share is s = 0.365 q₀(P−λ₀)/(E−R₀). Normalize net receipts by z = (P−λ)/(P−λ₀). The inner CET index is J = [1−s+s z^(1+η)]^(1/(1+η)). Given relative outer export volume B, conditional demand for rights is q = B q₀ (z/J)^η. Remaining export earnings equal B(E−R₀)(1−s)J^(−η). Feed J into the outer domestic/export transformation. Other production and demand equations clear jointly. Export statistics include rights income while extraction output in this version is measured net of rights.
4. Solve first with λ = 0. If demand exceeds K, add log z as an unknown and impose q/K = 1. Check λ ≥ 0, K ≥ q and λ(K−q) = 0. Failure of accounting or equilibrium checks raises an error. A slack constraint has zero marginal value until it binds again.
5. The household receives (1−f)R. Remit fR abroad. Fix foreign saving at the initial trade deficit plus fR₀ and adjust private saving at calibration. The external check requires imports less gross exports plus fR to equal this amount. When rents disappear, a higher initial foreign share can increase domestic EV because fewer payments leave the country.

### Interpretation

At the assumed η = 25, 10 kb/d more access lowers the specific-capital shadow from C$5.51 to C$4.58/bbl. Rent rises to C$62.49m while EV rises C$18.29m. Higher volume initially outweighs the lower premium. Once additional access exceeds about 133 kb/d, the reference constraint becomes slack. Flow settles near 160 kb/d. Further capacity yields no additional benefit at these prices.

|Gross annual EV in C$2023 millions at the upper access stress|Specific capital|Mobile capital|
|---|---:|---:|
|Reference|97.50|87.34|
|η = 10|25.11|19.63|
|η = 40|253.43|233.46|
|Half the assumed initial premium|16.32|13.32|
|Half foreign rights ownership|125.13|115.05|

The high route elasticity represents diversion among similar outlets. It is a stress parameter. Bids at a nonzero clearing premium do not identify the zero-price demand curve. The model folds gas and other crude into residual extraction exports. More granular estimates require cargo movements, a bid stack, alternative delivered netbacks and actual ownership. No construction resource cost, marine externalities, induced capacity investment or national permanent income effect is included. Treat these results as gross annual comparative statics. Do not add them to toll revenue, producer gains, the national productivity exercise or the investment NPV.

## Separate prospective decision

For the hypothetical 150 kb/d increment, a recombining tree now permits waiting, full construction, a first half at 45% of full cost or letting rights expire. The second half costs a further 65% and can first be exercised at the next annual date. Both halves receive half the operating value. Backward induction tracks a separate continuation claim for the second stage. Annual decision dates remain fixed as transitions are refined. Zero is available at expiry. The tradable proxy uses 3% discounting, 2% carry and 20% volatility. An optional 10% or 20% operating value haircut stresses unhedgeable losses without assigning an arbitrage price to them.

At 52 transitions per year flexibility is worth C$431.65m, including C$12.85m from staging relative to full-only exercise. At 104 these become C$431.73m and C$12.45m. Both favour waiting. Coarse annual transitions imply a C$32.84m staging premium. The difference illustrates exercise-boundary discretization error.

## Replicate

    uv run python -m pipeline_economics sanction --audit
    uv run python -m pipeline_economics corridor --audit
    uv run python tools/decision_figure.py
    uv run pytest

Omit --audit to use only the frozen parameters. The audits check two document hashes and selected page anchors. Review the underlying tables manually for interpretation. The regular empirical run-all also writes sanction_cash.csv, sanction_cases.csv, corridor_sam.csv, corridor.csv, corridor_specific.csv, corridor_mobile.csv and stage_grid.csv in outputs. The full ML variant preserves the neural forecast comparison. In Streamlit choose Financial valuation → May 2017 sanction or CGE analysis → Westridge access.
