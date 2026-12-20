# IMPORT5ING THE MODULES AND PACKAGES:

from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from data_utils import load_sales_data

st.markdown("""
<style>
/* Hide Streamlit footer */
footer {
    visibility: hidden;}
/* Hide Streamlit header */
header {
    visibility: hidden;}
/* Hide Deploy button */
.stDeployButton {
    display: none;}
</style>
""", unsafe_allow_html=True)


# PAGE CONFIGURATION
st.set_page_config(
    page_title="Retail Sales Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded")
DATA_PATH = Path(__file__).resolve().parent / "superstore.csv"
# CUSTOM STYLING

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1500px;
        }
        h1 {
            font-size: 2.3rem !important;
            font-weight: 750 !important;
            letter-spacing: -0.7px;
        }
        h2, h3 {
            letter-spacing: -0.3px;
        }
        div[data-testid="stMetric"] {
            background-color: rgba(128, 128, 128, 0.08);
            border: 1px solid rgba(128, 128, 128, 0.20);
            padding: 18px;
            border-radius: 12px;
        }
        div[data-testid="stMetricLabel"] {
            font-size: 0.9rem;
        }
        div[data-testid="stMetricValue"] {
            font-size: 1.65rem;
    
        div[data-testid="stSidebar"] {
            border-right: 1px solid rgba(128, 128, 128, 0.15);
        }
        .subtitle {
            color: #9CA3AF;
            font-size: 1rem;
            margin-top: -8px;
            margin-bottom: 24px;
        }
        .section-caption {
            color: #9CA3AF;
            font-size: 0.85rem;
        }
    </style>
    """,unsafe_allow_html=True)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

@st.cache_data(show_spinner=False)
def load_default_data(path):
    return load_sales_data(path)


def money(value):
    """Format an amount as USD."""
    return f"${value:,.2f}"


def chart_layout(fig, height=380):
    """Apply consistent styling to Plotly charts."""
    fig.update_layout(
        height=height,
        margin=dict(l=15, r=15, t=65, b=20),
        title=dict(
            x=0.02,
            xanchor="left",
            font=dict(size=17),
        ),
        legend_title_text="",
        hoverlabel=dict(namelength=-1),
    )
    return fig


def show_chart(fig):
    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": False,
            "responsive": True,
        },
    )


# =========================================================
# HEADER
# =========================================================

st.title("📊 Retail Sales Analytics Dashboard")

st.markdown(
    """
    <div class="subtitle">
        Explore sales performance, profitability, products, and regional trends.
    </div>
    """,
    unsafe_allow_html=True,
)

# LOAD DATA
st.sidebar.header("📁 Dataset")
uploaded_file = st.sidebar.file_uploader(
    "Upload a retail sales CSV",
    type=["csv"],
    help="Upload a CSV with at least an order date and sales column.")

#EXCEPTION HANDLING
try:
    if uploaded_file is not None:
        df, cleaning_report = load_sales_data(uploaded_file)

    elif DATA_PATH.exists():
        df, cleaning_report = load_default_data(str(DATA_PATH))

    else:
        st.info(
            "No default dataset was found. Upload a retail sales CSV "
            "using the sidebar to get started.")
        st.stop()

except (
    ValueError,
    FileNotFoundError,
    pd.errors.ParserError,
    UnicodeDecodeError) as error:
    st.error(f"Unable to load the dataset: {error}")
    st.stop()

if df.empty:
    st.warning("The dataset contains no usable records.")
    st.stop()

st.sidebar.success(f"{len(df):,} valid records loaded")

with st.sidebar.expander("View data cleaning report"):
    st.write(
        f"Original rows: {cleaning_report['original_rows']:}")
    st.write(
        f"Cleaned rows: {cleaning_report['cleaned_rows']:}")
    st.write(
        f"Duplicate rows detected: "
        f"{cleaning_report['removed_duplicates']:,}")
    st.write(
        f"Invalid dates: {cleaning_report['invalid_date_rows']:}")
    st.write(
        f"Invalid sales values: "
        f"{cleaning_report['invalid_sales_rows']:}")

# SIDEBAR FILTERS


st.sidebar.divider()
st.sidebar.header("🔎 Dashboard Filters")

min_date = df["order_date"].min().date()
max_date = df["order_date"].max().date()

selected_dates = st.sidebar.date_input("Order date range",
                                       value=(min_date, max_date),
                                       min_value=min_date,
                                       max_value=max_date)

if isinstance(selected_dates, (tuple, list)):
    if len(selected_dates) == 2:
        start_date, end_date = selected_dates
    elif len(selected_dates) == 1:
        start_date = end_date = selected_dates[0]
    else:
        start_date, end_date = min_date, max_date
else:
    start_date = end_date = selected_dates

available_regions = sorted(
    df["region"].dropna().unique().tolist())

available_categories = sorted(
    df["category"].dropna().unique().tolist())

selected_regions = st.sidebar.multiselect(
    "Region",
    options=available_regions,
    default=available_regions)

selected_categories = st.sidebar.multiselect(
    "Product category",
    options=available_categories,
    default=available_categories)

filtered_df = df.loc[
    df["order_date"].dt.date.between(start_date, end_date)
    & df["region"].isin(selected_regions)
    & df["category"].isin(selected_categories)].copy()

if filtered_df.empty:
    st.warning(
        "No records match your filters. Select a different date range, "
        "region, or category.")
    st.stop()



# CALCULATE BUSINESS METRICS

total_sales = filtered_df["sales"].sum()
total_profit = filtered_df["profit"].sum()
total_quantity = filtered_df["quantity"].sum()

profit_margin = (
    total_profit / total_sales * 100
    if total_sales != 0
    else 0)

has_order_ids = filtered_df["order_id"].notna().any()
has_customer_ids = filtered_df["customer_id"].notna().any()

if has_order_ids:
    total_orders = filtered_df["order_id"].nunique()
else:
    total_orders = None

if has_customer_ids:
    total_customers = filtered_df["customer_id"].nunique()
else:
    total_customers = None



# KPI CARDS


st.subheader("Business Overview")
k1, k2, k3, k4 = st.columns(4)
k1.metric(
    label="Total Sales",
    value=money(total_sales))
k2.metric(
    label="Total Profit",
    value=money(total_profit))
k3.metric(
    label="Profit Margin",
    value=f"{profit_margin:.2f}%")

k4.metric(
    label="Units Sold",
    value=f"{total_quantity:,.0f}")

if total_orders is not None or total_customers is not None:
    detail_parts = []

    if total_orders is not None:
        detail_parts.append(f"**{total_orders:,}** unique orders")

    if total_customers is not None:
        detail_parts.append(f"**{total_customers:,}** unique customers")

    st.markdown(" · ".join(detail_parts))

else:
    st.caption(
        "Order and customer counts are unavailable because valid IDs "
        "were not found.")
st.divider()


# MONTHLY SALES AND PROFIT TREND

st.subheader("📈 Sales and Profit Trends")
monthly = (
    filtered_df.groupby("month", as_index=False)
    .agg(
        Sales=("sales", "sum"),
        Profit=("profit", "sum")).sort_values("month"))

monthly_long = monthly.melt(
    id_vars="month",
    value_vars=["Sales", "Profit"],
    var_name="Metric",
    value_name="Amount")

fig_trend = px.line(
    monthly_long,
    x="month",
    y="Amount",
    color="Metric",
    markers=True,
    color_discrete_map={
        "Sales": "#38BDF8",
        "Profit": "#34D399"},
    labels={
        "month": "Month",
        "Amount": "Amount (USD)",
        "Metric": "Measure"},
    title="Monthly Revenue and Profit")

fig_trend.update_xaxes(
    type="category",
    tickangle=-35,
    nticks=12)

fig_trend.update_yaxes(
    tickprefix="$",
    tickformat=",.0f",
    gridcolor="rgba(128,128,128,0.18)")

fig_trend.update_traces(
    line=dict(width=3),
    marker=dict(size=5))
chart_layout(fig_trend, height=430)
show_chart(fig_trend)



# CATEGORY AND REGION ANALYSIS


st.divider()
st.subheader("🏷️ Category and Regional Performance")
left, right = st.columns(2)
category_summary = (
    filtered_df.groupby("category", as_index=False)
    .agg(
        Sales=("sales", "sum"),
        Profit=("profit", "sum"),
        Quantity=("quantity", "sum")).sort_values("Sales", ascending=False))

region_summary = (
    filtered_df.groupby("region", as_index=False).agg(
        Sales=("sales", "sum"),
        Profit=("profit", "sum"),
        Quantity=("quantity", "sum")).sort_values("Sales", ascending=False))

with left:
    fig_category = px.bar(
        category_summary,
        x="Sales",
        y="category",
        orientation="h",
        text="Sales",
        title="Sales by Product Category",
        labels={
            "Sales": "Sales (USD)",
            "category": "Category"},color="Sales",color_continuous_scale="Blues")

    fig_category.update_traces(
        texttemplate="$%{x:,.0f}",
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "Category: %{y}<br>"
            "Sales: $%{x:,.2f}"
            "<extra></extra>"))
    fig_category.update_xaxes(
        tickprefix="$",
        tickformat=",.0f",
        gridcolor="rgba(128,128,128,0.18)")
    fig_category.update_yaxes(
        title=None,
        automargin=True,
        categoryorder="total ascending")
    fig_category.update_layout(
        coloraxis_showscale=False,
        margin=dict(l=30, r=100, t=65, b=35))
    chart_layout(fig_category, height=350)
    show_chart(fig_category)

with right:
    fig_region = px.bar(
        region_summary,
        x="region",
        y="Sales",
        title="Sales by Region",
        labels={
            "region": "Region",
            "Sales": "Sales (USD)"}, color="Sales",color_continuous_scale="Teal")

    fig_region.update_traces(
        hovertemplate="%{x}<br>Sales: $%{y:,.2f}<extra></extra>")
    fig_region.update_yaxes(
        tickprefix="$",
        tickformat=",.0f",
        gridcolor="rgba(128,128,128,0.18)")
    fig_region.update_layout(coloraxis_showscale=False)
    chart_layout(fig_region, height=350)
    show_chart(fig_region)

# DISCOUNT AND PROFIT ANALYSIS
st.divider()
st.subheader("💰 Discount and Profit Analysis")

discount_summary = (
    filtered_df.groupby("discount", as_index=False).agg(
        Sales=("sales", "sum"),
        Profit=("profit", "sum"),
        Records=("sales", "size")).sort_values("discount"))
fig_discount = px.scatter(
    discount_summary,
    x="discount",
    y="Profit",
    size="Records",
    color="Profit",
    color_continuous_scale="RdYlGn",
    hover_data={
        "Sales": ":,.2f",
        "Records": True,
        "Profit": ":,.2f"},
    title="Total Profit at Different Discount Levels",
    labels={
        "discount": "Discount",
        "Profit": "Total Profit (USD)",
        "Records": "Transaction Records" })

fig_discount.update_xaxes(
    tickformat=".0%",
    gridcolor="rgba(128,128,128,0.18)")

fig_discount.update_yaxes(
    tickprefix="$",
    tickformat=",.0f",
    gridcolor="rgba(128,128,128,0.18)")

fig_discount.update_layout(coloraxis_showscale=False)

chart_layout(fig_discount, height=390)
show_chart(fig_discount)

st.caption(
    "This chart shows observed relationships between discount levels "
    "and total profit. It does not prove that discounts cause changes "
    "in profit.")



# PRODUCT SUBCATEGORY PERFORMANCE

st.divider()
st.subheader("📦 Product Subcategory Performance")

product_summary = (
    filtered_df.groupby("sub_category", as_index=False)
    .agg(
        Sales=("sales", "sum"),
        Profit=("profit", "sum"),
        Quantity=("quantity", "sum")).sort_values("Sales", ascending=False))

display_summary = product_summary.copy()

display_summary["Sales"] = display_summary["Sales"].map(money)
display_summary["Profit"] = display_summary["Profit"].map(money)
display_summary["Quantity"] = display_summary["Quantity"].map(lambda value: f"{value:,.0f}")

st.dataframe(
    display_summary,
    use_container_width=True,
    hide_index=True)
st.download_button(
    label="⬇️ Download product summary",
    data=product_summary.to_csv(index=False).encode("utf-8"),
    file_name="product_summary.csv",
    mime="text/csv")


# BUSINESS INSIGHTS
st.divider()
st.subheader("💡 Business Insights")

insight1, insight2 = st.columns(2)

best_sales_category = category_summary.loc[
    category_summary["Sales"].idxmax()]

best_profit_category = category_summary.loc[
    category_summary["Profit"].idxmax()]

worst_profit_category = category_summary.loc[
    category_summary["Profit"].idxmin()]

best_sales_region = region_summary.loc[
    region_summary["Sales"].idxmax()]

best_sales_product = product_summary.loc[
    product_summary["Sales"].idxmax()]

with insight1:
    st.markdown("**🏆 Highest sales category**")
    st.write(
        f"{best_sales_category['category']}: "
        f"{money(best_sales_category['Sales'])}")
    st.markdown("**💵 Most profitable category**")
    st.write(
        f"{best_profit_category['category']}: "
        f"{money(best_profit_category['Profit'])}")
    st.markdown("**📍 Highest sales region**")
    st.write(
        f"{best_sales_region['region']}: "
        f"{money(best_sales_region['Sales'])}")

with insight2:
    st.markdown("**⚠️ Lowest profit category**")
    st.write(
        f"{worst_profit_category['category']}: "
        f"{money(worst_profit_category['Profit'])}")

    st.markdown("**📦 Top subcategory by sales**")
    st.write(
        f"{best_sales_product['sub_category']}: "
        f"{money(best_sales_product['Sales'])}")

    st.markdown("**📊 Overall profit margin**")
    st.write(f"{profit_margin:.2f}%")



# DATA EXPLORER AND DOWNLOAD


st.divider()

with st.expander("🔍 Explore filtered transaction data"):
    st.write(f"Showing {len(filtered_df):,} records.")

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True)
    st.download_button(
        label="Download filtered data",
        data=filtered_df.to_csv(index=False).encode("utf-8"),
        file_name="filtered_retail_sales.csv",
        mime="text/csv")

# FOOTER
st.divider()
st.markdown(
    """
    <div style="text-align:center; color:#9CA3AF; padding:10px;">
        Retail Sales Analytics Dashboard · Built with Python,
        Pandas, Plotly & Streamlit
    </div>
    """,unsafe_allow_html=True)
