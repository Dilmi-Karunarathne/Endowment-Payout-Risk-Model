# Endowment Planning & Risk Model - frozen semester handoff

**Final supplied model: December 4, 2026 | Simulation horizon: 2027-2031**

This is a **documentation-and-packaging-only cleanup** of the supplied final Streamlit project. No application logic, investment weights, assumptions, input CSVs, tests, outputs, or Python dependencies have been changed. The previous README is retained at `docs/archive/README_AS_RECEIVED.md` for reference because it contained outdated folder instructions.

> **INTERNAL-USE RESEARCH DATA.** The package includes institutional peer benchmark inputs marked restricted/internal-use. Keep the GitHub repository and Streamlit app **private**, and obtain permission from the data owners before uploading to GitHub or any cloud hosting service. Do not publish this bundle as a public repository or app without explicit data clearance. Read `NOTICE_INTERNAL_USE.md`.

## Start here

1. Read [USER_GUIDE.md](USER_GUIDE.md) to understand the interface, assumptions, metrics, limitations, and local workflow.
2. Read [STREAMLIT_CLOUD_DEPLOYMENT.md](STREAMLIT_CLOUD_DEPLOYMENT.md) for the GitHub and Streamlit Community Cloud deployment process.
3. From the folder that contains this `README.md` and `app.py`, use:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed in the terminal (usually `http://localhost:8501`). Python **3.13** is a practical choice for the existing requirements; select the same version in the Streamlit Cloud deployment settings. A virtual environment is recommended; see the user guide.

## Run a reproducible baseline example

In **Overview**, select `Private`, initial endowment `$150M`, `Base` profile, and `Optimized Fixed` strategy. Use **1,000 paths** and random seed **42**, then click **Run simulation**. Compare against `Typical University Strategy` / `Static Policy` in the model as required. The app itself retains its original labels and options.

**Baseline payout:** cohort-based three-year moving average with a **3%-5% collar**. The alternative five-year spending rule and optional extra institutional support are **stress-policy options**, not baseline changes.

## App navigation (unchanged)

- **Overview** - institution, endowment, investment and simulation inputs; key results and annual cash-flow charts.
- **Portfolio analysis** - strategy allocations, modeled returns, historical backtests and peer comparisons.
- **Payout risk** - missed scheduled payout paths, accessible liquidity, real principal erosion, and ES95.
- **Stress testing & policies** - market, enrollment, liquidity and alternate spending/support-policy experiments.

## File map

| Path | Purpose |
| --- | --- |
| `app.py` | Streamlit entrypoint (`app.py` is the correct path if these contents are uploaded to a repo root) |
| `forward_model.py` | Frozen five-year Monte Carlo and endowment accounting engine |
| `analysis_helpers.py` | Analysis, comparison and historical validation calculations |
| `data/portfolio_inputs_2026_11/` | Historical index returns, strategy weights, market signals and liquidity inputs - required at runtime |
| `data/*.csv` | Institutional profiles, benchmarks, sample sizes, spending inputs |
| `data/final_validation_1000/` | Frozen 1,000-path final validation outputs |
| `data/validation_reference_1000/` | Separate 1,000-path historical/institutional reference evidence |
| `data/precomputed_5000/` | **Legacy validation-only snapshots**; not the current default dashboard output |
| `test_*.py`, `smoke_test_ui.py` | Automated and headless UI tests |
| `final_validation.py`, `liquidity_sensitivity.py`, `precompute_final_results.py` | Optional scripts that regenerate supporting analysis files |
| `requirements.txt` | **Unmodified** runtime dependency definitions |
| `requirements-dev.txt` | Added installer for optional testing tools |
| `MODEL_GUIDE.md`, `RESEARCH_ASSUMPTIONS_NOV29.md`, `FINAL_VALIDATION_REPORT_NOV30.md` | Original methodology, source assumptions and validation notes |
| `MODEL_INTEGRITY_SHA256.txt` | Hashes for the original, unchanged source/data files |

## Testing and reproducibility

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python smoke_test_ui.py
```

These are lightweight checks. The reference outputs should remain untouched unless intentionally regenerated. `python final_validation.py` and `python liquidity_sensitivity.py` **write into the existing `data/final_validation_1000/` folder**; work from a backup or a copy if you rerun them.

For exact final presentation comparisons, keep **1,000 paths / seed 42**, and consult the frozen validation files. In a live run, changing the seed, profile, strategy, or sale window can change results. The simulation is an illustrative research model, not a prediction or investment recommendation.

## Handoff integrity

The cleanup adds guides, a `.gitignore`, testing requirements, and an integrity manifest; it does **not** modify the Python source, `requirements.txt`, original research reports, validation results or CSV/JSON data. See `HANDOFF_CHANGELOG.md` for details.
