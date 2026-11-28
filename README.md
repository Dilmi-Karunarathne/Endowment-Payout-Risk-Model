# Endowment Planning & Risk Model

Updated: November 28, 2026 — **visible input/settings cards, three institutional profiles and seven-cohort automatic selection**. The principal research comparison remains $150M versus $3B; single-case simulations accept any positive starting endowment amount (USD millions). The application retains the original seven-page dashboard's colors, KPI cards, top control bar, light/dark theme, and charts while consolidating navigation to **four sections**.

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

In Streamlit Community Cloud, point the entrypoint at **`Final_v5/app.py`** (if keeping the folder name `Final_v5`). Upload `app.py`, `forward_model.py`, `analysis_helpers.py`, `requirements.txt`, `MODEL_GUIDE.md`, and the `data/` subfolders together. If a dependency import error occurs, check the complete traceback and the entrypoint and Python runtime settings before changing the investment calculations.

## Four sections

1. **Overview & inputs** — original-style top input bar, permanently visible editable additional-assumption cards, median endowment fan chart, key KPIs, and always-visible Model Guide and applied-settings summary at the end of the page.
2. **Portfolio analysis** — size-specific strategies, 70/30 benchmark, matched simulated outcomes, a downloadable live 1,000-path return comparison against historical strategy CAGR and observed university peer medians, historical portfolio return/volatility, *period-matched* actual university peer return bands (P25/P50/P75), forward asset allocation/liquidity drivers, and an optional direct $150M vs $3B view with normalized metrics.
3. **Payout risk** — four primary measures (unpaid payout, minimum liquidity buffer, real eligible principal erosion, institutional support gap). Additional terminal ES95 and cash-flow diagnostics live in an expander.
4. **Stress testing & policies** — baseline three-year-average spending versus a stress-only current-assets spending alternative; paired baseline/stress management response; optional comparison of the three size-specific strategies under 10% enrollment decline, higher inflation, or prolonged downturn. Transparent strategy ranking under a chosen objective, not a recommendation.

All inputs are for illustrative scenarios, not financial forecasts. The engine uses **1,000 paths by default**; 5,000 and 10,000 are available. Results are cached by all substantive parameters; the theme does not enter the simulation signature. Precomputed baseline 5,000-path summaries are retained as internal reference files only; there is no precomputed-results dashboard control, and they are not substituted for live user-selected simulations.

## Data and reporting conventions

- 17 asset return indexes, grouped into five investment categories, and six size-specific portfolios with a 70/30 benchmark. Small endowments: up to $500M; Large: above $500M.
- Forward returns and CPI are sampled jointly in complete four-quarter historical blocks under shared deterministic seeds.
- Historical portfolio tests use September 2011–August 2026 monthly net series. Their mean/volatility statistics should not be conflated with 2027–2031 simulation outcomes.
- The historical university peer return comparison uses size-specific institutional summary distributions over 1-, 3-, 5-, 10-, or 15-year periods **ending June 2025**. Peer *volatility* data are not available in this extract. Do not misrepresent the peer return ranges as a full benchmark for simulated portfolio risk.
- **All seven institutional size cohorts** are available for the numeric initial endowment input. The default research comparison uses **two distinct observed cohorts**: $150M draws institutional assumptions from $101M–$250M; $3B draws them from $1B–$5B. Both use the same selected percentile/profile and random seed, but each cohort has its own spending, budget, tuition, gift, and growth ratios. It does **not** identify the causal impact of endowment size alone.
- The enrollment scenario assumes a persistent 10% relative decline, 25% cost savings against lost tuition, and a request for 50% of remaining loss from the endowment. These are **provisional hypotheses**, not independently validated institutional estimates.
- Forward Optimized Annual target allocations are held at their August 2026 targets with liquid sleeve rebalancing. There is **no future annual optimization** in this version; calling these forward results fully reoptimized would be misleading.
- Net historical returns already account for normal trading costs; forward raw asset histories use explicit trade/sale cost mechanics. Management fees and private-asset cash flow timing are not fully modeled.

## Internal research data caution

The institutional-peer comparison file `data/institutional_benchmarks_2025.csv` is derived from an internal-use historical endowment comparison dataset. **Do not publish this package or its data in a public GitHub repository or a publicly accessible Streamlit deployment without source-owner permission.** Use a private repository and restricted app access. The model's code and public-market input files should also be reviewed before public release.

## Run checks

```bash
python -m pytest -q test_four_section_model.py test_forward_model.py
```

The optional headless interface smoke-test script checks that each page is runnable without a graphical Streamlit environment; it cannot verify pixel-perfect UI rendering. Save final 5,000-path research results after parameter sign-off and independent validation.

## Spending policy separation (Nov 28 revision)

- **Baseline:** scheduled payout uses the trailing three-year average and the existing 3%–5% beginning-assets collar. It is displayed as a fixed input (not a baseline selector).
- **Stress Testing & Policies:** select **Current-assets spending** to compare an alternative payout base against both the unchanged baseline and the unchanged stress. A 4% rate response is another exclusive stress-only choice.
- Enrollment stress never automatically creates an extra payout. An additional funded endowment draw is permitted **only** when the separate **Request extra enrollment support** policy response is selected. The operating-support gap can worsen even when no extra payout is made.

## Return-validation reading guide

Portfolio Analysis now displays and exports median 2027–2031 annualized **investment returns** from the run's chosen 1,000/5,000/10,000 Monte Carlo paths, alongside 2011–2026 historical strategy CAGR and observed institutional peer median/P25/P75 for a five-year window ending June 2025. Simulated P10–P90 is path-outcome dispersion—not a confidence interval. Different windows and methodologies mean return gaps are descriptive, **not** a statistically valid pass/fail calibration test. The institutional-profile inputs contain no independent expected investment-return targets. An annual optimized portfolio is not annually reoptimized in the forward engine.

## Flexible endowment size and research comparison (Nov 28 revision)

**Single-institution calculations accept any positive initial endowment amount (USD millions)** up to the UI's $1,000,000M protective input cap. The app automatically selects institutional assumptions by endowment size from all seven groups in the `All Cohorts` worksheet of the supplied benchmark workbook. The original $150M-versus-$3B reference comparison remains the default choice in Portfolio Analysis and is available in Stress Testing.

| Endowment size entered ($M) | Observed institutional cohort | Investment strategy family |
|---|---|---|
| <=50 | Under $50M | Small |
| >50 to 100 | $51M–$100M | Small |
| >100 to 250 | $101M–$250M | Small |
| >250 to 500 | $251M–$500M | Small |
| >500 to 1,000 | $501M–$1B | Large |
| >1,000 to 5,000 | $1B–$5B | Large |
| >5,000 | Over $5B | Large |

The workbook labels thresholds in rounded millions; the model applies continuous boundaries at $50M, $100M, $250M, $500M, $1B and $5B. These boundaries are documented rather than leaving gaps between the printed labels.

Source: `data/institutional_profiles.csv`, consisting of **7 cohorts × 2 institution types × 3 statistical profiles = 42 rows**, with 168 corresponding parameter sample-size entries. Base uses the median; Favorable/Unfavorable combine the appropriate direction of selected observed percentiles. The source's raw Low/High statistical rows remain internally for the composite profiles, but they are no longer separate top-level profile choices. Note that the spending rate remains at the cohort median under the composite profiles, since its desirability is outcome-dependent.

The $150M-versus-$3B **comparison is still about two representative institutional scenarios**, not a controlled experiment isolating starting endowment size. Portfolio starting allocations and institutional assumptions vary together. Historical university peer returns remain broad Small/Large series, not precisely matched to all seven institutional cohorts. Several size/type/parameter samples have fewer than 30 institutions; interpret cautiously.

**Interface layout:** The additional assumptions are editable in visible bordered cards immediately under the main input bar. The Model Guide and applied-settings table are always visible at the *bottom* of the Overview page rather than collapsed. The main bar has only institution, profile (Base/Favorable/Unfavorable), strategy, numeric starting endowment ($M), simulations and Run; the fixed three-year-average baseline rule is stated in a text line below it. The precomputed reference results control has been removed from the dashboard but the reference files are kept for internal validation.

## Run checks

```bash
python -m pytest -q
```

The included tests check seven-cohort input mapping, source assumptions, three-profile composition, payout policy isolation, return benchmarking and the original four-screen dashboard. Headless checks are not a pixel-perfect browser rendering test.
