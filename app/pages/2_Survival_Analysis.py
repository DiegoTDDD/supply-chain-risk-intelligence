from pathlib import Path

import streamlit as st
from published import load

m2 = load()["module2_survival"]

FIG_DIR = Path(__file__).resolve().parents[2] / "reports" / "figures"

st.title("Survival Analysis of Order Fulfillment")
st.caption("Module 2 — Kaplan-Meier & Cox Proportional Hazards")

st.markdown("""
**Business question:** what is the "life expectancy" of an order until delivery, and which
factors accelerate or delay that time-to-event?
""")

col1, col2, col3 = st.columns(3)
col1.metric(
    "Log-rank p-value",
    f"{m2['logrank_p_second_vs_standard']:.2f}",
    help="Second Class vs Standard Class — not significant",
)
col2.metric("Cox C-index", f"{m2['c_index']:.3f}")
col3.metric(
    "Hazard ratio drift (2 periods)",
    f"{m2['max_hazard_ratio_change_between_halves_pct']:.1f}%",
    help="Largest change between the chronological halves",
)

st.image(
    str(FIG_DIR / "module2_km_by_mode.png"), caption="Kaplan-Meier survival curves by shipping mode"
)
st.image(
    str(FIG_DIR / "module2_overall_survival.png"),
    caption="Overall survival curve — all shipping modes combined",
)

st.markdown(f"""
### Reading the result
In **absolute time**, Second Class and Standard Class orders take a statistically
indistinguishable number of days to ship (~4 days on average, log-rank p ≈ {m2["logrank_p_second_vs_standard"]:.2f}) — even though
Module 1 found Second Class breaks its *own, tighter promise* by ~2 more days. Together, the two
findings point to a **scheduling-promise problem**, not a difference in real operational speed.

Shipping mode dominates the hazard of fulfillment time (C-index ≈ {m2["c_index"]:.2f}); region and customer
segment contribute comparatively little.

**Limitation:** this historical extract has zero missing shipment dates, so no real censoring
exists — a live system would have in-flight orders genuinely censored.
""")
