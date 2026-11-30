# Endowment Planning & Risk Model — updated November 29, 2026

This release retains the Streamlit v4 visual design in **four sections**: **Overview**, **Portfolio Analysis**, **Payout Risk**, and **Stress Testing & Policies**.

## Running the app

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

For Streamlit Cloud with the preserved folder layout, use **`Final_v5/app.py`** as the app entrypoint and upload the **entire** `Final_v5/` folder including `data/`.

## What changed

- **Overview:** fixed three-year moving-average baseline, numeric starting endowment automatically mapped to the appropriate one of seven institutional cohorts, 1,000 default Monte Carlo paths; Base/Favorable/Unfavorable profiles only. Main controls and colored KPI cards retain the original v4 visual look.
- **Clean panels:** Additional Assumptions (editable cards), Model Guide, and Applied Settings all start **collapsed** and expand on click.
- **Charts:** yearly line-chart values are labeled to two decimal places. Overview adds **Mean annual cash flows** (net investment gains, restricted gifts, scheduled funded payout) and mean nominal year-end wealth. Asset-sale costs are explicitly identified as an additional wealth outflow; capital calls are internal transfers, not an expense.
- **Portfolio Analysis:** simulated 2027–2031 returns with 1,000-path default, historical strategy returns and institutional peer comparison, matched 70/30 benchmark, and optional direct $150M vs $3B cohort comparison.
- **Payout Risk:** four central measures are unpaid scheduled payout probability, median minimum liquidity coverage, real payout-eligible principal erosion, and terminal real purchasing-power ES95. Operating support gaps are secondary diagnostics, not scheduled payout failure.
- **Stress & Policies:** research-backed 10% enrollment event and expenses held flat in the drop year; **five-year moving-average spending rule with no floor or ceiling** replaces the previous current-assets alternative. Board-authorized additional enrollment support is separate and limited by unused 5% payout headroom plus liquidity.

## Spending rules and enrollment assumptions

See **`RESEARCH_ASSUMPTIONS_NOV29.md`** for the source rates, 60%/100% private phase-in, one-year public shock interpretation, extra funding-gap equation, and known limitations. The **five-year alternative is only available for $101M–$250M and $1B–$5B** because no other cohort-specific rates were supplied. No rates are invented for unsupported cohorts.

**Important timing clarification:** The source suggests a two-step 60%/40% phase-in but also a one-year event for public institutions. In the code the *public* event is modeled as a one-year full shock; confirm this with the data provider before interpreting final results. Institutional expense-growth avoidance persists at a one-year-lower level after the first-year freeze.

## Baseline versus optional policy response

The **baseline** planned payout is a cohort-appropriate three-year average with a 3%–5% collar. It depends on endowment assets and the spending rate; **tuition, operating expenses and other operating revenue do not directly set scheduled or liquidity-constrained payouts**. Under unchanged enrollment stress, actual payouts remain unchanged given matched market paths; only the separate institutional funding-gap diagnostic changes. A management-response selection is required to request extra money.

## Reference outputs

- `data/precomputed_5000/` contains **only eight unchanged baseline** summary snapshots, 5,000 paths, seed 42 (four portfolios × two endowment sizes, Private Base). The **superseded enrollment-stress snapshots have been removed**; they must not be presented as updated results. Run `precompute_final_results.py --full` to regenerate the full 48-case set (including the five-year policy comparison) when scenarios are approved. That all-case script can take several minutes.
- `data/validation_reference_1000/` contains investment-return and initial-cohort **baseline** reference results; baseline values were not changed by this release.
- User-run results are calculated live, using the selected paths, and never silently substituted from saved snapshots.

## Validation

```bash
python -m pytest -q
python smoke_test_ui.py
```

Includes source-rate tests, seven-cohort profiles, separate baseline/policy calculations, cash-flow reconciliation, and four-page headless interface tests. Actual Streamlit graphical rendering still needs testing in a browser.

## Research caveats and confidentiality

The engine samples 17 asset indices and CPI jointly in contiguous historical blocks; Optimized Annual uses **fixed August 2026 weights**, not active reoptimization in the projection years. The historical peer database contains **internal-use** data. Do not put the packaged data or this Streamlit app in a **public repository or public app** without data-owner permission. Use restricted access. These outputs are model scenarios, not verified forecasts or investment recommendations.

## Presentation-readiness validation (November 30, 2026)

The validated 1,000-path evidence and limitations are in `FINAL_VALIDATION_REPORT_NOV30.md`
and `data/final_validation_1000/`; a PDF copy of the report is included for review.
To rerun the independent evidence on the same input data, use:

```bash
cd Final_v5
python -m pytest -q
python smoke_test_ui.py
python final_validation.py
python liquidity_sensitivity.py
```

**Reproduction warning:** The Optimized Annual backtest is not dynamically rerun in the
forward 2027–2031 engine. Historical and simulated risk have different return windows;
portfolio volatility is not independently calibrated to observed university peers.
The model reports *zero observed* missed payouts for selected standard settings,
not a guarantee of zero risk. An intentionally tighter one-month sale-deadline sensitivity
reveals missed payouts in the large Static Policy under downturn conditions.

The recommended final presentation analysis uses the precomputed **1,000-path**
`data/final_validation_1000/baseline_1000.csv` and matched-seed sensitivity files,
while retaining the five-seed and 5,000-path diagnostics as validation evidence.
"""
