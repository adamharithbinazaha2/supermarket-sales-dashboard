import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Supermarket Sales Dashboard", layout="wide")


@st.cache_data
def load_data(source) -> pd.DataFrame:
    df = pd.read_csv(source)
    df["date_parsed"] = pd.to_datetime(df["date_parsed"])
    return df


st.title("Supermarket Sales Interactive Dashboard")
st.caption("BSMS 1306 Introduction to Data Analytics — Mini Project | Adam Harith Bin Azaha (2524357)")

uploaded = st.sidebar.file_uploader("Upload cleaned_supermarket_sales.csv", type=["csv"])
try:
    df = load_data(uploaded if uploaded is not None else "cleaned_supermarket_sales.csv")
except FileNotFoundError:
    st.error("Fail cleaned_supermarket_sales.csv tidak dijumpai. Sila muat naik fail CSV di sidebar.")
    st.stop()

# Sidebar Filters
st.sidebar.header("Filters")
branches = sorted(df["branch"].unique().tolist())
selected_branches = st.sidebar.multiselect("Branch", branches, default=branches)

products = sorted(df["product_line"].unique().tolist())
selected_products = st.sidebar.multiselect("Product Line", products, default=products)

payments = sorted(df["payment_method"].unique().tolist())
selected_payments = st.sidebar.multiselect("Payment Method", payments, default=payments)

min_d, max_d = df["date_parsed"].min().date(), df["date_parsed"].max().date()
date_range = st.sidebar.date_input("Date Range", value=(min_d, max_d), min_value=min_d, max_value=max_d)

filtered = df[
    df["branch"].isin(selected_branches)
    & df["product_line"].isin(selected_products)
    & df["payment_method"].isin(selected_payments)
]
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_d, end_d = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    filtered = filtered[(filtered["date_parsed"] >= start_d) & (filtered["date_parsed"] <= end_d)]

if filtered.empty:
    st.warning("Tiada data sepadan dengan penapis yang dipilih.")
    st.stop()

# KPI Cards
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Invoices", f"{len(filtered):,}")
k2.metric("Total Revenue", f"{filtered['revenue'].sum():,.2f}")
k3.metric("Total Gross Income", f"{filtered['gross_income'].sum():,.2f}")
k4.metric("Average Rating", f"{filtered['rating'].mean():.2f} / 10")

# Row 1 Charts
c1, c2 = st.columns(2)
by_prod = (
    filtered.groupby("product_line", as_index=False)["revenue"]
    .sum()
    .sort_values("revenue", ascending=False)
)
with c1:
    fig_prod = px.bar(
        by_prod,
        x="product_line",
        y="revenue",
        color="product_line",
        title="Total Revenue by Product Line",
        labels={"product_line": "Product Line", "revenue": "Revenue"},
    )
    fig_prod.update_layout(showlegend=False)
    st.plotly_chart(fig_prod, use_container_width=True)

by_date = (
    filtered.groupby("date_parsed", as_index=False)["revenue"]
    .sum()
    .sort_values("date_parsed")
)
with c2:
    fig_trend = px.line(
        by_date,
        x="date_parsed",
        y="revenue",
        title="Daily Revenue Trend",
        labels={"date_parsed": "Date", "revenue": "Revenue"},
    )
    st.plotly_chart(fig_trend, use_container_width=True)

# Row 2 Charts
c3, c4 = st.columns(2)
by_pay = filtered.groupby("payment_method", as_index=False)["revenue"].sum()
with c3:
    fig_pay = px.pie(
        by_pay,
        names="payment_method",
        values="revenue",
        title="Revenue Share by Payment Method",
        hole=0.35,
    )
    st.plotly_chart(fig_pay, use_container_width=True)

with c4:
    fig_rate = px.box(
        filtered,
        x="branch",
        y="rating",
        color="customer_type",
        title="Customer Rating Distribution by Branch & Type",
        labels={"branch": "Branch", "rating": "Rating", "customer_type": "Customer Type"},
    )
    st.plotly_chart(fig_rate, use_container_width=True)

# Row 3 Summary Table
st.subheader("Branch & City Summary")
summary_branch = (
    filtered.groupby(["branch", "city"], as_index=False)
    .agg(
        transactions=("invoice_id", "count"),
        total_revenue=("revenue", "sum"),
        total_gross_income=("gross_income", "sum"),
        avg_rating=("rating", "mean"),
    )
    .round(2)
)
st.dataframe(summary_branch, use_container_width=True)

with st.expander("View Filtered Raw Transactions"):
    st.dataframe(filtered.drop(columns=["date_parsed"]), use_container_width=True)
