"""Streamlit entry point for Vehicle Sales Analytics."""

from pathlib import Path

import pandas as pd
import streamlit as st

# Add project root to Python path so app modules can find src/ scripts.
ROOT = Path(__file__).resolve().parents[1]
import sys

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common import load_inventory, load_sales, sidebar_filters
from dashboard import dashboard_page
from forecast_page import forecast_page
from insights_page import insights_page
from inventory_page import inventory_page
from sales_page import sales_page
from vehicle_page import vehicle_page


st.set_page_config(
    page_title="Vehicle Sales Analytics",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)


PAGES = {
    "Home / Overview Dashboard": dashboard_page,
    "Sales Analysis": sales_page,
    "Vehicle Analysis": vehicle_page,
    "Demand Forecasting": forecast_page,
    "Inventory Analytics": inventory_page,
    "Business Insights": insights_page,
}


def main() -> None:
    sales = load_sales()
    inventory = load_inventory()

    with st.sidebar:
        st.title("Vehicle Sales Analytics")
        st.caption("Synthetic Indian vehicle sales, 2021-2025")
        st.divider()
        page_name = st.radio("Navigation", list(PAGES.keys()))
        st.divider()
        filtered = sidebar_filters(sales)

    page = PAGES[page_name]

    if page_name == "Home / Overview Dashboard":
        page(filtered)
    elif page_name == "Sales Analysis":
        page(filtered)
    elif page_name == "Vehicle Analysis":
        page(filtered)
    elif page_name == "Inventory Analytics":
        page(inventory)
    elif page_name == "Business Insights":
        page(filtered, inventory)
    else:
        page()


if __name__ == "__main__":
    main()
