# Economic Valuation of Western Canadian Crude Oil Pipeline Capacity Expansion

**How much does another barrel of market access buy?** This Python research application uses the Trans Mountain expansion to compare observed market changes, conditional price paths and retrospective and prospective owner returns. Working research release 0.1.0 by [Iskander Karibzhanov](https://github.com/ikarib), Calgary.

[Executive briefing](reports/brief.pdf) · [Methods and evidence](reports/methods.pdf) · [Technical interview guide](docs/interview_preparation.md) · [Evidence and limitations](docs/sources.md) · [Open work](ROADMAP.md)

## Findings from the 27 December 2026 extract

| Measure | May 2022 – April 2024 | May 2024 – April 2026 |
|---|---:|---:|
| WTI less WCS, US$/bbl | 19.54 | 12.86 |
| Trans Mountain deliveries, kb/d | 339 | 731 |
| Deliveries / available capacity, % | 102.63 | 83.10 |
| National crude exports, kb/d | 3,988 | 4,399 |
| Other destination share, % | 3.22 | 9.34 |

Equal-weighted monthly averages. Other has 17 and 23 reported months. Totals come independently from exports by type. Delivery ratios above 100% are retained for audit. [Sources and definitions](docs/sources.md).

**Attribution remains uncertain.** The raw narrowing of US$6.68/bbl shrinks to $2.79 using all months. A two-lag intervention regression estimates a conditional impact on the discount of −$0.69/bbl (95% HAC interval −$1.86 to +$0.47). The model allows persistent responses. It cannot identify the nationwide causal gain.

**What did the May 2017 decision look like?** At a nominal 8% hurdle the reconstructed investment case needs C$580m of annual incremental free cash over 30 operating years. Modelled NPV is +C$1.85bn under the assumed service mix and +C$0.21bn without spot revenue. The original issuer disclosed commitments and remaining cash spending. Internal forecasts and hurdle rates remain unobserved. [Sanction and corridor research note](docs/decision.md).

**Which capacity binds?** The Westridge experiment uses 2023 accepted bids and the average auction premium. With 10 kb/d more contestable space the model lowers the shadow value from C$5.51 to C$4.58/bbl while annual rent rises. Sufficient space eliminates scarcity. The 2023 welfare scenario omits investment costs and covers one access channel.

![Owner NPV and simulated Westridge rent](reports/decision.png)

**TMX owner economics depend on timing.** Reconstructed direct costs through 2025 are about C$28.79bn. Against continuing the legacy system, the model gives a 6.65% nominal IRR. At 8%, hindsight NPV at end-2018 is −C$3.87bn. The remaining incremental cash flows at end-2025 are worth +C$27.78bn excluding sunk costs. Contract renewals, tax and early cost timing are modelled. [Financial and national calibration](docs/calibration.md) · [Excel](reports/valuation.xlsx).

**National welfare requires a separate experiment.** With 2023 Statistics Canada supply and use, a hypothetical 2% productivity gain across crude and other pipelines yields C$172–178m of annual equivalent variation across two capital closures. This cannot establish TMX's welfare effect.

**A prospective investment requires its own test.** At 85% utilization a hypothetical 150 kb/d addition breaks even near C$10.52/bbl. The C$9 assumption gives NPV near −C$548 million at 7% real. This is a scenario for a new project. Median simulated real IRR is 5.44% across 10,000 paths.

![Executive dashboard](reports/overview.png)

## Launch the dashboard on a fresh clone

From the repository root with Python 3.12 and uv installed, run

```sh
uv sync
uv run streamlit run app.py
```

The app uses local outputs/monthly.csv first, then the versioned [historical snapshot](data/dashboard/). With neither present, it starts in synthetic mode. Use the sidebar to switch to a labelled demonstration at any time. Historical results and synthetic inputs remain separate. The optional regulatory document search requires a local PBO report.

### Streamlit Community Cloud

After pushing the reviewed changes, choose repository `ikarib/western-canada-pipeline-economics`, branch `main`, entry point `app.py` and **Python 3.12** under Advanced settings. [Deployment instructions](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) · [Dependency handling](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies). Keep uv.lock and pyproject.toml at the repository root. Existing apps tracking this branch can pick up the commit directly. Confirm the sidebar reads **Historical snapshot** and check the series end dates. No secrets, scheduled jobs or source downloads are required to show this vintage.

The snapshot is frozen. [Attribution](data/dashboard/NOTICE.md) · [Source URLs, retrieval times and SHA-256 checks](data/dashboard/manifest.json). The bundle contains public monthly market inputs, an intervention table, a conditional price path and forecast scores. The application derives spreads, utilization, concentration and rolling statistics from the inputs. The sample omits exchange rates, confidential imports, individual predictions and raw publications. Only the market series are observations. Model estimates and hypothetical scenarios retain their own interpretation.

Refresh locally in a clean checkout without manual prices after checking provider terms. Use the following commands.

```sh
uv run python -m pipeline_economics download --refresh
uv run --extra ml python -m pipeline_economics.snapshot --ml
uv run pytest
git diff -- data/dashboard
```

Review revised observations, attributions and dated findings before committing data/dashboard. The builder rejects unlisted price reports and manual overrides. The optional ML dependencies run on the build machine. The deployed app reads the scores. The full research run writes only local outputs and does not refresh the release.

## Reproduce historical results

Run from this directory with uv and Python 3.12. On this workstation the portable executable is one directory above the repo under tooling. PowerShell users can run `$env:Path = "$(Resolve-Path ../tooling);$env:Path"` if uv is absent and that folder exists.

```sh
uv sync
uv run python -m pipeline_economics download
uv run python -m pipeline_economics validate
uv run python -m pipeline_economics run-all
uv run pytest
uv run streamlit run app.py
```

To precompute optional demo CSVs after dependency installation, run `uv run python -m pipeline_economics run-all --demo`. Select the synthetic toggle if empirical files also exist. Demo output is isolated in data/synthetic. No paid service or proprietary model is used.

```sh
uv run python -c "from pipeline_economics.evidence import collect; collect()"
uv run --extra ml python -m pipeline_economics run-all --ml
uv run python tools/brief.py
uv run python tools/paper.py
uv run --with playwright python tools/capture.py
```

The last command uses installed Edge and loopback port 8537. Generate reports only after a complete empirical run with the supplied assumptions. Review dated narrative after refreshing. Use `download --refresh` to replace cached sources after archiving the current raw folder. Some sources can revise earlier releases. CI exercises synthetic inputs and the tracked historical snapshot. Tests requiring the report or observed files skip when absent.

## Architecture

The new decision experiments run independently with `uv run python -m pipeline_economics sanction` and `uv run python -m pipeline_economics corridor`. Append `--audit` to verify their CER exhibits. Rebuild the supplementary chart with `uv run python tools/decision_figure.py`. The PDF and workbook cover the earlier release. Use the research note, exported CSVs and interactive app for the new scenarios.

Run `uv run python -m pipeline_economics historical --audit` for page checks against seven issuer PDFs. Run `uv run python -m pipeline_economics calibrate` for the full national supply-use reconstruction (large download). Both models run from frozen inputs in the regular empirical workflow.

The [Excel owner model](reports/valuation.xlsx) opens independently. Change the amber assumptions to recalculate annual cash, cost recovery, IRR and hurdle sensitivities. The risk sheet is a fixed baseline export. Rebuilding the XLSX is optional and uses Node with @oai/artifact-tool available to `node tools/workbook.mjs`. Python and the dashboard work without that package. The dashboard download supplies the baseline workbook, while the CSV reflects the selected inputs.

After collecting the PBO report, run `uv run python -m pipeline_economics.evaluation`. Twenty hand-checked questions and three negative controls test local retrieval. Top-three page hit rate was 95%, mean reciprocal rank 0.875, first-page relevance 80% and literal answer support 90%. All three negatives returned no passages. A toll assumption question missed the relevant page and equity retrieval missed the requested figure. These are in-sample development checks for one public report. No generative model or external API receives queries.

```mermaid
flowchart LR
  A[Alberta / CER / Valet / EIA] --> B[Raw cache and provenance]
  B --> C[Monthly panel]
  C --> D[Intervention and forecasts]
  C --> E[Illustrative spatial allocation]
  F[Scenario assumptions] --> G[DCF, simulation and option]
  T[TMC accounts and tariff] --> V[Nominal TMX owner valuation] --> J
  FID[2017 issuer and shipper estimates] --> N[Sanction cash flow] --> J
  W[Westridge auctions] --> I
  H[Statistics Canada 2023 SAM] --> I[General equilibrium]
  D & E & G & I --> J[Research tables and Streamlit]
  K[PBO PDF] --> L[Local BM25 passages]
  L --> J
```

The flat modules in src/pipeline_economics keep each numerical problem independently testable. Inspect outputs/review.csv for measurement discrepancies, intervention.csv for all 36 specifications and predictions.csv for origin-level errors. Assumptions in configs/valuation.yaml concern new capacity only. For the CLI, output files in outputs are replaced on rerun. Run the ML variant last to retain its results.

## Citation and rights

Cite Karibzhanov (2026), *Economic Valuation of Western Canadian Crude Oil Pipeline Capacity Expansion*, version 0.1.0, with extraction date and commit. See CITATION.cff. Proposed MIT terms cover original software. Source data, reports, commercial benchmarks and third-party content remain subject to provider terms. Review figure permissions and author approval before release. No affiliation or endorsement implied.
