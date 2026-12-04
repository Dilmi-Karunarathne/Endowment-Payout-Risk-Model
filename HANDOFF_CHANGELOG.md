# Next-semester packaging changelog - December 4, 2026

## Frozen and unchanged

- All Python scripts provided in the final ZIP (`app.py`, `forward_model.py`, `analysis_helpers.py`, validation/test scripts).
- `requirements.txt` (pinned Streamlit and bounded numerical/data visualization libraries).
- All original `.csv` / `.json` datasets and validation output snapshots, including `data/precomputed_5000/` (retained **only** as historical validation material).
- `MODEL_GUIDE.md`, `FINAL_VALIDATION_REPORT_NOV30.md`, `RESEARCH_ASSUMPTIONS_NOV29.md`, `NOTICE_INTERNAL_USE.md`.

## Packaging/documentation cleanup only

- Replaced outdated top-level `README.md` with a clean semester handoff README.
- Archived the original README unchanged as `docs/archive/README_AS_RECEIVED.md` (it referenced an absent `Final_v5` folder and a PDF copy not included in the source ZIP).
- Added `USER_GUIDE.md`, `STREAMLIT_CLOUD_DEPLOYMENT.md`, `.gitignore`, `requirements-dev.txt`, and `MODEL_INTEGRITY_SHA256.txt`.
- Normalized ZIP structure so the extracted `Endowment-Payout-Risk-Model/` folder is ready to upload **by its contents** to a GitHub repository root.
- **No financial assumptions, calculations, portfolio weights, data inputs or default model controls have changed.**

## Verification performed for the handoff

- Python syntax check of all bundled `.py` files.
- `python -m pytest -q`: **32 tests passed** on the available Python 3.13 environment.
- `python smoke_test_ui.py`: all four sections and run-button branches passed headless checks.
- Sample `Private / $150M / Base / Optimized Fixed / 1,000 paths / seed 42` engine run completed against the bundled inputs.
- Original frozen Python/data file bytes checked against SHA-256 hashes in `MODEL_INTEGRITY_SHA256.txt`.

**Validation limit:** The available test environment did not have the pinned Streamlit package installed, so this release was not validated in a live graphical Streamlit browser or actually deployed to Streamlit Community Cloud. Installation/deployment should be verified by the next-semester owner before use.
