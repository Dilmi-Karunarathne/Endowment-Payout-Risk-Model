# User-interface and cohort mapping update — November 28, 2026

1. Institutional profile dropdown: Base / Favorable / Unfavorable. Internal P25/P75 values remain in the source CSV for composites.
2. Any positive initial endowment can be entered in USD millions. Automatic institutional benchmark mapping uses all seven size cohorts. Small vs Large portfolio strategies still divide at $500M. The dedicated $150M vs $3B research comparison remains available.
3. Moved fixed baseline 3-year-average spending note below the main input row; removed misaligned read-only input box.
4. Removed the expandable precomputed 5,000-path reference results control from all dashboard screens; internal reference data remain included in the package.
5. Additional assumptions are presented in editable bordered cards without an expander.
6. Model Guide and applied-settings review are visible at the bottom of Overview. Applied-settings review appears at the bottom of the other sections as well.
7. Baseline payout does not use tuition/operating costs directly; budget data are secondary support-gap and enrollment stress inputs.

Verification: `python -m pytest -q` plus headless interface smoke tests. Browser-pixel alignment requires checking the deployed Streamlit app.
