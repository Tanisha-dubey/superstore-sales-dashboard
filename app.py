import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Superstore Sales Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# LOAD DATA
# =========================================================

@st.cache_data
def load_data():

    df = pd.read_csv(
        "Sample - Superstore.csv",
        encoding="latin1"
    )

    # Clean column names
    df.columns = (
        df.columns
        .str.strip()
        .str.replace(" ", "_")
        .str.replace("-", "_")
        .str.lower()
    )

    # Dates
    df["order_date"] = pd.to_datetime(
        df["order_date"],
        errors="coerce"
    )

    if "ship_date" in df.columns:
        df["ship_date"] = pd.to_datetime(
            df["ship_date"],
            errors="coerce"
        )

    # Numeric columns
    for column in [
        "sales",
        "quantity",
        "discount",
        "profit"
    ]:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    return df


# =========================================================
# LOAD DATA
# =========================================================

try:

    df = load_data()

except FileNotFoundError:

    st.error(
        "❌ Sample - Superstore.csv was not found."
    )

    st.info(
        "Put Sample - Superstore.csv in the same folder as app.py."
    )

    st.stop()

except Exception as e:

    st.error(
        f"Error loading dataset: {e}"
    )

    st.stop()


# =========================================================
# CREATE DATE COLUMNS
# =========================================================

df["year"] = df["order_date"].dt.year

df["month"] = df["order_date"].dt.month

df["month_name"] = df["order_date"].dt.strftime("%b")

df["year_month"] = (
    df["order_date"]
    .dt.to_period("M")
    .astype(str)
)

df["profit_margin"] = np.where(
    df["sales"] != 0,
    df["profit"] / df["sales"] * 100,
    0
)


# =========================================================
# TITLE
# =========================================================

st.title("📊 Superstore Sales Analytics")

st.caption(
    "Executive Dashboard • Sales • Profit • Customers • Products • Regions"
)


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("🎛️ Dashboard Filters")

st.sidebar.divider()


# Date

min_date = df["order_date"].min().date()

max_date = df["order_date"].max().date()

date_range = st.sidebar.date_input(
    "📅 Order Date",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)


# Region

regions = sorted(
    df["region"]
    .dropna()
    .unique()
    .tolist()
)

selected_regions = st.sidebar.multiselect(
    "🌎 Region",
    regions,
    default=regions
)


# Category

categories = sorted(
    df["category"]
    .dropna()
    .unique()
    .tolist()
)

selected_categories = st.sidebar.multiselect(
    "🛒 Category",
    categories,
    default=categories
)


# Segment

segments = sorted(
    df["segment"]
    .dropna()
    .unique()
    .tolist()
)

selected_segments = st.sidebar.multiselect(
    "👥 Customer Segment",
    segments,
    default=segments
)


# Ship mode

ship_modes = sorted(
    df["ship_mode"]
    .dropna()
    .unique()
    .tolist()
)

selected_ship_modes = st.sidebar.multiselect(
    "🚚 Ship Mode",
    ship_modes,
    default=ship_modes
)


# =========================================================
# APPLY FILTERS
# =========================================================

filtered_df = df.copy()


if len(date_range) == 2:

    start_date = pd.to_datetime(
        date_range[0]
    )

    end_date = (
        pd.to_datetime(date_range[1])
        + pd.Timedelta(days=1)
    )

    filtered_df = filtered_df[
        (filtered_df["order_date"] >= start_date)
        &
        (filtered_df["order_date"] < end_date)
    ]


filtered_df = filtered_df[
    filtered_df["region"].isin(selected_regions)
]


filtered_df = filtered_df[
    filtered_df["category"].isin(selected_categories)
]


filtered_df = filtered_df[
    filtered_df["segment"].isin(selected_segments)
]


filtered_df = filtered_df[
    filtered_df["ship_mode"].isin(selected_ship_modes)
]


# =========================================================
# EMPTY DATA CHECK
# =========================================================

if filtered_df.empty:

    st.warning(
        "⚠️ No data found for the selected filters."
    )

    st.stop()


# =========================================================
# KPI CALCULATIONS
# =========================================================

total_sales = filtered_df["sales"].sum()

total_profit = filtered_df["profit"].sum()

total_quantity = filtered_df["quantity"].sum()

total_orders = filtered_df["order_id"].nunique()

profit_margin = (
    total_profit / total_sales * 100
    if total_sales != 0
    else 0
)


# =========================================================
# BUSINESS OVERVIEW
# =========================================================

st.header("📌 Business Overview")


kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)


with kpi1:

    with st.container(border=True):

        st.caption("💰 TOTAL SALES")

        st.metric(
            label="",
            value=f"${total_sales:,.2f}"
        )


with kpi2:

    with st.container(border=True):

        st.caption("📈 TOTAL PROFIT")

        st.metric(
            label="",
            value=f"${total_profit:,.2f}"
        )


with kpi3:

    with st.container(border=True):

        st.caption("📦 QUANTITY SOLD")

        st.metric(
            label="",
            value=f"{total_quantity:,.0f}"
        )


with kpi4:

    with st.container(border=True):

        st.caption("🧾 TOTAL ORDERS")

        st.metric(
            label="",
            value=f"{total_orders:,}"
        )


with kpi5:

    with st.container(border=True):

        st.caption("📊 PROFIT MARGIN")

        st.metric(
            label="",
            value=f"{profit_margin:.2f}%"
        )


# =========================================================
# SALES TREND
# =========================================================

st.divider()

st.header("📈 Sales & Profit Trend")


monthly_data = (
    filtered_df
    .groupby("year_month")
    .agg(
        Sales=("sales", "sum"),
        Profit=("profit", "sum")
    )
    .reset_index()
)


fig = go.Figure()


fig.add_trace(
    go.Scatter(
        x=monthly_data["year_month"],
        y=monthly_data["Sales"],
        mode="lines+markers",
        name="Sales"
    )
)


fig.add_trace(
    go.Scatter(
        x=monthly_data["year_month"],
        y=monthly_data["Profit"],
        mode="lines+markers",
        name="Profit"
    )
)


fig.update_layout(
    template="plotly_dark",
    height=450,
    xaxis_title="Month",
    yaxis_title="Amount",
    hovermode="x unified"
)


st.plotly_chart(
    fig,
    use_container_width=True
)


# =========================================================
# CATEGORY PERFORMANCE
# =========================================================

st.header("🛒 Category Performance")


category_data = (
    filtered_df
    .groupby("category")
    .agg(
        Sales=("sales", "sum"),
        Profit=("profit", "sum")
    )
    .reset_index()
)


col1, col2 = st.columns(2)


with col1:

    fig = px.bar(
        category_data,
        x="category",
        y="Sales",
        text_auto=".2s",
        title="Sales by Category",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


with col2:

    fig = px.bar(
        category_data,
        x="category",
        y="Profit",
        text_auto=".2s",
        title="Profit by Category",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =========================================================
# SUB-CATEGORY
# =========================================================

st.header("📦 Sub-Category Analysis")


subcategory_data = (
    filtered_df
    .groupby("sub_category")
    .agg(
        Sales=("sales", "sum"),
        Profit=("profit", "sum")
    )
    .reset_index()
    .sort_values(
        "Sales",
        ascending=False
    )
)


fig = px.bar(
    subcategory_data.sort_values("Sales"),
    x="Sales",
    y="sub_category",
    orientation="h",
    text_auto=".2s",
    title="Sales by Sub-Category",
    template="plotly_dark"
)


fig.update_layout(
    height=500
)


st.plotly_chart(
    fig,
    use_container_width=True
)


# =========================================================
# REGION
# =========================================================

st.header("🌎 Regional Performance")


region_data = (
    filtered_df
    .groupby("region")
    .agg(
        Sales=("sales", "sum"),
        Profit=("profit", "sum")
    )
    .reset_index()
)


col1, col2 = st.columns(2)


with col1:

    fig = px.pie(
        region_data,
        names="region",
        values="Sales",
        title="Sales Distribution by Region",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


with col2:

    fig = px.bar(
        region_data,
        x="region",
        y="Profit",
        text_auto=".2s",
        title="Profit by Region",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =========================================================
# CUSTOMER SEGMENT
# =========================================================

st.header("👥 Customer Segment Analysis")


segment_data = (
    filtered_df
    .groupby("segment")
    .agg(
        Sales=("sales", "sum"),
        Profit=("profit", "sum"),
        Quantity=("quantity", "sum")
    )
    .reset_index()
)


col1, col2 = st.columns(2)


with col1:

    fig = px.bar(
        segment_data,
        x="segment",
        y="Sales",
        text_auto=".2s",
        title="Sales by Customer Segment",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


with col2:

    fig = px.bar(
        segment_data,
        x="segment",
        y="Profit",
        text_auto=".2s",
        title="Profit by Customer Segment",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =========================================================
# TOP PRODUCTS
# =========================================================

st.header("🏆 Top 10 Products")


top_products = (
    filtered_df
    .groupby("product_name")
    .agg(
        Sales=("sales", "sum"),
        Profit=("profit", "sum")
    )
    .reset_index()
    .sort_values(
        "Sales",
        ascending=False
    )
    .head(10)
)


fig = px.bar(
    top_products.sort_values("Sales"),
    x="Sales",
    y="product_name",
    orientation="h",
    text_auto=".2s",
    title="Top 10 Products by Sales",
    template="plotly_dark"
)


fig.update_layout(
    height=500
)


st.plotly_chart(
    fig,
    use_container_width=True
)


# =========================================================
# TOP CUSTOMERS
# =========================================================

st.header("👑 Top 10 Customers")


top_customers = (
    filtered_df
    .groupby("customer_name")
    .agg(
        Sales=("sales", "sum"),
        Profit=("profit", "sum")
    )
    .reset_index()
    .sort_values(
        "Sales",
        ascending=False
    )
    .head(10)
)


fig = px.bar(
    top_customers.sort_values("Sales"),
    x="Sales",
    y="customer_name",
    orientation="h",
    text_auto=".2s",
    title="Top 10 Customers by Sales",
    template="plotly_dark"
)


fig.update_layout(
    height=500
)


st.plotly_chart(
    fig,
    use_container_width=True
)


# =========================================================
# DISCOUNT VS PROFIT
# =========================================================

st.header("💸 Discount vs Profit")


fig = px.scatter(
    filtered_df,
    x="discount",
    y="profit",
    size="sales",
    hover_data=[
        "category",
        "sub_category",
        "product_name"
    ],
    title="Relationship Between Discount and Profit",
    template="plotly_dark"
)


fig.update_layout(
    height=500
)


st.plotly_chart(
    fig,
    use_container_width=True
)


# =========================================================
# LOSS MAKING PRODUCTS
# =========================================================

st.header("⚠️ Loss-Making Products")


loss_products = (
    filtered_df
    .groupby("product_name")
    .agg(
        Sales=("sales", "sum"),
        Profit=("profit", "sum")
    )
    .reset_index()
)


loss_products = (
    loss_products[
        loss_products["Profit"] < 0
    ]
    .sort_values(
        "Profit",
        ascending=True
    )
    .head(10)
)


if not loss_products.empty:

    fig = px.bar(
        loss_products,
        x="Profit",
        y="product_name",
        orientation="h",
        text_auto=".2s",
        title="Top Loss-Making Products",
        template="plotly_dark"
    )

    fig.update_layout(
        height=500
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:

    st.success(
        "No loss-making products found."
    )


# =========================================================
# BUSINESS INSIGHTS
# =========================================================

st.divider()

st.header("💡 Business Insights")


# Best category

category_sales = (
    filtered_df
    .groupby("category")["sales"]
    .sum()
)

best_category = category_sales.idxmax()

best_category_sales = category_sales.max()


# Most profitable category

category_profit = (
    filtered_df
    .groupby("category")["profit"]
    .sum()
)

best_profit_category = category_profit.idxmax()

best_profit_category_value = category_profit.max()


# Best region

region_sales = (
    filtered_df
    .groupby("region")["sales"]
    .sum()
)

best_region = region_sales.idxmax()

best_region_sales = region_sales.max()


# Best sub-category

subcategory_profit = (
    filtered_df
    .groupby("sub_category")["profit"]
    .sum()
)

best_subcategory = subcategory_profit.idxmax()

best_subcategory_profit = subcategory_profit.max()


# Best month

monthly_sales = (
    filtered_df
    .groupby("year_month")["sales"]
    .sum()
)

best_month = monthly_sales.idxmax()

best_month_sales = monthly_sales.max()


# =========================================================
# INSIGHT CARDS
# =========================================================

col1, col2 = st.columns(2)


with col1:

    with st.container(border=True):

        st.subheader("🔥 Best Sales Category")

        st.markdown(
            f"### {best_category}"
        )

        st.metric(
            "Sales",
            f"${best_category_sales:,.2f}"
        )

        st.caption(
            "Highest revenue-generating category."
        )


with col2:

    with st.container(border=True):

        st.subheader("💰 Most Profitable Category")

        st.markdown(
            f"### {best_profit_category}"
        )

        st.metric(
            "Profit",
            f"${best_profit_category_value:,.2f}"
        )

        st.caption(
            "Category generating the highest total profit."
        )


col1, col2 = st.columns(2)


with col1:

    with st.container(border=True):

        st.subheader("🌎 Best Performing Region")

        st.markdown(
            f"### {best_region}"
        )

        st.metric(
            "Sales",
            f"${best_region_sales:,.2f}"
        )

        st.caption(
            "Region generating the highest sales."
        )


with col2:

    with st.container(border=True):

        st.subheader("📦 Most Profitable Sub-Category")

        st.markdown(
            f"### {best_subcategory}"
        )

        st.metric(
            "Profit",
            f"${best_subcategory_profit:,.2f}"
        )

        st.caption(
            "Sub-category contributing the highest profit."
        )


with st.container(border=True):

    st.subheader("📅 Highest Sales Month")

    st.markdown(
        f"### {best_month}"
    )

    st.metric(
        "Sales",
        f"${best_month_sales:,.2f}"
    )

    st.caption(
        "Highest monthly sales recorded in the selected period."
    )


# =========================================================
# DATA QUALITY
# =========================================================

st.divider()

st.header("🧹 Data Quality")


col1, col2, col3 = st.columns(3)


with col1:

    st.metric(
        "Total Rows",
        f"{len(filtered_df):,}"
    )


with col2:

    missing_values = (
        filtered_df
        .isnull()
        .sum()
        .sum()
    )

    st.metric(
        "Missing Values",
        f"{missing_values:,}"
    )


with col3:

    duplicate_rows = (
        filtered_df
        .duplicated()
        .sum()
    )

    st.metric(
        "Duplicate Rows",
        f"{duplicate_rows:,}"
    )


# =========================================================
# DATA PREVIEW
# =========================================================

with st.expander("👀 View Filtered Dataset"):

    st.dataframe(
        filtered_df,
        use_container_width=True,
        height=400
    )


# =========================================================
# DOWNLOAD
# =========================================================

st.header("⬇️ Download Data")


csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8")


st.download_button(
    label="📥 Download Filtered CSV",
    data=csv_data,
    file_name="superstore_filtered_data.csv",
    mime="text/csv"
)


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "📊 Superstore Sales Analytics Dashboard"
)

st.caption(
    "Built with Python • Pandas • Plotly • Streamlit • Data Analysis Portfolio Project"
)