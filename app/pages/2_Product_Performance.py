"""Product Performance: high revenue but low margin."""
from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parents[2] / "data" / "processed"


@st.cache_data
def load_products() -> pd.DataFrame:
    s = pd.read_parquet(DATA / "sales.parquet")
    p = pd.read_parquet(DATA / "product.parquet")
    s["Revenue"] = s.Quantity * s.NetPrice
    s["Profit"] = s.Quantity * (s.NetPrice - s.UnitCost)
    t = s.groupby("ProductKey")[["Revenue", "Profit"]].sum().reset_index()
    t = t.merge(p[["ProductKey", "ProductName", "CategoryName"]], on="ProductKey")
    t["Margin %"] = 100 * t.Profit / t.Revenue
    return t


st.set_page_config(page_title="Product Performance", page_icon="📦", layout="wide")
st.title("📦 High revenue, low margin")

try:
    t = load_products()
except FileNotFoundError:
    st.error("Data not found. Run: python -m src.ingest, then python -m src.clean")
    st.stop()

company = 100 * t.Profit.sum() / t.Revenue.sum()
top = t[t.Revenue >= t.Revenue.quantile(0.8)]
weak = top[top["Margin %"] < company].sort_values("Margin %")

a, b, c = st.columns(3)
a.metric("Company gross margin", f"{company:.1f}%", border=True)
b.metric("Top 20% products by revenue", f"{len(top):,}", border=True)
c.metric("Of those, below-average margin", f"{len(weak):,}", border=True)

category = st.selectbox("Category", ["All"] + sorted(weak.CategoryName.unique()))
view = weak if category == "All" else weak[weak.CategoryName == category]
table = view[["ProductName", "CategoryName", "Revenue", "Profit", "Margin %"]].round(1)
st.dataframe(table, hide_index=True)
st.download_button("Download list (CSV)", table.to_csv(index=False),
                   "low_margin_products.csv", "text/csv")

st.info("Suggested action: review pricing and supplier cost for these products. "
        "They are still profitable; the effect of any price change is untested.")

st.sidebar.caption("Prepared by Yash Grover")
