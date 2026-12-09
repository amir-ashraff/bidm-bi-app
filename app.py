from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA_PATH = Path(__file__).parent / "data" / "egypt_retail_sales.csv"

st.set_page_config(page_title="Egypt Retail BI Dashboard", page_icon="📊", layout="wide")


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["order_date"])
    df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    return df


def kpis(d: pd.DataFrame) -> dict:
    sales, profit = d["sales"].sum(), d["profit"].sum()
    orders = d["order_id"].nunique()
    return {
        "sales": sales,
        "profit": profit,
        "margin": profit / sales * 100 if sales else 0.0,
        "orders": orders,
        "aov": sales / orders if orders else 0.0,
    }


def pct_delta(cur: float, prev: float):
    return f"{(cur - prev) / prev * 100:+.1f}%" if prev else None


df = load_data(DATA_PATH)

# ---------------- Sidebar filters ----------------
st.sidebar.header("🔎 Filters")
min_d, max_d = df["order_date"].min().date(), df["order_date"].max().date()
default_start = max(min_d, max_d - pd.Timedelta(days=364))
date_range = st.sidebar.date_input("Order date", (default_start, max_d), min_value=min_d, max_value=max_d)
categories = st.sidebar.multiselect("Category", sorted(df["category"].unique()), default=sorted(df["category"].unique()))
cities = st.sidebar.multiselect("City", sorted(df["city"].unique()), default=sorted(df["city"].unique()))
segments = st.sidebar.multiselect("Segment", sorted(df["segment"].unique()), default=sorted(df["segment"].unique()))

st.title("📊 Egypt Retail Executive BI Dashboard")
st.caption("Interactive sales & profitability analysis - use the sidebar filters to slice the data.")

if not isinstance(date_range, tuple) or len(date_range) != 2:
    st.info("Select both a start and an end date to continue.")
    st.stop()

start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
base = df[df["category"].isin(categories) & df["city"].isin(cities) & df["segment"].isin(segments)]
fdf = base[(base["order_date"] >= start) & (base["order_date"] <= end)]

# Empty-state handling
if fdf.empty:
    st.warning("No data matches the current filters. Widen the date range or select more categories, cities or segments.")
    st.stop()

# ---------------- KPI cards (delta vs previous period of equal length) ----------------
length = (end - start).days + 1
prev_end = start - pd.Timedelta(days=1)
prev_start = prev_end - pd.Timedelta(days=length - 1)
prev = base[(base["order_date"] >= prev_start) & (base["order_date"] <= prev_end)]
cur_k, prev_k = kpis(fdf), kpis(prev)
has_prev = not prev.empty

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Sales", f"{cur_k['sales']:,.0f} EGP", pct_delta(cur_k["sales"], prev_k["sales"]) if has_prev else None)
c2.metric("Total Profit", f"{cur_k['profit']:,.0f} EGP", pct_delta(cur_k["profit"], prev_k["profit"]) if has_prev else None)
c3.metric("Profit Margin", f"{cur_k['margin']:.1f}%", f"{cur_k['margin'] - prev_k['margin']:+.1f} pp" if has_prev else None)
c4.metric("Orders", f"{cur_k['orders']:,}", pct_delta(cur_k["orders"], prev_k["orders"]) if has_prev else None)
c5.metric("Avg Order Value", f"{cur_k['aov']:,.0f} EGP", pct_delta(cur_k["aov"], prev_k["aov"]) if has_prev else None)
st.caption("Deltas compare with the previous period of equal length" + ("." if has_prev else " (not available - no earlier data)."))

# ---------------- Automated insight ----------------
cat_profit = fdf.groupby("category")["profit"].sum().sort_values(ascending=False)
month_sales = fdf.groupby("month")["sales"].sum()
order_margin = fdf.assign(m=fdf["profit"] / fdf["sales"])
corr = order_margin["discount"].corr(order_margin["m"]) if order_margin["discount"].nunique() > 1 else float("nan")
insight = (
    f"💡 **{cat_profit.index[0]}** is the most profitable category ({cat_profit.iloc[0]:,.0f} EGP). "
    f"Peak sales month: **{month_sales.idxmax():%b %Y}** ({month_sales.max():,.0f} EGP)."
)
if pd.notna(corr):
    insight += f" Discounts and margin have a correlation of **{corr:.2f}**" + (
        " - deeper discounts are eroding profit." if corr < -0.2 else ".")
st.info(insight)

# ---------------- Visuals ----------------
st.subheader("📈 Trend: Is growth profitable every month?")
trend = fdf.groupby("month")[["sales", "profit"]].sum().reset_index().melt("month", var_name="Metric", value_name="EGP")
st.plotly_chart(px.line(trend, x="month", y="EGP", color="Metric", markers=True), width="stretch")

left, right = st.columns(2)
with left:
    st.subheader("🏷️ Comparison: Category scale vs. margin")
    cat = fdf.groupby("category").agg(sales=("sales", "sum"), profit=("profit", "sum")).reset_index()
    cat["margin_%"] = cat["profit"] / cat["sales"] * 100
    fig = px.bar(cat.sort_values("sales", ascending=False), x="category", y="sales", color="margin_%",
                 color_continuous_scale="RdYlGn", text_auto=".2s")
    st.plotly_chart(fig, width="stretch")
with right:
    st.subheader("🔍 Drilldown: Category → Sub-category")
    sub = fdf.groupby(["category", "sub_category"]).agg(sales=("sales", "sum"), profit=("profit", "sum")).reset_index()
    sub["margin_%"] = sub["profit"] / sub["sales"] * 100
    fig = px.sunburst(sub, path=["category", "sub_category"], values="sales", color="margin_%",
                      color_continuous_scale="RdYlGn")
    st.plotly_chart(fig, width="stretch")

st.subheader("🔗 Relationship: Does discounting hurt margin?")
rel = fdf.groupby(["sub_category", "city"]).agg(sales=("sales", "sum"), profit=("profit", "sum"),
                                                  discount=("discount", "mean")).reset_index()
rel["margin_%"] = rel["profit"] / rel["sales"] * 100
rel["avg_discount_%"] = rel["discount"] * 100
fig = px.scatter(rel, x="avg_discount_%", y="margin_%", size="sales", color="sub_category",
                 hover_data=["city"], trendline="ols" if len(rel) >= 3 else None, trendline_scope="overall")
st.plotly_chart(fig, width="stretch")

# ---------------- Data & download ----------------
with st.expander("📄 View filtered data"):
    st.dataframe(fdf.drop(columns="month").head(500), width="stretch")
st.download_button("⬇️ Download filtered CSV", fdf.drop(columns="month").to_csv(index=False).encode("utf-8"),
                   file_name="filtered_sales.csv", mime="text/csv")
