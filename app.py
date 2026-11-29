"""Streamlit dashboard for the local order processing demo."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_DIR = Path(__file__).resolve().parent
INPUT_DIR = PROJECT_DIR / "data" / "incoming"
OUTPUT_DIR = PROJECT_DIR / "output"
FIELDS = [
    "order_id",
    "customer_id",
    "product",
    "category",
    "quantity",
    "price",
    "event_time",
]

st.set_page_config(page_title="Order Flow", page_icon="📦", layout="wide")


@st.cache_data(ttl=3)
def load_orders() -> tuple[pd.DataFrame, int, int]:
    """Load input JSON files and any Parquet output currently on disk."""
    input_rows = []
    input_files = list(INPUT_DIR.glob("*.json")) if INPUT_DIR.exists() else []
    for file_path in sorted(input_files):
        try:
            with file_path.open(encoding="utf-8") as file:
                row = json.load(file)
            if isinstance(row, dict):
                input_rows.append(row)
        except (OSError, json.JSONDecodeError):
            continue

    parquet_files = list(OUTPUT_DIR.glob("part-*.parquet")) if OUTPUT_DIR.exists() else []
    output_rows = pd.DataFrame(columns=FIELDS)
    if parquet_files:
        try:
            output_rows = pd.read_parquet(OUTPUT_DIR)
        except (ImportError, OSError, ValueError):
            st.warning("Parquet output exists but could not be read. Check the local PyArrow installation.")

    if output_rows.empty and input_rows:
        # Show incoming data until the Spark stream has written its first results.
        output_rows = pd.DataFrame(input_rows)

    return output_rows, len(input_files), len(parquet_files)


st.title("📦 Order Flow")
st.caption("Real-time order processing · Local Spark Structured Streaming demo")

if st.button("↻ Refresh data"):
    load_orders.clear()

orders, input_file_count, parquet_file_count = load_orders()

if orders.empty:
    st.info("No order data found yet. Start the Spark stream, then run the order generator.")
    st.code("python src/streaming_file.py\npython src/generate_orders.py", language="bash")
else:
    orders = orders.reindex(columns=[*FIELDS, *[c for c in orders.columns if c not in FIELDS]])
    orders["price"] = pd.to_numeric(orders.get("price"), errors="coerce")
    orders["quantity"] = pd.to_numeric(orders.get("quantity"), errors="coerce")

    metric1, metric2, metric3, metric4 = st.columns(4)
    metric1.metric("Orders processed", f"{len(orders):,}")
    metric2.metric("Order value", f"${(orders['price'].fillna(0) * orders['quantity'].fillna(0)).sum():,.0f}")
    metric3.metric("Input files", f"{input_file_count:,}")
    metric4.metric("Parquet parts", f"{parquet_file_count:,}")

    left, right = st.columns([1.4, 1])
    with left:
        st.subheader("Orders by category")
        category_counts = orders["category"].fillna("Uncategorized").value_counts()
        st.bar_chart(category_counts)
    with right:
        st.subheader("Top products")
        product_counts = orders["product"].fillna("Unknown").value_counts().head(8)
        st.bar_chart(product_counts)

    st.subheader("Recent orders")
    display = orders.copy()
    if "event_time" in display:
        display = display.sort_values("event_time", ascending=False, na_position="last")
    st.dataframe(display, use_container_width=True, hide_index=True)

    st.caption("Dashboard data is read from data/incoming and output. Use Refresh data after new batches arrive.")
