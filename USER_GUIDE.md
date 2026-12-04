# Endowment Planning & Risk Model - user guide

**Audience:** next-semester researchers, teaching teams and reviewers of the **unchanged** final model.  
**Model horizon:** five years, 2027-2031. **Recommended standard:** 1,000 Monte Carlo paths, seed 42.  
**Currency:** amounts in USD millions unless otherwise indicated.

## 1. What the model does

The model evaluates whether selected endowment portfolios can pay planned university distributions while maintaining enough accessible liquidity and protecting inflation-adjusted wealth. The investment model samples 17 asset-index histories and inflation in linked historical blocks, models portfolio allocations/asset sales and calculates five-year endowment cash flows. It uses cohort-specific private/public institutional profiles.

**Research questions:** Can planned payouts be fully funded? Can the university maintain real value after inflation? How do outcomes change for different allocations, endowment sizes, institutional profiles and stress conditions?

This is a **scenario simulation** under the team's research assumptions; it does not forecast what any particular university will earn.

## 2. Install and run on a computer

### Prerequisites

- Python **3.13** is recommended for consistent installation of the preserved pinned package requirements. Install Git only if you intend to upload to GitHub.
- Internet access to install dependencies the first time; no API keys or external database connection are required for a local run.
- The entire extracted project folder, **including `data/`**, must stay together.

### Windows (PowerShell)

```powershell
cd "path\to\Endowment-Payout-Risk-Model"
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

If `py -3.13` isn't available but Python is installed, replace it with `python`.

### macOS / Linux

```bash
cd /path/to/Endowment-Payout-Risk-Model
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If you only have another supported Python version, verify that its dependencies install before using it for a reproducible semester comparison.

The application shows a local browser address, commonly `http://localhost:8501`. Stop it with `Ctrl+C`. Keep the terminal open while using the app.

## 3. First run: reproduce the $150M case

1. Open **Overview** from the navigation sidebar.
2. Select **Private**, enter an initial endowment of **150** ($M), and select the **Base** institutional profile.
3. Choose **Optimized Fixed**. At this size the app selects the small-endowment strategy set.
4. Keep the default three-year moving-average spending rule. In the expandable assumptions, check **1,000 paths**, seed **42**, and the default **3-month** asset-sale deadline; the panels can remain collapsed.
5. Click **Run simulation**. Review the key measures, annual wealth charts and cash-flow reconciliation.
6. For comparison, run the representative typical strategy, labeled **Static Policy** in the model, with the **same institution, $150M endowment, profile, path count, seed and other inputs**. The dashboard labels remain unchanged from the team's frozen final version.

For the large private case, use a **$3,000M** endowment, then choose one of the large-strategy portfolios. Do **not** claim the resulting difference is caused solely by size: institutional ratios and portfolio options also differ.

### Basic controls

| Control | Meaning |
| --- | --- |
| Institution | Private or Public institution assumptions |
| Initial endowment ($M) | Starting amount; automatically maps to one of seven institutional size cohorts |
| Institutional profile | Base/Favorable/Unfavorable conditions; raw percentile conventions are documented in the methodology |
| Strategy | Investment allocation matching the size group, plus a 70/30 benchmark where offered |
| Monte Carlo paths | 1,000 (standard), or supported higher counts for sensitivity runs |
| Seed | Random sampling seed; use identical seed for matched strategy comparisons |
| Reserve / sale deadline | Constraints on accessible funding; changing them can change missed-payout outcomes |

## 4. The four main pages

**Overview** - configure and run scenarios; read mean annual net investment gains, restricted gifts, funded planned payouts, endowment wealth and other available diagnostics. Capital calls transfer money into investments and are **not** an operating expense.

**Portfolio analysis** - compare model strategy mixes, investment return evidence, and relevant historical peers; the 70/30 portfolio is an external investment benchmark, not the proposed allocation. The historical index-based return window differs from the future simulation window.

**Payout risk** - examine whether a five-year path misses **any planned scheduled payout**, the minimum liquidity coverage ratio along the path, real payout-eligible principal erosion and terminal real purchasing-power Expected Shortfall (ES95). A gap between investment gains and planned payouts does **not** mean a missed payout: cash and allowed sales may still fund the distribution.

**Stress testing & policies** - choose a downturn/liquidity stress, high inflation/rates or a 10% enrollment decline and compare matched market draws. A five-year moving-average spending rule is available only for the two cohorts with observed alternative rates ($101M-$250M and $1B-$5B). Optional additional endowment support for enrollment shock is activated **only when separately selected** and is subject to payout caps and liquidity.

## 5. Interpretation: measures not to confuse

| Measure | Correct interpretation |
| --- | --- |
| Real ending wealth (%) | Inflation-adjusted ending endowment after investment gains, new gifts, payouts and costs, divided by starting value; **not** an annual investment return |
| Unpaid planned payout paths | Percentage/count of five-year Monte Carlo paths containing **at least one** missed scheduled distribution; `0/1,000` refers to paths, not 1,000 individual annual payouts |
| Liquidity coverage (x) | Accessible qualifying assets compared with near-term payout and capital-call needs; **liquid does not mean cash** |
| Median minimum coverage | For each path find its lowest annual coverage; take the median across paths; not the single lowest observation |
| Principal erosion probability | Fraction of simulated paths where real **payout-eligible** assets fall below initial real principal at any modeled annual point |
| ES95 | Mean of the worst 5% of modeled terminal real purchasing-power shortfalls; **not** the 5th-percentile value alone |
| Earnings shortfall | Annual investment gains below planned payout, even if all planned distributions are still funded |
| Enrollment funding gap | Additional institutional operating need, separate from an unpaid scheduled endowment payout |

## 6. Spending and stress-policy logic - unchanged

- **Baseline**: planned payout uses a cohort-specific spending rate times a **three-year moving average** of endowment wealth and a **3%-5%** beginning-wealth payout collar. Because audited historical endowment values were not supplied, initial prior-year values are approximated using starting wealth.
- **Alternative five-year policy** (stress-only): an observed cohort-specific five-year spending rate, *no 3%-5% collar*; available only for specified Private/Public benchmark cohorts. Both the averaging window **and** the observed spending rate differ.
- **Enrollment shock** (stress-only): a nominal 10% event, 60% private tuition effect in the first shock year and full effect in the second, versus a full one-year public shock. Public timing requires confirmation from the source data team. In the first affected year, expenses are flat; they resume their modeled path from a lower base.
- **Extra endowment support**: not an automatic payout. The user explicitly chooses an additional policy response, constrained by spending headroom and liquidity. An unmet enrollment support need is **not** counted as a missed scheduled payout.
- **Optimized Annual** uses the fixed August 2026 allocation targets in the forward simulation; it does **not** redo an annual optimizer during 2027-2031.

## 7. Good practice for next semester

- Keep the uploaded final model archived and work in a **new version-controlled branch** for any improvements. Do not silently change this frozen package.
- For repeatable main comparisons, use **1,000 paths / seed 42**, with matched assumptions across strategies.
- Save selected outputs from the dashboard using its provided download options and document institution, endowment, profile, portfolio, spending rule, market scenario, sale window, path count, and seed.
- Treat `data/final_validation_1000/` as frozen research evidence. Re-running validation scripts may **overwrite** files in that folder; make a copy beforehand.
- Run `python -m pytest -q` and `python smoke_test_ui.py` before sharing any derivative version. If model internals change later, refresh model documentation, calibration, references and tests together.
- Report severe downside outcomes as conditional scenarios, not proven real-world probabilities. In particular, 0 observed missed payouts does **not** imply 0 future payout risk.

## 8. Limitations and caution

The research uses proxies for private-asset lockups, sale windows and capital calls, simplified wealth dynamics, and historical index data rather than actual university fund transaction data. Historical strategy backtests (roughly Sep 2011-Aug 2026) and the forward bootstrap inputs do not cover identical windows. The model has not independently established that simulated endowment risk matches real institutional peer drawdowns. Return differences in the simulations may vary with random seed and scenario choice.

**Security:** Institutional historical peer data are marked internal-use and are included here unchanged. Obtain the data owner's permission before any third-party hosting (including a private GitHub/Streamlit account), keep access restricted, and never publish the dataset in a public repository. Read `NOTICE_INTERNAL_USE.md`, `MODEL_GUIDE.md`, `RESEARCH_ASSUMPTIONS_NOV29.md` and `FINAL_VALIDATION_REPORT_NOV30.md` before making research claims.

## 9. Testing

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python smoke_test_ui.py
```

The tests exercise calculations, data cohorts, payout accounting, baseline-policy separation, and headless screen controls. Headless tests do **not** replace testing the actual Streamlit UI in a live browser.
