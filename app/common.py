"""Shared data loading, caching, and filters for the Streamlit app."""

import sys
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

CLEAN_PATH = ROOT / "data" / "processed" / "vehicle_sales_cleaned_25000.csv"
MASTER_PATH = ROOT / "data" / "raw" / "vehicle_master.csv"
MONTHLY_PATH = ROOT / "data" / "processed" / "monthly_demand_overall.csv"
INVENTORY_PATH = ROOT / "data" / "processed" / "inventory_snapshot_2025_12_31.csv"
SQL_DIR = ROOT / "outputs" / "reports" / "sql"
REPORT_DIR = ROOT / "outputs" / "reports"
MODEL_DIR = ROOT / "models"


@st.cache_data(show_spinner=False)
def load_sales() -> pd.DataFrame:
    return pd.read_csv(CLEAN_PATH, parse_dates=["Order_Date"])


@st.cache_data(show_spinner=False)
def load_master() -> pd.DataFrame:
    return pd.read_csv(MASTER_PATH)


@st.cache_data(show_spinner=False)
def load_inventory() -> pd.DataFrame:
    return pd.read_csv(INVENTORY_PATH, parse_dates=["Snapshot_Date"])


@st.cache_data(show_spinner=False)
def load_monthly_demand() -> pd.DataFrame:
    return pd.read_csv(MONTHLY_PATH, parse_dates=["Month_Start"])


@st.cache_data(show_spinner=False)
def load_sql_result(name: str) -> pd.DataFrame:
    return pd.read_csv(SQL_DIR / f"{name}.csv")


@st.cache_data(show_spinner=False)
def load_csv_report(name: str) -> pd.DataFrame:
    return pd.read_csv(REPORT_DIR / name)


@st.cache_resource(show_spinner=False)
def load_forecast_bundle():
    return joblib.load(MODEL_DIR / "demand_forecast_overall.joblib")


def inr_crore(value: float) -> str:
    return f"₹{value / 1e7:,.2f} Cr"


def inr_lakh(value: float) -> str:
    return f"₹{value / 1e5:,.2f} L"


def empty_filtered(df: pd.DataFrame) -> bool:
    return df.empty


def sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Data Filters")

    min_date = df["Order_Date"].min().date()
    max_date = df["Order_Date"].max().date()
    date_range = st.sidebar.date_input(
        "Order date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    def multiselect_filter(column: str) -> list:
        options = sorted(df[column].dropna().unique().tolist())
        return st.sidebar.multiselect(column.replace("_", " "), options, default=options)

    filters = {
        "Vehicle_Type": multiselect_filter("Vehicle_Type"),
        "Vehicle_Category": multiselect_filter("Vehicle_Category"),
        "Brand": multiselect_filter("Brand"),
        "Model": multiselect_filter("Model"),
        "Fuel_Type": multiselect_filter("Fuel_Type"),
        "Region": multiselect_filter("Region"),
        "State": multiselect_filter("State"),
    }

    promotion = st.sidebar.selectbox("Promotion", ["All", "Yes", "No"])
    filters["Promotion"] = [] if promotion == "All" else [promotion]

    filtered = df.copy()
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
        filtered = filtered[(filtered["Order_Date"] >= start) & (filtered["Order_Date"] <= end)]

    for column, values in filters.items():
        if values:
            filtered = filtered[filtered[column].isin(values)]

    return filtered


def kpi_row(df: pd.DataFrame) -> None:
    total_revenue = float(df["Total_Sales"].sum())
    total_units = int(df["Quantity_Sold"].sum())
    total_orders = len(df)
    total_models = df["Vehicle_ID"].nunique()

    cols = st.columns(4)
    cols[0].metric("Total Sales Revenue", inr_crore(total_revenue))
    cols[1].metric("Total Vehicles Sold", f"{total_units:,}")
    cols[2].metric("Total Orders", f"{total_orders:,}")
    cols[3].metric("Vehicle Models", f"{total_models:,}")


def line_ready(df: pd.DataFrame, x: str, y: str) -> pd.DataFrame:
    return df[[x, y]].copy()
