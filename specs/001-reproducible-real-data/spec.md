# Feature Specification: Reproducible results on the real data

**Feature Branch**: `001-reproducible-real-data`

**Created**: 2026-11-27

**Status**: Implemented

**Input**: User description: "Bring the project to senior level. Today CI runs the notebooks on a
synthetic file, so the published numbers are never re-checked: re-running on current library
versions already gives 94.4% instead of the 94.8% in the README, and 1.04% instead of 1.01%. The
dashboard hard-codes its numbers. Matching checks balance on one covariate. The optimization scores
orders the risk model was trained on."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The numbers a reader sees are the numbers the code produces (Priority: P1)

**Independent Test**: CI downloads the real dataset, runs the five notebooks, and fails if any
headline metric differs from `reports/results.json` or if the README or dashboard shows a number
that is not in it.

**Acceptance Scenarios**:

1. **Given** the dataset's public, checksummed source (Mendeley Data, CC BY 4.0), **When** CI runs,
   **Then** it downloads the file and verifies its SHA-256 before use.
2. **Given** the notebooks, **When** each finishes, **Then** it records its headline metrics in
   `reports/results.json`.
3. **Given** a change that moves a metric beyond tolerance, **When** CI runs, **Then** it fails and
   names the metric, the committed value and the new one.
4. **Given** the dashboard, **When** it starts, **Then** its headline numbers are read from
   `reports/results.json`.

### User Story 2 - Bad data stops the analysis (Priority: P1)

**Acceptance Scenarios**:

1. **Given** a raw file missing a column, with a null key field, an unknown shipping mode, a
   promise that differs from the fixed one per mode, or a late flag outside {0, 1}, **When** it is
   loaded, **Then** loading fails with every violation listed.

### User Story 3 - Balance on every matched covariate (Priority: P2)

**Acceptance Scenarios**:

1. **Given** the matched sample, **When** balance is checked, **Then** the SMD of every covariate
   level (region, category, segment, month, order total) is reported and the largest |SMD| is
   recorded and required to be below 0.1.

### User Story 4 - Optimization on out-of-sample scores (Priority: P2)

**Acceptance Scenarios**:

1. **Given** the risk model trained on the earliest 80% of orders, **When** the allocation pool is
   drawn, **Then** it comes from the latest 20% only.

### Edge Cases

- The download is interrupted: the partial file is never left under the final name.
- Prophet's optimizer differs slightly across platforms: tolerance 2% relative.

## Requirements *(mandatory)*

- **FR-001**: `python -m src.download_data` downloads and verifies the dataset.
- **FR-002**: `src/data_loader.load_raw` validates the contract; all notebooks load through it.
- **FR-003**: `src/results.py` records metrics; `scripts/check_results.py` compares and checks the
  README and dashboard claims.
- **FR-004**: `causal.balance_table` and a recorded max |SMD|.
- **FR-005**: Notebook 05 pool restricted to the test period.
- **FR-006**: Notebooks workflow runs on the real data (cached by checksum) and runs the checks.

## Success Criteria *(mandatory)*

- **SC-001**: Every number in the Results table and the dashboard landing page is asserted in CI.
- **SC-002**: A corrupted or altered dataset fails before any notebook runs.

## Clarifications

### Session 2026-11-27

- Q: Keep the synthetic dataset? → A: Yes, for the unit tests of the loader; the notebooks
  workflow moves to the real data.
- Q: Tolerance? → A: 2% relative (or 0.002 absolute for values near zero); everything else in the
  notebooks is seeded.
