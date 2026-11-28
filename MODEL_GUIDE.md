# Model Guide — Endowment Planning & Risk

## Purpose

Assess how investment selection interacts with five-year annual payouts, institutional support targets, liquidity and preservation of real wealth. All results are model scenarios, not investment advice.

## Model inputs

- Institution: Private/Public.
- Institutional profile (visible): **Base, Favorable or Unfavorable**. The source Low/High (P25/P75) values are internal inputs used for the composite profiles. Favorable/Unfavorable take the appropriate observed percentile direction for expenses, gifts, enrollment and other inputs. The spending rate remains the cohort median for these composite profiles because higher spending has ambiguous effects on sustainability and immediate funding.
- Enter **any positive initial endowment amount in USD millions**; its institutional assumptions are loaded automatically from the seven source cohorts. The **reference research comparison** remains $150M ($101M–$250M cohort, Small strategy) versus $3B ($1B–$5B cohort, Large strategy).
- 1,000 default or 5,000/10,000 matched Monte Carlo paths; fixed seed.
- Spending: baseline uses the trailing three-year average with a 3%–5% payout collar. The current-assets spending base is available only as a separately selected stress policy response. The input spending rate may be overridden.
- Funding: asset-sale deadline, protected cash reserve, new restricted gifts, capital calls, eligible asset sales and sales costs.

## How the projection works

1. Choose starting weights by endowment size and investment strategy.
2. Draw matched joint quarterly asset returns and CPI in four-quarter blocks from complete historical quarters.
3. Rebalance saleable investment sleeves according to strategy; keep the latest August 2026 optimized targets frozen for forward analysis.
4. Update two investment pools: assets eligible for payout and newly restricted gift assets.
5. Calculate scheduled baseline distributions from the trailing three-year average and collar. Under a selected stress response only, calculate distributions using current assets instead.
6. Determine actual payouts using cash-first funding, reserves, eligible asset sales and capital-call obligations.
7. Update ending wealth and check path-year asset accounting.
8. Compute median real wealth, distribution reliability, cash liquidity, principal erosion, support gaps and terminal downside loss.

## Main risk measures

- **Any unpaid planned payout:** probability of at least one path-year where actual distribution is below scheduled payout.
- **Median minimum liquidity buffer:** median across paths of their minimum annual ratio of qualifying liquid assets to scheduled funding needs.
- **Real payout-eligible principal erosion:** percentage of paths where inflation-adjusted payout-eligible assets fall below initial principal in *any* of five years.
- **Any institutional support gap:** probability that paid endowment support does not meet the distinct institutional operating-support target at least once. It is not an unpaid scheduled payout.
- **Purchasing-power ES95:** mean fractional terminal real principal loss in the worst 5% of paths. It is not an annual payout shortfall.

## Historical comparability

The Portfolio Analysis page has a live downloadable 1,000/5,000/10,000-path table comparing simulated median investment CAGR and P10–P90 path outcomes against historical strategy CAGR and observed university peer medians. These are different periods, not a formal out-of-sample validation. The institutional profiles contain operating assumptions, not independent portfolio expected-return targets.

The historical observed endowment peer comparison pools broader Small and Large size bands rather than matching the exact seven institutional cohorts; conclusions must be qualified. The portfolio historical backtest covers September 2011–August 2026 and reports net annualized returns, annualized monthly volatility, and maximum peak-to-trough drawdown. Historical institutional peer distributions cover fiscal windows ending June 2025 and are summarized by size, horizon, P25/median/P75. The model displays these comparisons in separate views from the forward 2027–2031 Monte Carlo projections, because these periods and methodologies are not interchangeable. Historical institutional peer volatility is not supplied in the current peer extract.

## Portfolio and endowment-size analysis

The model compares three size-appropriate portfolios and the 70/30 global equity/US bond benchmark. A separate optional view compares $150M and $3B using Static Policy and Optimized Annual for each size; percentage, ratios and per-$100M payouts are used to avoid confusing wealth scale with performance. Each initial wealth case draws its own observed cohort-specific institutional ratio set (Private or Public and P25/median/P75), rather than holding operating ratios fixed. Thus, this is a comparison of two representative cohort scenarios, **not** a causal test of size alone. The Public $1B–$5B sample includes metrics with fewer than 30 institutions.

## Stress scenarios and responses

- Higher inflation and rates.
- Prolonged market downturn and liquidity pressure.
- A 10% persistent enrollment decline relative to the baseline, with default 25% offset from cost savings and 50% of the remaining tuition-related gap requested from endowment support. A current-assets spending base and a 4% spending-rate response are also stress-only experiments. Only a specific selected enrollment support response seeks an additional endowment draw; otherwise the stress raises the institutional-support target without changing the planned payout.

In the strategy stress comparison, all three size-specific strategies are assessed under identical sampled market draws. A user-selected illustrative objective ranks portfolios by payout reliability plus liquidity, highest real wealth, or lowest terminal ES95. The ranking is conditional on assumptions and is not an investment recommendation.

## Research limitations

- Provisional enrollment/operating response assumptions require institutional validation.
- The historical annual optimization procedure is **not** repeated during the 2027–2031 forward projection; targets from August 2026 are used.
- Forward quarterly asset/CPI observations include only complete quarters, a shorter common sample than the full portfolio backtest.
- Transaction costs, time-to-cash and private-asset commitment proxies require review before use as final research results.
- Historical net strategy return is not the same as forward simulated portfolio net return; fees and sampling periods differ.
- The peer benchmark extract is licensed/restricted for internal research and must not be published in open-access code or applications.
- All values must be independently reviewed before presentation as validated findings.

## Baseline payout rule versus current-assets policy

The baseline spending base is always the trailing three-year average. If a user selects **Current-assets spending** on the Stress Testing & Policies page, the dashboard runs (1) unchanged baseline, (2) unchanged stress, and (3) the stress with current-assets spending; all use the same seed. Scheduled distributions retain the 3%–5% beginning-assets payout collar. Additional enrollment-support funding is a distinct response, not bundled with the current-assets rule.

## Institutional assumptions: seven source cohorts and two reference comparison cases

The FY2020–FY2024 `All Cohorts` worksheet of the supplied institutional benchmark workbook is the basis for *all* institutional parameters. It provides 25th percentile, median and 75th percentile observations for each institution type. All seven cohorts are included for numeric starting endowments. Cohort 3 ($101M–$250M) is used for the $150M reference case, and Cohort 6 ($1B–$5B) for the $3B reference case. Each scenario uses its own observed expense/endowment, spending, support, tuition, gift and growth parameters. The year-1 expense amount is computed by scaling the *appropriate cohort's* expense/endowment ratio to the chosen initial endowment. These are representative cohort ratios, not forecasts for a named institution.

The institution counts are preserved in `data/institutional_profile_sample_sizes.csv`; some public $1B–$5B estimates have fewer than 30 observed institutions. The annual net tuition growth input is the observed cohort-level CAGR; the more detailed enrollment/discount-rate adjustment formula from the benchmark guide is not yet implemented in forward baseline growth calculations. Enrollment-related emergency support remains limited to policy-response tests.

The **Stress Testing & Policies** page has a **Compare $150M and $3B cohorts under the same stress** analysis scope. It holds institution type, profile percentile, Monte Carlo seed, strategy *family*, stress and policy response common, while each cohort uses its own institutional parameters and size-specific investment weights. The comparison normalizes wealth, payouts and gaps by starting wealth to avoid scale distortion.

## Always-visible interface cards

- **Additional assumptions:** editable spending-rate override, liquidity reserve, asset-sale deadline and Monte Carlo seed are presented in visible bordered control cards, not inside a collapsible expander. Enrollment-loss inputs are visible as a separate card on the stress-testing page.
- **Model guide and applied settings:** displayed as full-width bordered cards at the end of the Overview page; applied settings are also visible at the bottom of the other sections. They are not collapsible.
- **Precomputed 5,000-path reference results:** removed from user-facing pages. Internal snapshot data are retained for methodological checking, never silently substituted for a fresh analysis.
- **Baseline payout scope:** the endowment spending rule and liquidity conditions determine planned and actual payout. University tuition and operating budget are secondary inputs for support-gap comparison and optional enrollment stress, not primary inputs to baseline payouts.
