# Institutional spending and enrollment stress assumptions

**Source:** Institutional benchmark research, *Institutional spending and enrollment response memorandum*, November 2026, pp. 1–3 (supplied separately). Values here describe the research basis and assumptions used in the model; no team-number labels appear in the user dashboard.

## Baseline spending rule (unchanged)

- Three-year moving average of historical endowment values, multiplied by the **institution- and size-cohort-specific** observed spending rate.
- Total scheduled distribution limited to **3%–5% of beginning-of-year endowment**.
- The spending rate is retrieved from the 7-cohort institutional profile data; initial wealth determines the cohort automatically.
- If prior-year values are unavailable, the model initializes the previous three year-end values at initial wealth (not actual audited history).

## Research-backed alternative spending policy (stress/policy section only)

- **Five-year moving average without any floor or ceiling**. The five-year rule uses its own effective rate from the source rather than the three-year rule's rate. In the first year, missing historical year-end wealth is approximated with initial wealth for each of the five historical slots.
- Research-supplied rates (Private / Public):

| Starting endowment cohort | Three-year rule with collar | Five-year rule, no collar |
|---|---|---|
| $101M–$250M Private | 4.90% | 5.15% |
| $101M–$250M Public | 4.03% | 4.38% |
| $1B–$5B Private | 4.52% | 4.87% |
| $1B–$5B Public | 3.76% | 3.99% |

- **No five-year source rates were supplied for the other five cohorts**. The corresponding policy experiment is hidden for these initial endowment sizes; the baseline rule and other stress cases remain available.
- Because both the smoothing window **and the observed rate** change, comparing these policies is an observed-policy comparison, not a pure fixed-rate sensitivity.

## Enrollment stress of −10% relative to the Base tuition path

The institutional research specifies a 10% enrollment event, a corresponding 10% full net-tuition loss, and **flat expenses in the year of the drop**. Expenses then resume their cohort-specific Base growth rate from a permanently one-year-lower level. Research indicates **two years for private institutions, one year for public institutions**. The memo describes phasing about 60% of the tuition loss in the first year and the remaining 40% in the following year, which conflicts with a one-year public-event duration. The application resolves this explicitly:

- **Private:** 60% of full shock in year 1 (e.g., 6% tuition loss for a 10% event); full shock in year 2 (10%); return to Base tuition path from year 3.
- **Public:** full 10% tuition loss in year 1 only; return to Base tuition path from year 2. **This public timing assumption needs confirmation from the institutional research team**; it is not directly specified in the source.
- **Both:** avoid one year of operating-expense growth, i.e., `Baseline_Expenses(t) − Baseline_Expenses(t)/(1 + expense_growth)` each year during and after the event. This reproduces the prior-year flat-expense anchor at the first projection year.
- Annual **additional funding need** = `max(0, tuition revenue lost − operating expense growth avoided)`.
- This calculation is **separate from scheduled endowment payout** and uses the cohort-specific `expenses/endowment`, `tuition/expenses`, and expense-growth assumptions. Operating-budget data appear only as stress diagnostics and a secondary support-gap statistic.

Source example for the $150M private benchmark when the **full** 10% loss is reached: $4.12M tuition lost minus $2.04M expense growth avoided = **$2.08M gap**. Model year-1 private results are smaller because the loss is only 60% phased-in; year-2 model figures change slightly with tuition and expense growth. Public $150M and the two large-cohort Base cases have zero gap under the research-supplied expense assumptions. The large-cohort memo uses *median source endowment values* ($1.654B private, $1.811B public), while our comparisons normalize to **$3B**. Avoid quoting those median-source dollar gaps as if they came from a $3B simulation.

## Optional additional endowment support response

- An enrollment event **does not automatically change planned/actual payouts**. The operating funding need is reported even when the board makes no additional withdrawal.
- Under a separately selected **Request extra enrollment support** policy, the requested incremental endowment payment is limited to `min(funding_need, max(0, 5% × beginning wealth − planned payout))` to retain the three-year payout ceiling.
- Any requested distribution is further constrained by actual cash funding and liquidity, and paid separately from the scheduled endowment payout. The remainder is identified as **unfunded enrollment need**.
- Baseline payout and the optional extra stress-support distribution are never merged into a single planned-payout figure or double-counted in wealth reconciliation.

## Validation and caveats

The baseline and policy responses share sampled market paths under the same seed. Capital calls, restricted gifts, actual payout funding, reserves and asset-sale costs continue using the documented 17-index portfolio engine. Historical portfolios and 2027–2031 forward simulations cover different periods, and Optimized Annual uses fixed August 2026 target weights, **not annual future re-optimization**. The research memo's Public enrollment timing conflict and the flat-initial-wealth fallback for the five-year average must be disclosed in the final paper/presentation.
