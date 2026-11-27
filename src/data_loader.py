"""
Data loading and preparation utilities for the Global Supply Chain
Risk & Delay Intelligence project.

Dataset: DataCo Smart Supply Chain for Big Data Analysis, Constante, Silva and Pereira (2019),
Mendeley Data, doi:10.17632/8gx2fvg2k6.5, licensed CC BY 4.0.
Download it with `python -m src.download_data` (checksum-verified) into
    data/raw/DataCoSupplyChainDataset.csv

`load_raw` validates the file against a written contract before anything uses it (ADR 0007).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

RAW_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "DataCoSupplyChainDataset.csv"
PROCESSED_PATH = Path(__file__).resolve().parents[1] / "data" / "processed" / "orders_clean.parquet"

# Columns known to leak post-outcome information — must NEVER be used as features
# for any model that predicts an outcome at order-creation time (Module 4).
LEAKAGE_COLUMNS = [
    "Days for shipping (real)",
    "Delivery Status",
    "shipping date (DateOrders)",
]


# The data contract: what the analysis relies on. A file that breaks it stops the analysis.
REQUIRED_COLUMNS = [
    "Shipping Mode",
    "Days for shipping (real)",
    "Days for shipment (scheduled)",
    "Delivery Status",
    "Late_delivery_risk",
    "order date (DateOrders)",
    "shipping date (DateOrders)",
    "Order Region",
    "Market",
    "Category Name",
    "Customer Segment",
    "Order Item Total",
    "Order Profit Per Order",
]
PROMISED_DAYS = {"Same Day": 0, "First Class": 1, "Second Class": 2, "Standard Class": 4}
DELIVERY_STATUSES = {"Late delivery", "Advance shipping", "Shipping on time", "Shipping canceled"}
MAX_SHIPPING_DAYS = 6


class DataContractError(ValueError):
    """The raw file does not match what the analysis relies on."""


def validate(df: pd.DataFrame) -> None:
    """Raise DataContractError listing every violation of the data contract."""
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise DataContractError(f"missing columns: {missing}")
    problems = []
    nulls = df[REQUIRED_COLUMNS].isna().sum()
    for column, n in nulls[nulls > 0].items():
        problems.append(f"{n} null values in '{column}'")
    unknown = set(df["Shipping Mode"].dropna()) - set(PROMISED_DAYS)
    if unknown:
        problems.append(f"unknown shipping modes: {sorted(unknown)}")
    promise = df["Shipping Mode"].map(PROMISED_DAYS)
    broken = (promise.notna() & (df["Days for shipment (scheduled)"] != promise)).sum()
    if broken:
        problems.append(
            f"{broken} orders whose promised days differ from their mode's fixed promise"
        )
    real = df["Days for shipping (real)"]
    if ((real < 0) | (real > MAX_SHIPPING_DAYS)).any():
        problems.append(f"shipping days outside 0..{MAX_SHIPPING_DAYS}")
    if not df["Late_delivery_risk"].isin([0, 1]).all():
        problems.append("Late_delivery_risk outside {0, 1}")
    unknown_status = set(df["Delivery Status"].dropna()) - DELIVERY_STATUSES
    if unknown_status:
        problems.append(f"unknown delivery statuses: {sorted(unknown_status)}")
    late = df["Delivery Status"] == "Late delivery"
    if ((df["Late_delivery_risk"] == 1) != late).any():
        problems.append("Late_delivery_risk disagrees with Delivery Status")
    dates = pd.to_datetime(df["order date (DateOrders)"], format="%m/%d/%Y %H:%M", errors="coerce")
    if dates.isna().any():
        problems.append(f"{dates.isna().sum()} order dates not in M/D/YYYY H:MM format")
    if problems:
        raise DataContractError("; ".join(problems))


def load_raw(path: Path = RAW_PATH, check: bool = True) -> pd.DataFrame:
    """Load the raw DataCo CSV (latin1), strip column names and validate the contract."""
    if not path.exists():
        raise FileNotFoundError(
            f"Raw dataset not found at {path}. Download it with: python -m src.download_data"
        )
    df = pd.read_csv(path, encoding="latin1")
    df.columns = [c.strip() for c in df.columns]
    if check:
        validate(df)
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Basic cleaning: parse dates, standardize column names, drop obvious duplicates."""
    df = df.copy()
    df.columns = [c.strip() for c in df.columns]

    date_cols = [c for c in df.columns if "Date" in c or "date" in c]
    for c in date_cols:
        df[c] = pd.to_datetime(df[c], errors="coerce")

    df = df.drop_duplicates()
    return df


def engineer_core_fields(df: pd.DataFrame) -> pd.DataFrame:
    """Derive fields shared across modules: duration, event flags, region/category keys."""
    df = df.copy()

    if "order date (DateOrders)" in df.columns and "shipping date (DateOrders)" in df.columns:
        df["duration_days"] = (
            df["shipping date (DateOrders)"] - df["order date (DateOrders)"]
        ).dt.days
        df["event_observed"] = df["shipping date (DateOrders)"].notna().astype(int)

    return df


def load_dataco(processed: bool = True) -> pd.DataFrame:
    """Main entry point: load, clean, and feature-engineer the dataset."""
    if processed and PROCESSED_PATH.exists():
        return pd.read_parquet(PROCESSED_PATH)

    df = load_raw()
    df = clean(df)
    df = engineer_core_fields(df)

    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(PROCESSED_PATH, index=False)
    return df


def feature_columns(df: pd.DataFrame, exclude_leakage: bool = True) -> list:
    """Return candidate feature columns, excluding leakage columns when requested."""
    cols = list(df.columns)
    if exclude_leakage:
        cols = [c for c in cols if c not in LEAKAGE_COLUMNS]
    return cols
