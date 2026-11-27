# Implementation Plan: Reproducible results on the real data

**Branch**: `001-reproducible-real-data` | **Date**: 2026-11-27 | **Spec**: [spec.md](spec.md)

## Summary
Download DataCo from Mendeley Data with a pinned SHA-256, validate it against a contract, have each
notebook record its headline metrics in `reports/results.json`, and make CI re-run the notebooks on
the real data and compare. The dashboard reads the same file. Matching reports balance on every
covariate level; the optimization pool moves to the test period.

## Technical Context
**Language/Version**: Python 3.11 · **Dependencies**: pinned `requirements.txt` (pandas, xgboost,
lifelines, statsmodels, prophet, pulp, streamlit) · **Testing**: pytest + nbconvert in CI

## Constitution Check
| Principle | How |
|---|---|
| I. Reproduced | results.json + check_results.py in the notebooks workflow |
| II. Data checked | SHA-256 + contract in load_raw |
| III. Diagnostics | balance_table over every covariate level |
| IV. Out of sample | notebook 05 pool from the test period |
| V. Honest limits | README limitations updated |

## Project Structure
```text
src/download_data.py     # Mendeley public API, SHA-256, atomic rename
src/data_loader.py       # contract validation in load_raw
src/results.py           # record(module, **metrics) -> reports/results.json
scripts/check_results.py # fresh vs committed; README and dashboard claims
reports/results.json     # committed
docs/adr/0007-real-data-in-ci.md, 0008-balance-and-out-of-sample-allocation.md
```
