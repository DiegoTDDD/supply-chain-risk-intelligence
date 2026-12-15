# Spec 005: named dashboard pages

## Problem
The first item of the dashboard's sidebar read "streamlit app", the name of the entry file, and
the page title carried an emoji. No test opened the pages, so a broken page reached the live app
before anything failed.

## Requirement
- The entry file only names the pages (`st.navigation`): Overview, Causal diagnosis, Survival
  analysis, Demand forecast, Delay risk, Optimization. Streamlit Cloud keeps the same main file.
- No emoji in page titles or the browser tab.
- `tests/test_app.py` renders every page with Streamlit's AppTest from the committed
  `reports/results.json` and fails on any exception; the test requirements pin Streamlit.

## Tasks
- [x] T1 Move the overview to `app/overview.py`; `app/streamlit_app.py` becomes the page list
- [x] T2 Render test for every page; Streamlit in requirements-test.txt
- [x] T3 Check the live app after the deploy
