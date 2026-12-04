# Endowment Planning & Risk Model — Final 1,000-Path Validation Report
**Validation date:** November 30, 2026  
**Model source:** Research Updates, November 29, 2026, with added risk-comparison disclosures and tests  
**Research use:** Internal only — confidential historical endowment comparison inputs

## Executive determination

**Suitable to begin results analysis and prepare the final presentation, provided the forward annual-optimization limitation and unmatched historical-risk windows are disclosed.** The 1,000-path default is defensible for comparisons of median portfolio returns; it is *not* proof that all tail metrics or fine strategy-ranking differences are accurate. This is a computational and descriptive historical plausibility check, **not** independent certification of the investment strategy methodology.

The main research comparison remains **$150M versus $3B**, using the respective $101M–$250M and $1B–$5B institutional profiles and size-specific asset allocations. The interactive app may accept other positive endowment amounts and matches them to their corresponding source cohort.

### Validation performed

- **32 automated regression tests passed**, plus **8/8 headless Streamlit interface paths**; live browser rendering was not available in this environment.
- **16 baseline cases:** Private and Public × $150M/$3B × three size-specific strategies plus 70/30, at **1,000 paths and seed 42**.
- **40 additional seed cases:** eight Private/size/strategy portfolio combinations × five random seeds (`42, 7, 101, 2026, 31415`).
- **20 stress/policy cases** across four institutional cohorts, including tuition/enrollment, higher inflation/rates, downturn/liquidity, supplemental support and five-year spending alternatives.
- **Four 5,000-path cross-checks**, retained solely as an independent sample-size validation and not as required final presentation simulations.
- **30 liquidity-deadline sensitivity cases** for three large strategies and two sale deadlines, over five seeds.
- Independent checks of historical peer 5-year dates, sector asset allocation weights, planned/actual payout inequalities, cash-flow accounting, restricted gifts, five-year spending rates and cohort selection.

## 1. Investment-return plausibility

**Baseline: Private · Base · 1,000 paths · 2027–2031 · seed 42.** Investment CAGR is distinct from the growth of total endowment wealth after gifts, withdrawals and inflation.

| Size | Portfolio | Simulated median CAGR | Historical strategy CAGR (2011–2026) | Simulated annual return SD | Historical annualized volatility |
|---|---|---:|---:|---:|---:|
| $150M | Static Policy | 9.16% | 10.11% | 13.71% | 10.95% |
| $150M | Optimized Fixed | 9.99% | 9.63% | 13.49% | 10.66% |
| $150M | Optimized Annual* | 9.75% | 11.11% | 14.24% | 11.08% |
| $150M | 70/30 global equities/US bonds | 7.31% | 8.53% | 12.62% | 10.46% |
| $3B | Static Policy | 10.91% | 11.01% | 16.36% | 12.46% |
| $3B | Policy Equity Trend | 10.11% | 9.42% | 14.69% | 10.40% |
| $3B | Optimized Annual* | 10.93% | 12.04% | 16.12% | 12.75% |
| $3B | 70/30 global equities/US bonds | 7.32% | 8.53% | 12.62% | 10.46% |

`*` **Optimized Annual** is a historical strategy name. The *forward* simulator uses its August 2026 target weights, rebalanced for saleable assets, **not annual reoptimization**. Therefore, forward strategy rankings cannot be treated as a direct replication of the historical optimizer.

**Why volatility differs:** The forward simulation samples complete linked index/CPI quarters from **2007Q1–2026Q2**, thereby including the global financial crisis. The reported historical strategy risk uses monthly returns from **September 2011–August 2026**. Simulated annual-return SD across path-years and historical monthly-return SD × √12 are also different estimators. **The forward volatility is higher across the tested portfolios; historical risk matching is not fully validated.** Actual institutional peer volatility and drawdown distributions were not provided in the historical peer benchmark CSV.

**Same-period historical peer test:** Strategy returns for July 2020–June 2025 were independently recomputed from monthly data and reconciled to the supplied institutional comparison table (all eight strategy-size cases matched within 0.03 pp). Of eight historical strategy-size comparisons, **four** fall within their corresponding peer groups' P25–P75 return band, while the others are outside. Peer five-year median returns: **9.64% Small** (357 institutions) and **10.90% Large** (213 institutions). These are broad investment peer groups, not the exact $150M and $3B institutional size cohorts.

## 2. Stability of 1,000 paths

| Check | Finding | Interpretation |
|---|---|---|
| Median CAGR across five independent seeds | Full spread **0.33–0.56 percentage points** across the eight portfolios | Broad levels are reasonably stable; close portfolio rankings may reverse |
| 1,000 versus 5,000 paths, four representative cases | Maximum absolute median-CAGR difference **0.11 percentage points** | Supports 1,000-path median return analysis |
| 95% tail shortfall (ES95) across five seeds | Full spread **2.03–3.04 percentage points** | Tail estimates less stable; report uncertainty or use additional paths for sensitive decisions |
| Unpaid payout probability, tested baseline/main stress 3-month sale window | **0 observed misses in 1,000 paths** | This does **not** establish a true 0% failure probability |

With zero events observed in 1,000 independently simulated paths, the one-sided 95% binomial upper confidence limit is approximately **0.30%** for that event probability, under the model and path-sampling assumptions. Do not present "0.00% unpaid" as a guarantee of zero real-world payout risk.

## 3. Liquidity-stress sensitivity — a central research finding

With a **three-month** permitted asset-sale deadline under the prolonged downturn/liquidity scenario, all selected baseline strategy cases funded scheduled distributions in the tested paths. However, a **one-month** permitted-sale deadline produces notable strategy differentiation for the **Private $3B** case, with a one-year scheduled-payout reserve:

| $3B strategy | Default 3-month deadline | 1-month deadline, five-seed range |
|---|---:|---:|
| Static Policy | 0% missed-payout paths | **7.3%–10.0%** |
| Policy Equity Trend | 0% | **0%–0.2%** |
| Optimized Annual* (fixed forward targets) | 0% | **0%** |

**Interpretation:** Within this simplified liquidity model, asset-sale timeliness materially changes whether a portfolio can pay its planned distributions; high total wealth does not necessarily imply adequate short-horizon payout liquidity. The one-month case is a **sensitivity experiment, not the baseline assumption**. The cash/asset-sale framework uses class-level liquidity timing and transaction-cost proxies; it does not model fund-by-fund gates and commitments.

## 4. Payout and accounting checks

All validated path-years satisfied the annual roll-forward identity:

`Ending assets = Beginning assets + investment gains after routine rebalancing costs + restricted gifts − scheduled payouts actually paid − separately authorized supplemental payouts − asset-sale transaction costs.`

Key invariants verified for every tested case: nonnegative balances; actual scheduled payout ≤ planned; unpaid payout = planned − actual; paid capital calls ≤ due; restricted assets plus payout-eligible assets = total assets; no supplemental enrollment draw in the baseline; three-year payout collar 3%–5%; five-year spending rule applied only as an explicitly chosen stress-policy experiment, using its own published rate without a collar; and supplemental enrollment requests constrained by remaining 5% annual spending headroom and accessible funds.

**Do not confuse:** (a) no missed *scheduled* payout, (b) institutional *operating-support* gap, and (c) erosion of real endowment principal. These are distinct outcomes. For example, an endowment can meet every scheduled payment while experiencing a severe inflation-adjusted wealth decline.

## 5. Institutional cohorts and enrollment stress

- $150M selects **$101M–$250M**, and $3B selects **$1B–$5B**; both Private and Public Base assumptions are sourced from the matching institutional benchmark cohort. Investment allocations are selected separately using Small/Large strategy size groups.
- The standard spending rule remains the **three-year average with 3% floor and 5% ceiling**. The alternative **five-year average without either collar**, with a separate observed rate, is available only for the two benchmark cohorts for which rates were supplied.
- Enrollment stress models a **10% net tuition drop relative to the Base path**, partially phased in over two Private years and held for one Public year. **Tuition lost minus operating-expense growth avoided** creates an *additional funding need*, which does not automatically increase planned or actual payout.
- Private $150M Base model, seed 42, yields an additional estimated gap of approximately **$0.43M in 2027** and **$1.97M in 2028**. In the other three institution/type combinations the modeled positive additional gap is zero under the supplied Base expense offsets. These differ in timing from the source document's full-shock illustrative **$2.08M** for $150M Private.
- Under an activated supplemental-support response, extra paid support is funded separately, respects the 5% cap and liquidity, and can be much smaller than the extra *need*. The $150M Private baseline additional support actually paid is approximately **$0.71M cumulatively** in the tested response.

**Open source clarification:** the institutional memorandum describes both a two-stage tuition-loss phase-in and a one-year Public stress duration. The current model transparently interprets the Public case as a full 10% loss within the first year. Obtain confirmation before presenting that as the research team's exact timing convention.

## 6. Final-release decision and limitations

**Analysis readiness:** Yes, for a transparent **1,000-path illustrative research comparison** with documented sensitivity checks. The four-section UI, cohort inputs, investment history, return validation and payout accounting tests work in automated and headless checks.

**Not proven:** (i) historical annual reoptimization is reproduced in the forward engine; (ii) simulated risk matches actual institutional peer volatility/drawdown; (iii) the Public stress timing has been confirmed; (iv) class-level liquidity proxies represent every real fund gate/commitment; or (v) live graphical deployment has been tested. Do not imply these have been certified.

**Presentation recommendation:** Use a fixed-seed 1,000-path baseline table with separate evidence for (1) return plausibility, (2) real wealth and payout delivery, (3) liquidity deadline sensitivity and actual missed payouts, and (4) enrollment/spending-policy responses. Avoid declaring a portfolio the winner when its return advantage is smaller than the observed across-seed variability.

## Evidence and reproducibility

- `data/final_validation_1000/baseline_1000.csv` — all 16 baseline institutional/portfolio cases.
- `data/final_validation_1000/seed_stability_1000.csv` and `seed_spread_summary.csv` — five-seed comparisons.
- `data/final_validation_1000/reference_1000_vs_5000.csv` — four sample-size checks.
- `data/final_validation_1000/matched_historical_peers.csv` — same-window historical peer tests.
- `data/final_validation_1000/stress_policies_1000.csv` — 20 enrollment/policy/market stress cases.
- `data/final_validation_1000/liquidity_deadline_sensitivity.csv` — 30 separate liquidity-deadline experiments.
- `data/final_validation_1000/annual_cashflow_core_1000.csv` — annual source terms for the main cash-flow slide.
- `final_validation.py`, `liquidity_sensitivity.py` — rerun validation on the packaged data.
- `MODEL_GUIDE.md`, `RESEARCH_ASSUMPTIONS_NOV29.md` — assumptions and limitations.

**Confidentiality:** The packaged input files include restricted historical institutional peer data. Use a private repository and restricted app deployment unless publication permission has been obtained.
