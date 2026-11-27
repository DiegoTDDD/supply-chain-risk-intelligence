# 0008. Balance on every covariate level; allocate on out-of-sample scores

**Status:** Accepted

## Context
Two gaps in the analysis itself:
- Matching checked balance only for order value, one of the five covariates in the propensity model.
- The optimization drew its 4,000 orders from the whole dataset and scored them with a risk model trained on the earliest 80%, so most of its probabilities were in-sample.

## Decision
- `causal.balance_table` computes the standardized mean difference of every level of every covariate (each region, category, segment and month, plus order value) before and after matching. Notebook 01 requires the largest |SMD| after matching to be below 0.1 and records it.
- Notebook 05 draws its pool from the latest 20% of orders only, the period the risk model never saw.

## Consequences
- Largest |SMD| after matching: 0.03 to 0.04 across 78 covariate levels, depending on the machine (greedy matching breaks floating-point ties differently), always far below 0.1. CI checks it against the 0.1 target rather than the committed value. The causal estimate (1.99 days) is unchanged.
- The saving on out-of-sample scores is 0.85% (previously 1.01% on mostly in-sample scores). The smaller, honest figure is the one published.
