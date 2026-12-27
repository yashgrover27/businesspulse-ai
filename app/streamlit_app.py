"""BusinessPulse AI: Executive Overview."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA = Path(__file__).resolve().parents[1] / "data" / "processed"


@st.cache_data
def load_data() -> pd.DataFrame:
    sales = pd.read_parquet(DATA / "sales.parquet")
    product = pd.read_parquet(DATA / "product.parquet")
    df = sales.merge(product[["ProductKey", "CategoryName"]], on="ProductKey")
    df["Revenue"] = df.Quantity * df.NetPrice
    df["Profit"] = df.Quantity * (df.NetPrice - df.UnitCost)
    return df


st.set_page_config(page_title="BusinessPulse AI", page_icon="📊", layout="wide")
st.title("📊 BusinessPulse AI")
st.caption("Executive Overview · Synthetic Contoso data · Profit means gross profit")

try:
    df = load_data()
except FileNotFoundError:
    st.error("Data not found. Run: python -m src.ingest, then python -m src.clean")
    st.stop()

first, last = df.OrderDate.min().date(), df.OrderDate.max().date()
picked = st.sidebar.date_input("Order date range", (first, last),
                               min_value=first, max_value=last)
if len(picked) != 2:
    st.info("Select both a start and an end date.")
    st.stop()

view = df[df.OrderDate.between(pd.Timestamp(picked[0]), pd.Timestamp(picked[1]))]
if view.empty:
    st.warning("No sales in this period.")
    st.stop()

revenue, profit = view.Revenue.sum(), view.Profit.sum()
a, b, c, d = st.columns(4)
a.metric("Revenue", f"${revenue / 1e6:,.2f}M", border=True)
b.metric("Gross profit", f"${profit / 1e6:,.2f}M", border=True)
c.metric("Gross margin", f"{profit / revenue:.1%}" if revenue else "n/a", border=True)
d.metric("Orders", f"{view.OrderKey.nunique():,}", border=True)

monthly = view.groupby(view.OrderDate.dt.to_period("M").dt.to_timestamp())[
    ["Revenue", "Profit"]].sum().reset_index()
st.subheader("Monthly revenue and gross profit")
st.plotly_chart(px.line(monthly, x="OrderDate", y=["Revenue", "Profit"],
                        labels={"OrderDate": "Month", "value": "USD", "variable": ""}))

category = view.groupby("CategoryName", as_index=False).Revenue.sum()
st.subheader("Revenue by category")
st.plotly_chart(px.bar(category.sort_values("Revenue"), x="Revenue", y="CategoryName",
                       orientation="h", labels={"CategoryName": ""}))
st.download_button("Download category report (CSV)",
                   category.to_csv(index=False), "category_revenue.csv", "text/csv")

st.sidebar.caption("Prepared by Yash Grover")
