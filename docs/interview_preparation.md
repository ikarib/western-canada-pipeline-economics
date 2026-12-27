# Interview preparation

## Market access and the valuation question

`Delta V = V(expanded network) - V(original network)`

### 1. What changed when TMX opened?

The expanded Trans Mountain system began commercial operations on 1 May 2024. Nameplate capacity rose from about 300 to 890 thousand barrels a day. The incremental 590 is an engineering comparison. An export gain of that size would require full use, no displacement from other routes and sufficient additional supply.

### 2. Who receives the benefit?

A constrained origin may obtain a higher price when a new outlet opens. Producers exposed to that price gain, domestic refiners can lose a feedstock advantage and pipeline owners earn contract cash flows. Foreign refiners may absorb some incidence. Each account needs its own boundary.

### 3. Which conclusion survives scrutiny?

The discount narrowed and deliveries increased. The point estimate becomes much smaller after accounting for persistence and other oil prices. A single opening coinciding with other market changes leaves the national welfare effect unresolved. I would make a financing decision conditional on shipper terms.

## Quality and location

`D = WTI - WCS = grade wedge + freight + scarcity + timing`

### 4. Why compare WCS with WTI?

WTI supplies a liquid North American reference. WCS represents a heavier sour blend with different yields and delivery geography. Comparing the two is useful for origin price exposure. A refinery comparing alternative feedstocks needs a landed, yield-adjusted value.

### 5. Why can the discount survive with spare capacity?

Sulphur removal consumes hydrogen. Heavy fractions require upgrading or sell at lower values. Even a competitive unconstrained route uses real transport services. The marginal complex refiner's capability and product crack spreads change the grade penalty over time.

### 6. How does this relate to published work?

The Energy Journal study Pipeline Capacity Rationing and Crude Oil Price Differentials (2020) motivates treating constrained access as a separate mechanism. The CER's 2026 pipeline review describes rail economics and contracting lags. A contemporaneous correlation between rail and discounts can therefore reflect common scarcity.

## Institutional shocks

`Effective capacity = engineering capacity - operational restrictions`

### 7. What makes 2018 informative?

A severe basis widening preceded Alberta's 2 December 2018 announcement of curtailment for January 2019. Quantity restrictions can relieve congestion by moving supply inward. Assigning the subsequent recovery solely to transportation investment would confuse two ways of relaxing the same constraint.

### 8. Which other disruptions matter?

The negative front-month WTI futures price on 20 April 2020 reflected exceptional storage and liquidity conditions. Monthly spot averages smooth this episode. Line 3 replacement restored US capacity in October 2021. Keystone shut down on 7 December 2022 and completed its restart on 29 December.

### 9. Could trade policy change the comparison?

Yes. The CER links the March 2025 throughput peak to possible diversion after US tariff announcements in February. A Gulf Coast outage or change in competing heavy supply also shifts destination bids. These events motivate sensitivity analysis. They are not individually controlled here.

## Measurement and coverage

`1 m3 = 6.28981077 bbl     /     CAD value = USD value x CAD per USD`

### 10. How is monthly WCS obtained?

The old provincial CSV covers early months. Alberta BVM reports supply WCS settlement observations from the newer page layout. The parser matches month, exchange rate and settlement on page one and gives the PDF priority. An aligned production month need not imply identical pricing days to WTI.

### 11. How are physical and price data joined?

Use the first day as a month key, retain incomplete rows and exclude the current month. The December 2026 extract has 203 price pairs ending November and 201 system observations ending September. Daily Valet quotes are averaged over reported days. No gaps are interpolated.

### 12. Why can measured utilization exceed one?

The numerator sums deliveries across products and points, while the denominator reports monthly available capacity. Line pack, measurement boundaries and operating assumptions can differ. Preserve negative accounting headroom for investigation. Do not enter it as negative feasible capacity in an optimizer.

## Observed market changes

`HHI(2) = s^2 + (1-s)^2     /     s = Other exports / total exports`

### 13. How large was the narrowing?

May 2022 through April 2024 averaged US$19.54 per barrel. The following 24 months averaged US$12.86. Using every available month gives 17.04 and 14.25. The contrast between these estimates shows how the high-discount starting period influences attribution.

### 14. Did the pipeline absorb traffic?

Average deliveries rose by about 392 kb/d to 731 kb/d in the matched windows. The delivery ratio fell from 102.63 to 83.10 percent. The combination is consistent with looser constraints. It cannot establish the willingness to pay for one more barrel of capacity.

### 15. Did export destinations change?

Total crude exports rose by 410 kb/d in these windows. The reported Other share averaged 3.22 then 9.34 percent over 17 and 23 available observations respectively. Confidentiality changes the sample. Two-group concentration can fall even if one individual overseas buyer dominates.

## Identification and inference

`D(t) = a + b Post(t) + g X(t) + sum_j f(j) D(t-j) + e(t)`

### 16. What identifies the intervention coefficient?

Conditional on past discounts, monthly seasonality, WTI changes and the Brent-WTI basis, the untreated process must remain stable. The treatment must be unanticipated and independent of residual demand shifts. This is demanding because anticipated congestion itself helps justify investment.

### 17. Why select two lags?

AIC and BIC both favor two over one through six on the same 197 rows. The lag-12 Ljung-Box p-value rises from 0.005 to 0.798. Breusch-Pagan still indicates unequal variance. Six-lag HAC covariance permits weak residual dependence but cannot repair omitted variables.

### 18. How precisely is the effect estimated?

The two-lag conditional impact is -0.69 USD/bbl with a 95 percent HAC interval of -1.86 to +0.47. This is an impact on the discount. The opposite sign applies to WCS holding WTI fixed. Inference ignores specification selection and common event risk.

## A conditional no-expansion path

`d(t) = b Post(t) + f(1)d(t-1) + f(2)d(t-2)`

### 19. How is the counterfactual constructed?

Subtract the untreated recurrence from the fitted treated recurrence, preserving realized shocks. Initialize the difference at zero before opening. WCS without expansion equals observed WCS plus d. Stable dynamics imply a limiting discount shift of b divided by one minus the sum of lag coefficients.

### 20. Why exclude contemporaneous throughput?

Expansion enables flows that can themselves affect prices. Conditioning on the realized flow could remove a causal pathway or induce selection through unobserved demand. WTI and Brent can also respond to Canadian flows. Holding them fixed defines a conditional exercise.

### 21. Would a synthetic control solve this?

A donor pool needs stable pre-event relationships and no spillovers. A competing heavy crude may reprice when Canadian exports reach the coast. Inspect lead coefficients, placebo openings and donor exposure before assigning weights. Here the May 2022 placebo and shifted dates are diagnostics only.

## Spatial equilibrium

`q(i) = min[K(i), max(0, (a(i) - c(i) - p) / b(i))]`

### 22. What objective generates these flows?

Integrate each inverse destination bid a minus b times flow, subtract linear route costs, then subtract the integral of inverse supply over total flow. Positive slopes in absolute value make this a concave program. A scalar clearing price replaces a high-dimensional nonlinear search.

### 23. What is the shadow price?

For a used route the destination bid less freight equals origin price plus a capacity multiplier. Complementarity sets that multiplier to zero with slack. At the upper bound, the positive excess netback is marginal value per barrel. Multiplying by flow gives scarcity rent, not incremental welfare.

### 24. How is the model calibrated?

Normalize price and quantity to common post-opening means of WCS and national heavy exports. Assume Midwest, Gulf, Pacific and rail shares of 53, 25, 19 and 3 percent. Set slope to reference origin price divided by elasticity magnitude times reference flow. These are assumed netback elasticities. Pacific capacity alone proxies the project.

## Producer accounts

`Delta R = Q0 Delta P + P0 Delta Q + Delta P Delta Q`

### 25. How is exposure handled?

Scale the revenue identity by a portfolio share, initially 40 percent. That assumes a representative mix across contracts. Integrated refiners, production sharing, fixed-price sales and hedging can materially change realized incidence. Estimate contract weights before extrapolating.

### 26. Why does surplus differ from sales?

With supply A times price to exponent e, integrating quantity over price gives producer surplus pQ divided by one plus e. Additional output incurs marginal cost. The implementation reports total model surplus while only portfolio revenue is scaled. Both exclude fixed investment costs.

### 27. How should transport expenditure enter?

A destination price less freight and any grade adjustment yields a netback before scarcity rents. The route model uses common-quality bids. Applying another WCS discount would duplicate the adjustment. A toll paid to a domestic operator contains transfers. Only real resource use belongs in consolidated costs.

## Tolls and regulatory risk

`RR = OPEX + depreciation + taxes + return x average rate base`

### 28. What return does the screen allow?

Use straight-line depreciation and average undepreciated assets. Gross up the real required return for a flat tax proxy. A full cost-of-service filing would separate debt interest and allowed equity return, recognize actual tax allowances and reconcile regulatory balances.

### 29. How are volumes billed?

A committed shipper reserves capacity and pays a floor in this example. Incremental barrels pay the same assumed unit toll above that floor. Actual firm and spot service may differ by destination, product, term and variable charges. The simplified schedule cannot recover those differences.

### 30. Which decision matters?

The CER records November 2023 preliminary approval for interim tolls starting in May 2024 under RH-002-2023. Settlement approval followed on 28 September 2026 in C41001. Confirm eligibility and cost allocation in the operative schedules before assigning any overrun to shippers.

## Cash flow and capital discipline

`NPV = -I + sum_t FCF(t) / (1+r)^t`

### 31. What investment is being priced?

The screen assumes a new 150 kb/d addition costing C$3.5 billion today. Two idle years precede 25 years of real cash flows. Annual operations and maintenance capital are C$60 million and C$15 million respectively. Closure costs C$80 million. No residual proceeds are assumed.

### 32. Why use unlevered cash flow?

Revenue less operating costs, cash taxes and investment measures cash available to all capital providers. Charging interest again against a blended hurdle double counts financing. Taxable earnings deduct depreciation. Losses receive no immediate credit or carryforward in this screen.

### 33. What changes the recommendation?

At 7 percent real, 85 percent utilization and C$9 per barrel, NPV is approximately negative C$548 million. IRR is 5.48 percent. Holding other assumptions fixed requires about C$10.52 per barrel. A higher charge could depress nominations, invalidating that partial derivative.

## Uncertainty and downside

`u(t) = clip[0.85 + 0.10 z(t), committed, 1]`

### 34. What is stochastic?

Each path draws independent standard normal cost, toll, operating and discount factors. Capex and toll follow lognormal multipliers with log scales 0.18 and 0.10. Operating log cost loads 0.04 on the cost factor and 0.12 on its own shock. An overrun shock above one adds a year.

### 35. What distinguishes demand risk?

A persistent utilization state has coefficient 0.8 and innovation scale 0.6, starting at zero. Its stationary variance is one. The billing floor truncates revenue losses and the physical ceiling truncates gains. A crude price simulation alone cannot recover this exposure.

### 36. How reliable are the quantiles?

At seed 42, the 10,000 draws give mean NPV of about negative C$577 million and bottom-five-percent mean near negative C$2.44 billion. The simulation standard error of the mean is C$8.6 million. This measures integration noise conditional on the chosen distributions.

## Timing under incomplete markets

`F(t) = max[S(t)-I, exp(-r) E(F(t+1) `

### 37. What does the option represent?

Management can commit to a fixed cost or wait up to five years and let the right expire. S is discounted operating value including closure. Immediate exercise equals the DCF by construction. This asset proxy does not directly map WTI into transportation revenue.

### 38. How is continuation estimated?

The lattice uses reciprocal up and down moves with annual volatility 20 percent, risk-free rate 3 percent and net carry 2 percent. A lognormal simulation uses the same carry. Quadratic regression on in-the-money training paths estimates continuation and a separate half evaluates the policy.

### 39. Why do the methods disagree?

The tree has only five steps and the regression restricts continuation curvature. Baseline values near C$404 and C$424 million are scenario illustrations. Incomplete hedging prevents inference of a unique market price. A missing year-one boundary means no exercise node in that grid.

## General equilibrium and distribution

`B = [(1-m) p^(1-s) + m w^(1-s)]^(1/(1-s))`

### 40. What closes the economy?

The 2023 Canadian benchmark fixes real public spending, investment, labour and the external deficit in world units. Household transfers and saving balance the budgets. Foreign prices anchor the numeraire. Compare sector-specific capital with a common rental rate under mobility.

### 41. How do supply and trade respond?

Fixed intermediate coefficients combine with Cobb-Douglas value added. The import composite B has elasticity s equal to two. A CET revenue index with transformation elasticity two allocates output. Differentiating both price indices gives conditional quantities. Log unknowns enforce positive solutions.

### 42. What does a productivity shock mean?

A two percent transport productivity increase scales down all input requirements per unit. A binding corridor expansion instead changes a capacity rent. The former affects every transport user. Statistics Canada table 36-10-0478-01 anchors flows. The shock is hypothetical and covers crude and other pipelines.

## Forecasts and the decision boundary

`MASE = mean absolute loss scaled by training random-walk loss`

### 43. Can machine learning win?

Quarterly expanding origins yield one-month RMSE of 2.39 for direct autoregression, 2.42 for XGBoost and 3.09 for the MLP. Elastic Net ranks first at twelve months in this run. The small overlapping sample makes a universal ranking implausible.

### 44. How is leakage limited?

At horizon h the final labeled training window ends h months before the last known month. Fit the scaler only to those windows. Forecast from the last twelve values. The exercise uses revised observations, so it may overstate performance achievable with publication delays.

### 45. How should the evidence guide sanction?

Verify nominations, financing terms, grade-specific marine bids and alternative egress. Use local document retrieval to find passages and check each effective date. An unsupported answer should be withheld. Separate owner return, exporter exposure and resident welfare before deciding whether to commit.

### 46. How does FinEvalKit inform governance?

Its public README separates retrieval, faithfulness and numeric tests. The local implementation uses BM25 and returns original passages. Check document, version, physical page, currency and quantity against a manual answer key. Measure recall at three and reciprocal rank separately from answer support. Missing evidence and obsolete decisions need explicit negative cases.

## Questions on the empirical extension

### 47. How can an asset with negative historical NPV be worth keeping?

Compare the decision dates. With 8% nominal discounting, including the build gives an end-2018 shortfall of C$3.87 billion. At end-2025 the direct construction draws are sunk. Remaining incremental cash has positive present value of C$27.78 billion against continued legacy service. Neither number identifies a fair equity price. A transaction would require a valuation of the full system and adjustments for liabilities.

### 48. Why use aggregate committed revenue instead of multiplying the tariff by all deliveries?

TMC reports remaining obligations on the committed book. Term, origin, delivery point and volume determine posted rates. Billing may survive temporary underutilization. Adding the full tariff to committed obligations would double count fixed charges. I estimate residual fee income separately and show a sensitivity to crowding out premium spot service. I would request the renewal schedule and mix of make-up barrels before relying on that sensitivity.

### 49. What did you actually calibrate?

Domestic make shares allocate products to industries. The supply-use accounts identify input intensities and benchmark expenditure shares. Factor payments and trade values then pin down calibrated shares at unit prices. A successful replication tests consistency. It says little about elasticities or the distribution of congestion rents. I vary capital mobility and substitution separately and report the external residual as an independent check.

## Five-minute presentation script

**0 to 1 minute**  Imagine we have to decide whether to commit to another increment of westbound capacity. I would start by asking who receives the next dollar. A producer wants an improved netback, a shipper wants competitive delivered cost, and a pipeline investor needs a contractual revenue stream. These measures may move in different directions. The May 2024 expansion offers an opportunity to test the difference. The nameplate addition was 590 thousand barrels a day. Let me show you what actually moved.

**1 to 2 minutes**  On the overview, the dotted line separates the two years before commercial service from the two years after, with the longer series shown for context. Deliveries increased by about 392 thousand barrels a day and export destinations shifted. WCS traded at a narrower discount. But notice how different the lead-up to opening looks from 2019. Moving the starting date alone changes our apparent benefit. The Canadian export series includes flows through every corridor, so we cannot assign the whole change to this asset.

**2 to 3 minutes**  I estimated a monthly intervention model. The benchmark includes persistence, global prices and seasonal effects. Adding a second lag addresses much of the serial dependence. The estimated immediate discount reduction is less than a dollar per barrel and the interval includes zero. I would ask for comparable heavy market quotes, refinery schedules and shipper data before making a stronger claim. There is another difficulty. Alternative heavy grades may themselves have repriced when Canadian producers gained access to international buyers.

**3 to 4 minutes**  Now switch to the allocation model. Restrict the Pacific route and the origin price falls until other routes and lower supply clear the market. The shadow price measures the gain from relaxing a binding limit. At the assumed reference allocation there is slack after expansion. Another increment has no static marginal value there. We can stress that result with supply growth. Even when producers gain, project cash flows still depend on billing. I get a 6.65% nominal IRR for TMX in hindsight using issuer accounts and projected renewals. The separate future addition needs a little over ten and a half Canadian dollars per barrel at assumed utilization.

**4 to 5 minutes**  I would defer an unconditional commitment under these assumptions. The next decision is how much to spend learning about firm reservations and lower-cost debottlenecking. Uncertainty creates a reason to wait if the opportunity survives. It also creates a cost if a competitor secures the demand first. I would take the option result as a prompt for that commercial discussion. Finally, for a public investment appraisal I would consolidate domestic transfers and model factor displacement. Both capital closures reproduce the 2023 Canadian accounts in the five-sector model. A two percent nationwide pipeline productivity shock yields about C$175 million of welfare. Translating TMX capacity into a credible corridor shock is still open.

## Fifteen-minute technical outline

- 0–2  Define estimands, investment dates and the marginal barrel.
- 2–4  Audit WCS production month, units, coverage and throughput ratios.
- 4–7  Show HAC, lag selection, placebo and the recursive path.
- 7–9  Derive complementarity and vary Pacific capacity.
- 9–11  Reconcile gross revenue, tolls, taxes and owner cash.
- 11–13  Compare tail risk, exercise policy and capital mobility.
- 13–15  Inspect forecast errors and a PBO citation. Close with evidence needed for sanction.

## Further discussion of the decision supplement

### 50. How can the 2017 sanction look attractive while the hindsight NPV is negative?

The May 2017 decision compares remaining costs with prospective service revenue conditional on financing. The later reconstruction values a different set of draws and operating dates. The C$6.2 billion cash estimate excluded spending already made by March. A controlled forecast-error decomposition would align dates and asset boundaries, then switch cost, commissioning, tariff and renewal assumptions one by one. Subtracting the headline NPVs confounds these effects.

### 51. Why is the auction premium an imperfect shadow price?

It averages accepted bids during apportionment. A bidder may pay above the marginal clearing value. I show half-premium sensitivity and distinguish awards from actual deliveries. The premium is an opportunity cost to a marginal shipper. Because the operator refunds collections through shipper credits, treating it as permanent pipeline profit would misstate incidence.

### 52. How can total rent rise as congestion eases?

At a binding limit, rent equals capacity times its shadow price. The derivative is the shadow price plus capacity times the derivative of that price. The first term can dominate locally. In the model a 10 kb/d increase does exactly that. Once the limit is slack the multiplier and scarcity rent vanish. The welfare gain includes resource reallocation and income changes, so adding rent to equivalent variation would double count.

### 53. Does refining the option tree change the exercise opportunities?

Annual rights are fixed while the number of within-year transitions rises. The staged policy compares full investment, waiting and partial exercise carrying a separate continuation claim. The coarse tree misses some relevant price states. I would report the sensitivity across grids and require evidence on incremental construction premiums before making a staging recommendation.
