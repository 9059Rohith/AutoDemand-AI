"""Home / overview dashboard page."""

import pandas as pd
import streamlit as st

from common import kpi_row

CRORE = 1e7


def _monthly_units(filtered: pd.DataFrame) -> pd.DataFrame:
    monthly = (
        filtered.groupby("Order_Month_Key", as_index=False)
        .agg(Units=("Quantity_Sold", "sum"))
        .rename(columns={"Order_Month_Key": "Month"})
        .sort_values("Month")
    )
    return monthly


def _monthly_revenue(filtered: pd.DataFrame) -> pd.DataFrame:
    monthly = (
        filtered.groupby("Order_Month_Key", as_index=False)
        .agg(Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE))
        .rename(columns={"Order_Month_Key": "Month"})
        .sort_values("Month")
    )
    return monthly


def _yearly(filtered: pd.DataFrame) -> pd.DataFrame:
    yearly = (
        filtered.groupby("Order_Year", as_index=False)
        .agg(Units=("Quantity_Sold", "sum"), Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE))
        .sort_values("Order_Year")
    )
    yearly["Year"] = yearly["Order_Year"].astype(str)
    return yearly


def _top_brands(filtered: pd.DataFrame) -> pd.DataFrame:
    return (
        filtered.groupby("Brand", as_index=False)
        .agg(Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE), Units=("Quantity_Sold", "sum"))
        .sort_values("Revenue_Crore", ascending=False)
        .head(10)
    )


def _top_states(filtered: pd.DataFrame) -> pd.DataFrame:
    return (
        filtered.groupby("State", as_index=False)
        .agg(Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE), Units=("Quantity_Sold", "sum"))
        .sort_values("Revenue_Crore", ascending=False)
        .head(10)
    )


def dashboard_page(filtered: pd.DataFrame) -> None:
    st.title("Vehicle Sales Analytics")
    st.caption("Synthetic Indian vehicle sales dataset, 2021-2025. For learning and portfolio demonstration only.")

    if filtered.empty:
        st.warning("No data matches the selected filters.")
        return

    kpi_row(filtered)
    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Monthly Units Sold")
        st.line_chart(_monthly_units(filtered), x="Month", y="Units")
    with col2:
        st.subheader("Monthly Revenue")
        st.bar_chart(_monthly_revenue(filtered), x="Month", y="Revenue_Crore")

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Yearly Revenue")
        st.bar_chart(_yearly(filtered), x="Year", y="Revenue_Crore")
    with col4:
        st.subheader("Top Brands by Revenue")
        st.bar_chart(_top_brands(filtered), x="Brand", y="Revenue_Crore")

    st.subheader("Top States by Revenue")
    st.bar_chart(_top_states(filtered), x="State", y="Revenue_Crore")
