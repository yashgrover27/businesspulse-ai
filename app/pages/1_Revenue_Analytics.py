"""Revenue Analytics: what changed between two years."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA = Path(__file__).resolve().parents[2] / "data" / "processed"


@st.cache_data
def load_data() -> pd.DataFrame:
    sales = pd.read_parquet(DATA / "sales.parquet")
    product = pd.read_parquet(DATA / "product.parquet")
    df = sales.merge(product[["ProductKey", "CategoryName"]], on="ProductKey")
    df["Revenue"] = df.Quantity * df.NetPrice
    df["Year"] = df.OrderDate.dt.year
    return df


st.set_page_config(page_title="Revenue Analytics", page_icon="📈", layout="wide")
st.title("📈 Why did revenue change?")

try:
    df = load_data()
except FileNotFoundError:
    st.error("Data not found. Run: python -m src.ingest, then python -m src.clean")
    st.stop()

years = list(range(2017, 2026))  # 2016 is a partial year
left, right = st.columns(2)
base = left.selectbox("Compare from", years, index=years.index(2023))
target = right.selectbox("Compare to", years, index=years.index(2024))
if base == target:
    st.info("Choose two different years.")
    st.stop()


def totals(year):
    rows = df[df.Year == year]
    orders = rows.OrderKey.nunique()
    return rows.Revenue.sum(), orders, rows.Revenue.sum() / orders


for col, label, old, new in zip(st.columns(3),
                                ["Revenue", "Orders", "Average order value"],
                                totals(base), totals(target)):
    value = f"{new:,.0f}" if label == "Orders" else f"${new:,.0f}"
    col.metric(label, value, f"{new / old - 1:.1%}", border=True)

cat = (df[df.Year.isin([base, target])]
       .pivot_table(index="CategoryName", columns="Year", values="Revenue",
                    aggfunc="sum", fill_value=0))
cat["Change"] = cat[target] - cat[base]
cat = cat.sort_values("Change").reset_index()

st.subheader(f"Revenue change by category, {base} to {target}")
st.plotly_chart(px.bar(cat, x="Change", y="CategoryName", orientation="h",
                       labels={"CategoryName": "", "Change": "Change (USD)"}))

total = cat.Change.sum()
direction = "fell" if total < 0 else "rose"
mover = cat.iloc[0] if total < 0 else cat.iloc[-1]
st.info(f"Revenue {direction} by ${abs(total):,.0f}. {mover.CategoryName} accounts "
        f"for {mover.Change / total:.0%} of the net change. "
        "This shows where the change happened, not why customers bought differently.")
st.download_button("Download comparison (CSV)", cat.to_csv(index=False),
                   f"category_change_{base}_{target}.csv", "text/csv")

st.sidebar.caption("Prepared by Yash Grover")
