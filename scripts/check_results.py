"""Check the published numbers against reports/results.json, and fresh results against it.

  python scripts/check_results.py                      # README and ADR claims match results.json
  python scripts/check_results.py --fresh fresh.json   # and a fresh run matches it (CI)

A fresh value may differ from the committed one by 2% relative (0.002 absolute near zero):
Prophet's optimizer is the only part that is not seeded and it moves in the last digits across
machines. Anything larger fails, naming the metric (ADR 0007).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "reports" / "results.json"
REL_TOL, ABS_TOL = 0.02, 0.002
# Diagnostics with a target are checked against the target, not the committed value: greedy
# matching breaks floating-point ties differently across machines, which moves the largest
# |SMD| in the third decimal while every level stays far below 0.1.
CEILINGS = {"module1_causal.max_abs_smd_after": 0.1}
# Coverage over 30 test days moves in steps of 1/30 (0.0333, stored rounded to 6 decimals).
ABS_TOLERANCES = {"module3_forecast.prophet_interval_coverage": 0.034}

# Every number shown in the README Results table and the ADRs, as a template over results.json.
CLAIMS = {
    "README.md": [
        "{m1[orders]:,} real orders",
        "**{m1[ate_days]:.2f} days later**",
        "(95% CI {m1[ate_ci_low]:.2f} to {m1[ate_ci_high]:.2f})",
        "{m1[matched_pairs]:,} matched pairs",
        "all {m1[covariate_levels]} covariate levels balanced to \\|SMD\\| < 0.1",
        "C-index {m2[c_index]:.2f}",
        "at most {m2[max_hazard_ratio_change_between_halves_pct]:.1f}%",
        "**{m3[prophet_improvement_vs_naive_pct]:.0f}% lower error**",
        "MAPE {m3[prophet_mape]:.1f}% vs {m3[naive_mape]:.1f}%",
        "{m3[prophet_interval_coverage]:.0%} interval coverage",
        "**{m4[precision_top_10pct]:.1%} of the top 10% riskiest orders are late**",
        "AUC {m4[auc_roc]:.2f}",
        "**{m5[saving_pct]:.2f}% lower expected cost**",
        "the {m5[saving_pct]:.2f}% saving",
    ],
    "docs/adr/0002-propensity-matching-with-bootstrap.md": [
        "{m1[naive_gap_days]:.3f} (unadjusted) to {m1[ate_days]:.2f} days",
    ],
    "docs/adr/0003-chronological-split-and-leakage-audit.md": [
        "{m4[precision_top_10pct]:.1%} (calibrated), with AUC {m4[auc_roc]:.2f}",
    ],
    "docs/adr/0004-forecast-only-the-pre-break-regime.md": [
        "{m3[prophet_mape]:.1f}% MAPE against {m3[naive_mape]:.1f}%",
    ],
    "docs/adr/0005-capacity-constrained-lp-and-monte-carlo.md": [
        "saves {m5[saving_pct]:.2f}% of expected cost",
    ],
}


def short_names(results: dict) -> dict:
    keys = [
        "module1_causal",
        "module2_survival",
        "module3_forecast",
        "module4_risk",
        "module5_optimization",
    ]
    return {f"m{i}": results[k] for i, k in enumerate(keys, start=1)}


def check_claims(results: dict) -> list[str]:
    names = short_names(results)
    failures = []
    for file, templates in CLAIMS.items():
        text = (ROOT / file).read_text(encoding="utf-8")
        for template in templates:
            claim = template.format(**names)
            if claim not in text:
                failures.append(f"{file}: expected the text '{claim}'")
    return failures


def compare(committed: dict, fresh: dict) -> list[str]:
    failures = []
    for module, metrics in committed.items():
        for name, value in metrics.items():
            key = f"{module}.{name}"
            new = fresh.get(module, {}).get(name)
            if new is None:
                failures.append(f"{key}: missing from the fresh run")
            elif key in CEILINGS:
                if new >= CEILINGS[key]:
                    failures.append(f"{key}: fresh run {new} is not below {CEILINGS[key]}")
            elif not math.isclose(
                value, new, rel_tol=REL_TOL, abs_tol=ABS_TOLERANCES.get(key, ABS_TOL)
            ):
                failures.append(f"{module}.{name}: committed {value}, fresh run {new}")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fresh", type=Path)
    args = parser.parse_args()
    committed = json.loads(RESULTS.read_text(encoding="utf-8"))
    failures = check_claims(committed)
    if args.fresh:
        failures += compare(committed, json.loads(args.fresh.read_text(encoding="utf-8")))
    for failure in failures:
        print(f"::error::{failure}")
    if not failures:
        print(
            "results ok: every published number matches reports/results.json"
            + (" and the fresh run" if args.fresh else "")
        )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
