"""Entry point: names every page, so the sidebar reads "Overview" and not the file name."""

from pathlib import Path

import streamlit as st

HERE = Path(__file__).resolve().parent

st.set_page_config(page_title="Global Supply Chain Risk & Delay Intelligence", layout="wide")

PAGES = [
    st.Page(HERE / "overview.py", title="Overview", default=True),
    st.Page(
        HERE / "pages" / "1_Causal_Diagnosis.py",
        title="Causal diagnosis",
        url_path="causal-diagnosis",
    ),
    st.Page(
        HERE / "pages" / "2_Survival_Analysis.py",
        title="Survival analysis",
        url_path="survival-analysis",
    ),
    st.Page(
        HERE / "pages" / "3_Demand_Forecast.py", title="Demand forecast", url_path="demand-forecast"
    ),
    st.Page(HERE / "pages" / "4_Delay_Risk.py", title="Delay risk", url_path="delay-risk"),
    st.Page(HERE / "pages" / "5_Optimization.py", title="Optimization", url_path="optimization"),
]

st.navigation(PAGES).run()
