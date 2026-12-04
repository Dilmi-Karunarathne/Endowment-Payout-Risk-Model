# Deploy privately to Streamlit Community Cloud

**Important:** This package contains **internal-use university peer data**. Before any GitHub/Streamlit upload, obtain the relevant data-owner permission for hosting on those services. Use a **private GitHub repository and private Streamlit app**; do **not** make the repository or app public unless cleared. See `NOTICE_INTERNAL_USE.md`.

This document reflects the official Streamlit Community Cloud documentation checked on **December 4, 2026**. Interfaces and account limits may change.

## A. Prepare the GitHub repository

1. Extract the final ZIP. Open the folder **`Endowment-Payout-Risk-Model`**.
2. Create a **new private GitHub repository**, e.g. `endowment-payout-risk-model-next-semester`, with appropriate organizational ownership and access rights.
3. Upload/push the **contents** of `Endowment-Payout-Risk-Model` to the **repository root**. The GitHub root must directly contain `app.py`, `requirements.txt`, `forward_model.py`, `analysis_helpers.py` and the `data/` folder. Keep the `.gitignore`.
4. Do **not** upload `.venv/`, `.pytest_cache/`, `__pycache__/`, credentials, or local `.streamlit/secrets.toml`.
5. Ensure that the repository website shows the `data/portfolio_inputs_2026_11/` folder and institutional CSV data; the app cannot run without them.

To use Git from a terminal, start from the extracted project folder:

```bash
git init
git add .
git commit -m "Preserve final endowment model and add next-semester handoff guides"
git branch -M main
git remote add origin <YOUR-PRIVATE-REPOSITORY-URL>
git push -u origin main
```

If you use GitHub Desktop, select **Add an existing repository**, publish it as **private**, and confirm the entire data folder is included. The extracted ZIP itself is **not** a deployed GitHub repository; GitHub needs the individual project files.

## B. Connect Streamlit Community Cloud

1. Visit <https://share.streamlit.io> and sign in with GitHub.
2. Authorize Streamlit to access the relevant **private repository**. If it does not appear in the picker, check the account's GitHub linked-account permissions and repository admin access.
3. From your Streamlit workspace, choose **Create app**, then choose the option for deploying an existing GitHub app.
4. Select the repository and branch (`main`, unless you chose another). Set **Main file path** / entrypoint to **`app.py`** because this package is meant to be uploaded at the repository root.
5. Open **Advanced settings** and select **Python 3.13** (consistent with the recommended handoff environment); retain the already-supplied dependency versions in `requirements.txt`.
6. Deploy. The platform installs dependencies and runs the Streamlit app. It uses the `requirements.txt` alongside the entrypoint automatically.
7. Confirm that the app is **private** under App settings > Sharing / "Who can view this app". Invite only authorized viewers. A private repo should ordinarily yield a private app, but **verify** the actual sharing setting.
8. Run the `$150M / Private / Base / Optimized Fixed / 1,000 paths / seed 42` baseline test using the UI, then check the other three navigation pages.

**No secrets are required** by the existing model, so you do not need to create a `secrets.toml` for this release.

### Repository layouts

**Recommended: files directly in the repository root**

```text
endowment-payout-risk-model-next-semester/
  app.py                    <- Streamlit entrypoint: app.py
  forward_model.py
  analysis_helpers.py
  requirements.txt
  data/
    institutional_profiles.csv
    portfolio_inputs_2026_11/
      ... required CSVs ...
  USER_GUIDE.md
  STREAMLIT_CLOUD_DEPLOYMENT.md
  ... other unchanged files ...
```

**Alternative:** if you upload the whole extracted folder as a subfolder, the entrypoint becomes `Endowment-Payout-Risk-Model/app.py`. Keeping the app at the root reduces deployment confusion.

## C. Verification and common issues

| Problem | Check |
| --- | --- |
| `FileNotFoundError` reading `.csv` | The whole `data/` folder must be committed, with the original relative structure. The engine resolves data paths relative to its source file. |
| App does not show in deployment picker | Private GitHub repository permissions or missing repository admin access. |
| Package installation fails | Read Streamlit build logs; choose Python 3.13, verify `requirements.txt` was uploaded without changes. |
| Page runs but shows stale results | Run a fresh scenario after changing inputs; check selected paths and seed; a frozen validation CSV is not an automatic live-run substitute. |
| Missing 'Portfolio analysis' / 'Stress testing & policies' | Confirm `app.py` from this ZIP is the deployed entrypoint. |
| Permission error to view private app | Invite the viewer using Streamlit sharing and have them sign in; do not make the app public as a workaround. |
| Cloud resource timeout | Start with **1,000** paths, limit simultaneous sessions, and inspect Community Cloud logs. Large multi-strategy sensitivity analyses may require local execution. |

Streamlit Community Cloud currently documents a restriction on how many **private apps** an account may host. Verify current quotas and sharing settings in your account before deploying another private app. A private GitHub repository is **necessary but not alone sufficient** to satisfy all institutional data-use policies.

## D. End-of-semester handoff

- Give authorized successors private repository access, not a public download URL for the data.
- Preserve the frozen `MODEL_INTEGRITY_SHA256.txt` and `data/final_validation_1000/` files for reproducibility.
- Future modifications should go to a new branch/release. Keep the untouched December 2026 model available for comparison.
- If a later cloud deployment needs dependency or source-code changes, label that as a **new version** and rerun all tests; it is **not** part of this unchanged handoff.

## Official deployment documentation

- Create/deploy: <https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy>
- Repo file structure: <https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization>
- Dependency management: <https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies>
- Private apps/sharing: <https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app>
- GitHub connection: <https://docs.streamlit.io/deploy/streamlit-community-cloud/get-started/connect-your-github-account>
