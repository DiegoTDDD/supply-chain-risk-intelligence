import streamlit as st
from published import load

R = load()
m1, m3, m4, m5 = (
    R[k] for k in ("module1_causal", "module3_forecast", "module4_risk", "module5_optimization")
)

st.set_page_config(
    page_title="Global Supply Chain Risk & Delay Intelligence",
    page_icon="🚚",
    layout="wide",
)

st.title("🚚 Global Supply Chain Risk & Delay Intelligence")

st.markdown("""
An end-to-end data science project on delivery delay in a global supply chain — moving from
statistical **understanding** to operational **decision**, on 180,000+ real orders
(DataCo Smart Supply Chain dataset).

Every number on these pages is read from `reports/results.json`, which the notebooks write
when run on the real data; CI re-runs them and fails if a number moves.
""")

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Orders analyzed", f"{m1['orders']:,}")
col2.metric(
    "Causal delay effect",
    f"{m1['ate_days']:.2f} days",
    help="Second Class vs Standard Class, PSM-adjusted",
)
col3.metric(
    "Forecast improvement",
    f"{m3['prophet_improvement_vs_naive_pct']:.1f}%",
    help="Prophet vs naive baseline, MAPE",
)
col4.metric(
    "Risk model precision", f"{m4['precision_top_10pct']:.1%}", help="Top 10% highest-risk orders"
)
col5.metric(
    "Cost savings",
    f"{m5['saving_pct']:.2f}%",
    help="Optimized vs historical allocation, out-of-sample risk scores, same capacity",
)

st.markdown("""
### Five modules, one narrative

| # | Module | Question | Core method |
|---|--------|----------|-------------|
| 1 | **Causal Diagnosis** | *Why* does it delay? | Propensity Score Matching |
| 2 | **Survival Analysis** | *When* does it delay? | Kaplan-Meier, Cox Proportional Hazards |
| 3 | **Demand Forecasting** | *How much* is coming? | STL, SARIMA, Prophet |
| 4 | **Delay Risk Classification** | *Who* is at risk, and why? | XGBoost, SHAP, calibration |
| 5 | **Network Optimization** | *What* should we do about it? | Linear Programming, Monte Carlo |

Each module feeds the next: the causal finding from Module 1 is tested against absolute time in
Module 2, turned into an order-level score in Module 4, and finally acted on under a real
capacity constraint in Module 5.

Use the sidebar to explore each module in depth.
""")

st.info(
    "Full code, notebooks, and methodology: "
    "[github.com/DiegoTDDD/supply-chain-risk-intelligence](https://github.com/DiegoTDDD/supply-chain-risk-intelligence)"
)
