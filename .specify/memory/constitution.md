# supply-chain-risk-intelligence Constitution

## Core Principles

### I. Every published number is reproduced
Each figure in the README and the dashboard comes from `reports/results.json`, which the notebooks
write when run on the real dataset. CI re-runs them on the real data and fails if a number moves.

### II. The data is checked before it is used
The raw file is pinned by checksum and validated against a written contract (columns, types,
allowed values, the fixed promise per shipping mode) before any analysis runs.

### III. Causal claims meet their own diagnostics
Matching reports balance on every covariate it adjusts for, not a convenient one.

### IV. No model scores data it was trained on
Anything downstream of a model (scores, allocations, savings) uses out-of-sample predictions.

### V. Honest limits
Assumptions (costs, penalties) are labeled as such; observational effects are labeled quasi-causal.

## Constraints
Free tools only: GitHub Actions, Streamlit Community Cloud. Data: DataCo (Mendeley Data, CC BY 4.0).

## Development Workflow
Spec Kit in `specs/`. Ruff and unit tests on every push; the notebooks run on the real data.

## Governance
A principle changes only with an ADR.

**Version**: 1.0.0 | **Ratified**: 2026-11-27 | **Last Amended**: 2026-11-27
