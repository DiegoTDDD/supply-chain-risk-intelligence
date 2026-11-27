# 0007. CI re-runs the notebooks on the real data and checks every published number

**Status:** Accepted (supersedes ADR 0006)

## Context
ADR 0006 ran the notebooks on a synthetic file because the Kaggle copy of DataCo needs a login. That proved the code ran, but the published numbers were never re-checked: re-running on the pinned library versions in November 2026 gave 94.4% instead of the 94.8% in the README for the top-10% precision, and 1.04% instead of 1.01% for the saving. The dashboard hard-coded its own copy of each number.

The same dataset is published by its authors on Mendeley Data (doi:10.17632/8gx2fvg2k6.5) under CC BY 4.0, as a public file with a SHA-256 in its metadata.

## Decision
- `python -m src.download_data` downloads it from Mendeley Data to a temporary name, checks the SHA-256 and only then renames it. A wrong checksum leaves no file behind.
- `load_raw` validates a written data contract (columns, nulls, shipping modes, each mode's fixed promise, shipping-day range, late flag consistent with delivery status, date format) and raises with every violation listed. All notebooks load through it.
- Each notebook ends by recording its headline metrics in `reports/results.json` (`src/results.py`). The README, the ADRs and the dashboard take their numbers from that file; `scripts/check_results.py` asserts each README and ADR claim as a template over it.
- `notebooks.yml` caches the dataset by checksum, runs the notebooks writing a fresh results file, and compares it with the committed one: 2% relative tolerance (0.002 absolute near zero), because Prophet's optimizer can move in the last digits across machines. Prophet's interval is drawn from random samples, so the notebook seeds it; its 30-day coverage may still move by one day (1/30). The largest |SMD| is checked against its 0.1 target.

## Consequences
- A library upgrade or a code change that moves a number fails CI with the metric, the committed value and the new one; the fix is to re-run the notebooks and commit the new results with the README.
- The synthetic file stays for the unit tests, which do not need the 96 MB download. It meets the same contract.
