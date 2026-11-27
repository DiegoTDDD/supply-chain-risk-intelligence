# Architecture decision records

| # | Decision | Status |
|---|---|---|
| [0001](0001-compare-second-vs-standard-on-delay-days.md) | Causal question: Second vs Standard Class, outcome = days late relative to promise | Accepted |
| [0002](0002-propensity-matching-with-bootstrap.md) | Propensity score matching with a 0.01 caliper and a bootstrap interval | Accepted |
| [0003](0003-chronological-split-and-leakage-audit.md) | Risk model: chronological split and an explicit leakage list | Accepted |
| [0004](0004-forecast-only-the-pre-break-regime.md) | Forecast only the series before the 2017-10-02 volume break | Accepted |
| [0005](0005-capacity-constrained-lp-and-monte-carlo.md) | Allocation as a capacity-constrained LP, with Monte Carlo for the cost range | Accepted |
| [0006](0006-notebooks-run-in-ci-on-synthetic-data.md) | CI runs every notebook on a synthetic file with the DataCo schema | Superseded by 0007 |
| [0007](0007-real-data-in-ci.md) | CI re-runs the notebooks on the real data and checks every published number | Accepted |
| [0008](0008-balance-and-out-of-sample-allocation.md) | Balance on every covariate level; allocate on out-of-sample scores | Accepted |
