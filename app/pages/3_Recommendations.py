"""Business recommendations built from the data."""
from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parents[2] / "data" / "processed"


@st.cache_data
def evidence() -> dict:
    s = pd.read_parquet(DATA / "sales.parquet")
    p = pd.read_parquet(DATA / "product.parquet")
    s["Revenue"] = s.Quantity * s.NetPrice
    s["Profit"] = s.Quantity * (s.NetPrice - s.UnitCost)
    s = s.merge(p[["ProductKey", "CategoryName"]], on="ProductKey")

    year = s.OrderDate.dt.year
    cat = (s[year == 2024].groupby("CategoryName").Revenue.sum()
           - s[year == 2023].groupby("CategoryName").Revenue.sum())

    prod = s.groupby("ProductKey")[["Revenue", "Profit"]].sum()
    margin = prod.Profit.sum() / prod.Revenue.sum()
    weak = prod[(prod.Revenue >= prod.Revenue.quantile(0.8))
                & (prod.Profit / prod.Revenue < margin)]

    cust = s.groupby("CustomerKey").agg(last=("OrderDate", "max"),
                                        orders=("OrderKey", "nunique"),
                                        value=("Revenue", "sum"))
    # Same segment as SQL Q5: stalest third by recency, top third by spend
    n = len(cust)
    size, extra = divmod(n, 3)
    stalest = cust.sort_values("last", kind="stable").index[:size + (extra > 0)]
    top_value = cust.sort_values("value", kind="stable").index[-(size + (extra > 2)):]
    high = cust.loc[stalest.intersection(top_value)]

    return {"category": cat.idxmin(), "drop": -cat.min(),
            "share": cat.min() / cat.sum(), "weak": len(weak),
            "weak_revenue": weak.Revenue.sum(), "margin": margin,
            "idle": len(high), "idle_value": high.value.sum(),
            "order_value": high.value.sum() / high.orders.sum()}


st.set_page_config(page_title="Recommendations", page_icon="✅", layout="wide")
st.title("✅ What should management do?")
st.caption("Synthetic data. Impact figures are what-if scenarios, not forecasts.")

try:
    e = evidence()
except FileNotFoundError:
    st.error("Data not found. Run: python -m src.ingest, then python -m src.clean")
    st.stop()

cards = [
    (f"1. Investigate the {e['category']} decline",
     "Revenue fell sharply from 2023 to 2024.",
     f"{e['category']} lost ${e['drop']:,.0f}, {e['share']:.0%} of the net fall.",
     f"If 10% of that loss were won back: about ${0.1 * e['drop']:,.0f} a year.",
     "Break it down by subcategory and country before choosing a fix."),
    ("2. Review low-margin best sellers",
     "Some high-revenue products earn less than average.",
     f"{e['weak']} top-20% products are below the {e['margin']:.1%} company margin.",
     f"If their margin rose 1 point with unchanged sales: about "
     f"${0.01 * e['weak_revenue']:,.0f} across the full data period.",
     "Check supplier cost, then test price changes on a few products."),
    ("3. Test a win-back campaign",
     "Many high-value customers have not ordered for a long time.",
     f"{e['idle']:,} customers, ${e['idle_value']:,.0f} past revenue.",
     f"If 2% placed one order of their usual size: about "
     f"${0.02 * e['idle'] * e['order_value']:,.0f} revenue.",
     "Run a small test with a control group and measure the difference."),
]
for title, problem, proof, impact, action in cards:
    with st.container(border=True):
        st.subheader(title)
        st.markdown(f"**Problem:** {problem}\n\n**Evidence:** {proof}\n\n"
                    f"**Potential impact:** {impact}\n\n**Action:** {action}"
                    .replace("$", "\\$"))

report = pd.DataFrame(cards, columns=["Recommendation", "Problem", "Evidence",
                                      "Scenario", "Action"])
st.download_button("Download recommendations (CSV)", report.to_csv(index=False),
                   "recommendations.csv", "text/csv")

st.sidebar.caption("Prepared by Yash Grover")
