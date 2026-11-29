# Endowment Planning & Risk Model — Methodology and Limitations

## Research objective and presentation

Evaluate whether selected investment portfolios can fund **planned endowment payouts** while protecting real endowment wealth and maintaining sufficient liquidity. Initial-value flexibility is provided through seven observed institutional size cohorts; the main research comparison is **$150M versus $3B**, each with its own source-based institutional profile and size-specific portfolio selection. This is **not a pure causal test of endowment size**.

## Baseline calculation

1. Select institution type, endowment, institutional profile and investment strategy.
2. Load 17 index-level asset return histories, liquidity constraints and August 2026 strategy target weights. Sample linked quarterly returns and inflation using contiguous four-quarter historical blocks (sample range from 2007Q1).
3. Apply quarterly portfolio rebalancing and transaction costs; account for private-market capital-call cash transfers. Restrict new gifts to the restricted endowment balance.
4. Planned annual payout = cohort spending rate × **three-year average of endowment values**, clipped to 3%–5% of the beginning-of-year endowment.
5. Actual scheduled payout = cash and permitted-sale proceeds remaining after reserves, funded capital calls, and explicitly requested separate stress-policy distributions. Planned/actual payout does **not** directly depend on tuition or operating costs.
6. Reconcile assets each year: `Ending total = Opening total + investment gain net of rebalancing + restricted gifts − actual scheduled payouts − additional policy payouts − asset-sale costs`. Cash calls are investments, not net expense.

## Main result metrics

- Risk of any unpaid scheduled payout (5-year path event)
- Median minimum available-liquidity coverage of annual funding obligations
- Probability of real payout-eligible principal erosion
- Expected shortfall of terminal real purchasing power (worst 5% of paths)

Institutional support gaps and net tuition are secondary metrics; their primary use is **stress testing the demand for endowment funding**.

## Stress policy experiments

- Three-year moving average remains the **fixed baseline**.
- Alternative **five-year moving average without a floor or ceiling**, with published observed spending rates by Private/Public × $101M–$250M/$1B–$5B only. The model does not extrapolate that rate to the other cohorts.
- **10% enrollment decline:** the net tuition shortfall is modeled at 60% of the full shock in private year 1, 100% in private year 2; full 10% in public year 1 only (public timing requires confirmation due to source ambiguity). Expenses do not grow in the first affected year and resume their baseline growth from the lower level. Required extra support is the positive remainder of tuition lost less avoided growth in expenses.
- Optional extra endowment-support draws, on explicit policy selection, are capped by remaining 5% scheduled+extra annual payout headroom and available liquidity. Other stress choices include prolonged downturn/liquidity squeeze and high inflation/rates.
- $150M vs $3B cohort stress comparisons normalize risk, payout and wealth outcomes by initial value for fairer presentation. The institutional assumptions are **different**, so these scenarios do not isolate the effect of size alone.

Read `RESEARCH_ASSUMPTIONS_NOV29.md` for rates, precise conventions and source references.

## Why endowment wealth changes

In **Overview**, a grouped chart displays five annual averages of **investment gain**, **restricted new gifts**, and **funded scheduled payout**, with mean year-end nominal endowment beneath and cash-flow explanations beside. The exact balance additionally deducts explicit asset-sale costs and any *separately authorized* support distributions. Restricted gifts increase total wealth but cannot fund scheduled distributions. A separate fan chart shows inflation-adjusted wealth median and its 10th–90th percentile band with two-decimal yearly labels.

## Caveats

- **No prior actual 3/5-year endowment time series:** the spending history is initialized to initial endowment wealth, so first-year five-year rule comparisons are approximate.
- **Incomplete future optimizer:** `Optimized Annual` holds August 2026 forward targets; future annual reoptimization is not present.
- **Not a full budget model:** expenses/revenue affect stress and institutional support-gap diagnostics; baseline endowment planned/actual payments follow the endowment spending and liquidity framework only.
- **Source ambiguity:** public one-year versus two-year tuition loss phase-in has been resolved with a one-year full shock; obtain confirmation before final research claims.
- **Return history:** portfolio backtest Sep 2011–Aug 2026 and forward 2027–2031 use different methodological windows; historical peer return summaries do not supply full risk benchmarks.
- **Liquidity simplifications:** transaction costs and market sale delays from asset classes are proxies; portfolio allocations do not simulate full illiquid fund commitments/redemptions in future years.
- **Confidential research data:** institutional peer comparison data are internal-use and must not be published without permission.
