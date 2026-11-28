# Earlier cohort comparison feature — superseded by flexible input in the latest release

- The central research comparison remains **$150M versus $3B**, but the current dashboard now accepts any positive numeric initial endowment and automatically selects from all seven observed institutional size cohorts. The previous two-value selector is obsolete.
- $150M reads Private/Public P25/P50/P75 from **$101M–$250M** (`All Cohorts`, Cohort 3).
- $3B reads Private/Public P25/P50/P75 from **$1B–$5B** (`All Cohorts`, Cohort 6).
- All 12 institutional parameters are supplied separately by cohort and type: spending, required support, operating expenses, operating-expense growth, tuition share, other revenue share, tuition growth, other revenue growth, student growth, tuition discount, discount change, gifts.
- The portfolio comparison shows cohort-specific assumptions for both groups alongside normalized performance, rather than claiming the same institutional ratios are held constant.
- Existing four navigation areas, v4 visual style, 1,000-path default, cash-first funding, three-year-average baseline, stress-only spending alternatives, enrollment support policy, and size-specific investment strategies remain unchanged.
- Added data/source-sample notes and updated tests; precomputed 5,000-path scenarios regenerated.
- Caveats: the $1B–$5B Public cohort has limited institution counts for several parameters; the portfolio peer-return evidence still groups broad Small/Large ranges, not exact cohort-specific peer returns; annual optimized weights remain frozen during forward simulation; enrollment response assumptions remain provisional.

Input provenance: user-provided institutional benchmark summary workbook, **All Cohorts** worksheet, FY2020–FY2024. Team labels are not displayed in the application.

- Stress Testing & Policies now includes a direct **$150M versus $3B** cohort stress comparison using matched strategy families, identical seeds and separate cohort input assumptions. It reports baseline/stress impacts on normalized wealth, funding gaps, payouts and liquidity.
