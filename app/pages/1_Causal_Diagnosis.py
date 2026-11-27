from pathlib import Path

import streamlit as st
from published import load

m1 = load()["module1_causal"]

FIG_DIR = Path(__file__).resolve().parents[2] / "reports" / "figures"

st.title("Causal Diagnosis of Delivery Delay")
st.caption("Module 1 — Propensity Score Matching")

st.markdown("""
**Business question:** which factors *cause* delivery delay, not merely correlate with it?

A critical data-quality check came first: the promised delivery window
(`Days for shipment (scheduled)`) has **zero variance** within every shipping mode — it is
fixed by label, not by any real assessment of the order. This makes the raw `Late_delivery_risk`
flag mechanically dominated by how tight each mode's own promise is, rather than a genuine
performance signal. The causal analysis instead compares **Second Class vs Standard Class** —
the two modes with real, order-to-order variation in delay — using days of delay relative to
promise as the outcome.
""")

col1, col2, col3 = st.columns(3)
col1.metric("Naive (unadjusted) gap", f"{m1['naive_gap_days']:.2f} days")
col2.metric(
    "Matched ATE (PSM)",
    f"{m1['ate_days']:.2f} days",
    help=f"95% CI: [{m1['ate_ci_low']:.2f}, {m1['ate_ci_high']:.2f}]",
)
col3.metric(
    "Largest |SMD| after matching",
    f"{m1['max_abs_smd_after']:.3f}",
    help=f"Across all {m1['covariate_levels']} covariate levels; target < 0.1",
)

st.image(
    str(FIG_DIR / "module1_naive_delay_boxplot.png"),
    caption="Delay days by shipping mode (unadjusted)",
)
st.image(
    str(FIG_DIR / "module1_propensity_overlap.png"),
    caption="Propensity score overlap between treatment and control",
)
st.image(
    str(FIG_DIR / "module1_ate_comparison.png"),
    caption="Effect of Second Class vs Standard Class on delivery delay",
)

st.markdown(f"""
### Reading the result
The ATE barely moves after matching — from {m1["naive_gap_days"]:.3f} to {m1["ate_days"]:.3f} days — even though the propensity
score range is narrow (0.12–0.35), meaning region, category, segment, month, and order value
explain very little of the mode assignment. That stability is itself informative: the delay gap
is a **structural property of the shipping mode**, not a confound of who orders what, from where.

**Limitation:** this remains an observational, quasi-causal estimate. First Class and Same Day
were excluded because their scheduled window has zero variance, making them incomparable outcomes.
""")
