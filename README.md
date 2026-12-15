# Global Supply Chain Risk & Delay Intelligence

[![Tests](https://github.com/DiegoTDDD/supply-chain-risk-intelligence/actions/workflows/tests.yml/badge.svg)](https://github.com/DiegoTDDD/supply-chain-risk-intelligence/actions/workflows/tests.yml)
[![Results on real data](https://github.com/DiegoTDDD/supply-chain-risk-intelligence/actions/workflows/notebooks.yml/badge.svg)](https://github.com/DiegoTDDD/supply-chain-risk-intelligence/actions/workflows/notebooks.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Problem.** Late deliveries cost money, but "we are often late" is not something operations can act on. They need to know what causes the delay, when it happens, what volume is coming, which orders are at risk, and what to change.

**Solution.** Five connected analyses of 180,519 real orders (the DataCo dataset): causal inference, survival analysis, forecasting, risk scoring with explanations, and an optimization that turns the risk scores into a cheaper shipping allocation.

Every number below is reproduced: CI downloads the dataset (checksum-pinned), validates it against a data contract, re-runs the five notebooks and fails if any published number differs from what they produce ([ADR 0007](docs/adr/0007-real-data-in-ci.md)).

**Live dashboard: [diego-supply-chain-risk.streamlit.app](https://diego-supply-chain-risk.streamlit.app)** · **Design decisions: [`docs/adr/`](docs/adr/README.md)**

## Results

| Module | Business result | How it was measured |
|---|---|---|
| 1. Causal diagnosis | Second Class runs **1.99 days later** against its promise than Standard Class (95% CI 1.97 to 2.01) | Propensity score matching, 35,216 matched pairs, all 78 covariate levels balanced to \|SMD\| < 0.1 |
| 2. Survival analysis | Shipping mode is the main driver of time to ship; its hazard ratios move at most 1.5% between the two halves of the data | Kaplan-Meier, log-rank, Cox PH (C-index 0.69) |
| 3. Demand forecasting | **33% lower error** than the naive baseline: MAPE 5.9% vs 8.9% | Prophet vs SARIMA vs lag-7 naive, 30-day holdout, 93% interval coverage |
| 4. Delay risk | **94.4% of the top 10% riskiest orders are late**; AUC 0.73 | Calibrated XGBoost, chronological split, leakage-audited features, SHAP |
| 5. Optimization | **0.85% lower expected cost** than the historical allocation, under the same capacity | Binary LP (PuLP) on 4,000 test-period orders the risk model never saw + 10,000-run Monte Carlo + ±20% penalty sensitivity |

## Business narrative

Delivery delay is not a single phenomenon — it has a cause, a timeline, a forecastable
pattern, an individual risk profile, and a cost that can be optimized against. This project
treats it that way, through five connected modules:

| # | Module | Question answered | Core method |
|---|--------|--------------------|-------------|
| 1 | Causal Diagnosis | **Why** does it delay? | Propensity Score Matching, bootstrap confidence interval, covariate balance |
| 2 | Survival Analysis | **When** does it delay? | Kaplan-Meier, Cox Proportional Hazards |
| 3 | Demand Forecasting | **How much** is coming? | STL decomposition, SARIMA, Prophet |
| 4 | Delay Risk Classification | **Who** is at risk, and why? | XGBoost, SHAP, calibration |
| 5 | Network Optimization | **What** should we do about it? | Linear Programming, Monte Carlo simulation |

Each module produces a business-facing metric — not just a model score. The final output is
a data-driven allocation strategy with an estimated cost reduction versus the historical
baseline.

## Dataset

**DataCo Smart Supply Chain for Big Data Analysis**, Constante, Silva and Pereira (2019), Mendeley Data, [doi:10.17632/8gx2fvg2k6.5](https://data.mendeley.com/datasets/8gx2fvg2k6/5), licensed CC BY 4.0.

Real order-level data covering shipping mode, delivery status, region, category, customer
segment, and financials across a global operation.

```bash
python -m src.download_data    # public file, no login; verifies its SHA-256
```

It lands in `data/raw/DataCoSupplyChainDataset.csv`. `src/data_loader.load_raw` then checks it against the data contract before any notebook uses it: required columns, no nulls in them, the four known shipping modes, each mode's fixed promise (0, 1, 2 or 4 days), shipping days within 0 to 6, a late flag in {0, 1} that agrees with the delivery status, and the order-date format.

## Project structure

```
supply-chain-risk-intelligence/
├── data/
│   ├── raw/                  # Original dataset (not versioned)
│   └── processed/            # cache written by data_loader.load_dataco (not versioned)
├── notebooks/
│   ├── 01_causal_delay_diagnosis.ipynb
│   ├── 02_survival_analysis.ipynb
│   ├── 03_demand_forecasting.ipynb
│   ├── 04_delay_classification_shap.ipynb
│   └── 05_network_optimization.ipynb
├── src/
│   ├── download_data.py      # Mendeley download with SHA-256 check
│   ├── data_loader.py        # Loading, data contract, cleaning
│   ├── results.py            # notebooks record their headline metrics in reports/results.json
│   ├── causal.py              # Module 1 support functions
│   ├── survival.py            # Module 2 support functions
│   ├── forecasting.py         # Module 3 support functions
│   ├── classification.py      # Module 4 support functions
│   └── optimization.py        # Module 5 support functions
├── app/
│   ├── streamlit_app.py       # Landing page
│   └── pages/                 # One page per module
├── reports/
│   ├── results.json            # every published number (written by the notebooks)
│   └── figures/                # Exported charts for the README / portfolio
├── scripts/check_results.py    # README claims and a fresh run against results.json
├── tests/
│   ├── test_modules.py         # unit tests for every function in src/
│   ├── test_data.py            # download checksum, data contract, results file
│   └── make_sample_dataco.py   # synthetic DataCo-shaped file for the unit tests
├── docs/adr/                   # architecture decision records
├── .github/                # CI: tests, notebooks, Windows, security audit, app health
├── pyproject.toml          # project metadata, pytest and ruff settings
├── requirements.txt        # pinned versions for the notebooks and the dashboard
├── requirements-test.txt   # light set for the unit tests
└── README.md
```

## Methodology highlights

- **Causal rigor**: delay drivers are estimated with matched, balance-checked causal methods
  — not naive correlation — and every effect is explicitly labeled quasi-causal given the
  observational nature of the data.
- **No data leakage**: Module 4's classifier excludes every post-outcome variable (actual
  shipping date, delivery status) that would not exist at prediction time. This is documented
  explicitly in `src/data_loader.py::LEAKAGE_COLUMNS`.
- **Uncertainty is first-class**: forecasts carry confidence intervals with evaluated
  coverage; the optimization module reports a cost *distribution* via Monte Carlo, not a
  single point estimate.
- **Every module ties to money**: each analysis closes with a financial translation — cost of
  delay, expected savings from intervention, or percentage cost reduction versus the
  historical baseline.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate          # macOS / Linux
# source .venv/Scripts/activate    # Windows (Git Bash)
# .venv\Scripts\Activate.ps1       # Windows (PowerShell)
pip install -r requirements.txt
```

Download the dataset as described above, then run the notebooks in order (01 → 05). Each one records its headline numbers in `reports/results.json`; `python scripts/check_results.py` confirms the README still matches.

## Running the dashboard

Live version: [diego-supply-chain-risk.streamlit.app](https://diego-supply-chain-risk.streamlit.app)

To run locally instead:
```bash
streamlit run app/streamlit_app.py
```

## Tests

```bash
pip install -r requirements-test.txt
pytest
```

29 tests cover every function in `src/` on data with known answers. For example, matching must recover a planted +2-day effect that the naive comparison overstates and balance every covariate level, the LP must respect capacity, the Monte Carlo mean must equal its expectation, a download with the wrong checksum must leave no file behind, and each kind of broken input file must stop the analysis with its violation named.

## Limitations

This is an observational, single-period dataset. Causal estimates are quasi-causal (matching
reduces but does not eliminate confounding bias), and long-horizon seasonality in the
forecasting module cannot be fully validated with the available time range. These limits are
restated inside each notebook's conclusion section. In addition:

- Freight costs and the SLA penalty in Module 5 are stated assumptions, so the 0.85% saving shows the method, not a quote. The counterfactual risk under the other mode comes from the classifier, which learned associations, not causal effects.
- Forecasts cover only the period before the 2017-10-02 volume break ([ADR 0004](docs/adr/0004-forecast-only-the-pre-break-regime.md)).

## Automated checks

- **Tests** (`tests.yml`) run `ruff` (type hints required in `src/`), the 29 unit tests and the README claims check on every push and pull request.
- **Results on real data** (`notebooks.yml`) downloads the dataset (cached by checksum), validates it, runs all five notebooks with the pinned requirements and compares their fresh results with `reports/results.json` ([ADR 0007](docs/adr/0007-real-data-in-ci.md)). It runs when the notebooks, `src/`, the results or the requirements change, and monthly.
- **Windows check** (`windows-check.yml`) runs the README's setup on Windows in Git Bash and PowerShell (virtual environment, dependencies, the main libraries load), every month and on demand.
- **Security audit** (`security-audit.yml`) audits every `requirements*.txt` with `pip-audit` whenever dependencies change and every Monday. It fails only when a vulnerable package has a fixed version available.
- **App health** (`app-health.yml`) opens the [live app](https://diego-supply-chain-risk.streamlit.app) in a real browser after each push and on an hourly schedule. GitHub runs that schedule irregularly, so the portfolio's [demos-awake](https://github.com/DiegoTDDD/diegotddd.github.io/blob/main/.github/workflows/demos-awake.yml) loop also opens it about every 5.5 hours (waking it if it was asleep, so a visitor never meets the sleep screen Streamlit shows after 12 hours without a visit) and fails if the app shows an error.

## Author

Diego Leonardo Alves de Andrade  
GitHub: [DiegoTDDD](https://github.com/DiegoTDDD)
