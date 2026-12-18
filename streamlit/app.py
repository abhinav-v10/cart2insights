"""Cart2Insights - Streamlit dashboard.

Run from the project folder:   streamlit run streamlit/app.py

Structure: the sidebar holds the page menu and the filters; every page is one small function
that runs its SQL (queries.py), then draws KPIs, charts and tables.
"""
import pandas as pd
import plotly.express as px
import streamlit as st

import queries
from styles import apply_styles, show_brand
from database import database_name
from utils import (bar_chart, format_money, format_number, get_cached_engine, line_chart,
                   make_filter_params, run_query, short_id, show_empty_message)

st.set_page_config(page_title="Cart2Insights", page_icon=":bar_chart:", layout="wide")

PAGES = ["Business Overview", "Sales", "Customers", "Sellers & Products", "Delivery", "Customer Experience"]


# ------------------------------------------------------------------ sidebar
def build_sidebar():
    """Draw the sidebar (page menu + filters) and return (page name, filter parameters)."""
    show_brand()

    # Optional: open a page directly with a link such as  ...?page=Delivery
    requested_page = st.query_params.get("page", PAGES[0])
    start_index = PAGES.index(requested_page) if requested_page in PAGES else 0
    page = st.sidebar.radio("Go to", PAGES, index=start_index)

    st.sidebar.header("Filters")
    date_range = run_query(queries.DATE_RANGE)
    first_date = pd.to_datetime(date_range["first_date"].iloc[0]).date()
    last_date = pd.to_datetime(date_range["last_date"].iloc[0]).date()
    chosen_dates = st.sidebar.date_input("Purchase date range", value=(first_date, last_date),
                                         min_value=first_date, max_value=last_date)

    categories = ["All"] + run_query(queries.CATEGORIES)["category_english"].tolist()
    states = ["All"] + run_query(queries.STATES)["customer_state"].tolist()
    category = st.sidebar.selectbox("Product category", categories)
    state = st.sidebar.selectbox("Customer state", states)

    # While the user is still picking the second date, date_input returns only one date
    if len(chosen_dates) != 2:
        st.sidebar.info("Pick an end date to apply the date filter.")
        st.stop()

    st.sidebar.caption("Only delivered orders are counted. For order-level pages the category filter uses "
                       "the category of the order's most expensive item.")
    st.sidebar.caption("Database: " + database_name(get_cached_engine()))
    return page, make_filter_params(chosen_dates[0], chosen_dates[1], category, state)


# ------------------------------------------------------------------ pages
def show_business_overview(params):
    """Page 1: headline KPIs and the monthly revenue trend."""
    st.header("Business Overview")
    kpi = run_query(queries.KPI_ORDERS, params).iloc[0]
    sellers = run_query(queries.KPI_SELLERS, params).iloc[0]["sellers"]
    if kpi["orders"] == 0:
        show_empty_message()
        return

    average_order_value = kpi["revenue"] / kpi["orders"]
    row1 = st.columns(3)
    row1[0].metric("Total Revenue", format_money(kpi["revenue"]))
    row1[1].metric("Total Orders", format_number(kpi["orders"]))
    row1[2].metric("Total Customers", format_number(kpi["customers"]))
    row2 = st.columns(3)
    row2[0].metric("Total Sellers", format_number(sellers))
    row2[1].metric("Average Order Value", format_money(average_order_value))
    row2[2].metric("Average Review Score", "{:.2f} / 5".format(kpi["average_review"]))

    monthly = run_query(queries.MONTHLY_SALES, params)
    st.plotly_chart(line_chart(monthly, "purchase_month", "revenue", "Monthly revenue", "Month", "Revenue (R$)"),
                    width="stretch")
    st.caption("Revenue = item price + freight of delivered orders. Average order value = revenue / orders.")


def show_sales(params):
    """Page 2: monthly trend, revenue by category, top products and sales by state."""
    st.header("Sales Analysis")
    monthly = run_query(queries.MONTHLY_SALES, params)
    if monthly.empty:
        show_empty_message()
        return

    st.plotly_chart(line_chart(monthly, "purchase_month", "revenue", "Monthly revenue trend", "Month",
                               "Revenue (R$)"), width="stretch")

    left, right = st.columns(2)
    categories = run_query(queries.REVENUE_BY_CATEGORY, params).head(10)
    left.plotly_chart(bar_chart(categories, "category", "revenue", "Top 10 categories by revenue",
                                "Category", "Revenue (R$)", horizontal=True), width="stretch")

    by_state = run_query(queries.SALES_BY_STATE, params).head(10)
    right.plotly_chart(bar_chart(by_state, "state", "revenue", "Top 10 states by revenue",
                                 "State", "Revenue (R$)"), width="stretch")

    st.subheader("Top-selling products (by units sold)")
    products = run_query(queries.TOP_PRODUCTS, params)
    products["product_id"] = products["product_id"].apply(short_id)
    st.dataframe(products, width="stretch", hide_index=True)


def show_customers(params):
    """Page 3: customer distribution, spending, repeat vs new customers and top customers."""
    st.header("Customer Analysis")
    customers = run_query(queries.CUSTOMER_SUMMARY, params)
    if customers.empty:
        show_empty_message()
        return

    # Repeat customer = placed more than one delivered order in the selected period
    customers["customer_type"] = customers["orders"].apply(lambda n: "Repeat" if n > 1 else "New / one-time")

    left, right = st.columns(2)
    by_state = run_query(queries.CUSTOMERS_BY_STATE, params).head(10)
    left.plotly_chart(bar_chart(by_state, "state", "customers", "Customers by state (top 10)",
                                "State", "Customers"), width="stretch")

    type_counts = customers["customer_type"].value_counts().reset_index()
    type_counts.columns = ["customer_type", "customers"]
    right.plotly_chart(px.pie(type_counts, names="customer_type", values="customers",
                              title="Repeat vs new customers"), width="stretch")

    # Spending distribution: cap at the 99th percentile so a few huge orders do not squash the chart
    cap = customers["spending"].quantile(0.99)
    histogram = px.histogram(customers[customers["spending"] <= cap], x="spending", nbins=50,
                             title="Customer spending distribution (up to the 99th percentile)")
    histogram.update_xaxes(title="Total spending per customer (R$)")
    histogram.update_yaxes(title="Customers")
    histogram.update_traces(marker_color="#f97316")
    st.plotly_chart(histogram, width="stretch")

    st.subheader("Top 10 customers by spending")
    top_customers = customers.sort_values("spending", ascending=False).head(10).copy()
    top_customers["customer_unique_id"] = top_customers["customer_unique_id"].apply(short_id)
    st.dataframe(top_customers[["customer_unique_id", "state", "orders", "spending"]],
                 width="stretch", hide_index=True)


def show_sellers_and_products(params):
    """Page 4: top sellers, seller revenue by state, category performance and seller ratings."""
    st.header("Seller & Product Analysis")
    sellers = run_query(queries.SELLER_SUMMARY, params)
    if sellers.empty:
        show_empty_message()
        return

    st.subheader("Top sellers by revenue")
    top_sellers = sellers.sort_values("revenue", ascending=False).head(10).copy()
    top_sellers["seller_id"] = top_sellers["seller_id"].apply(short_id)
    st.plotly_chart(bar_chart(top_sellers, "seller_id", "revenue", "Top 10 sellers by revenue",
                              "Seller (short id)", "Revenue (R$)", horizontal=True), width="stretch")
    st.dataframe(top_sellers.round(2), width="stretch", hide_index=True)

    left, right = st.columns(2)
    revenue_by_state = sellers.groupby("seller_state")["revenue"].sum().reset_index()
    revenue_by_state = revenue_by_state.sort_values("revenue", ascending=False).head(10)
    left.plotly_chart(bar_chart(revenue_by_state, "seller_state", "revenue", "Seller revenue by seller state",
                                "Seller state", "Revenue (R$)"), width="stretch")

    # Seller ratings: only sellers with enough orders, otherwise one review decides everything
    minimum_orders = right.slider("Minimum orders per seller (for the rating chart)", 1, 100, 20)
    rated = sellers[(sellers["orders"] >= minimum_orders) & sellers["average_review"].notna()]
    rating_chart = px.histogram(rated, x="average_review", nbins=20, title="Seller rating distribution")
    rating_chart.update_xaxes(title="Average review score of the seller's orders")
    rating_chart.update_yaxes(title="Number of sellers")
    rating_chart.update_traces(marker_color="#f97316")
    right.plotly_chart(rating_chart, width="stretch")

    st.subheader("Category performance")
    performance = run_query(queries.CATEGORY_PERFORMANCE, params).head(15).round(2)
    st.dataframe(performance, width="stretch", hide_index=True)


def show_delivery(params):
    """Page 5: delivery time, on-time vs delayed, delivery by state and delay vs review score."""
    st.header("Delivery Analysis")
    kpi = run_query(queries.DELIVERY_KPI, params).iloc[0]
    if kpi["orders"] == 0:
        show_empty_message()
        return

    columns = st.columns(3)
    columns[0].metric("Average delivery time", "{:.1f} days".format(kpi["average_delivery_days"]))
    columns[1].metric("On-time deliveries", "{:.1f}%".format(kpi["on_time_percent"]))
    columns[2].metric("Delivered orders analysed", format_number(kpi["orders"]))

    left, right = st.columns(2)
    result = run_query(queries.DELIVERY_RESULT, params)
    result_chart = px.pie(result, names="delivery_result", values="orders", title="On-time vs delayed orders",
                         color="delivery_result", color_discrete_map={"On time": "#f97316", "Delayed": "#111111"})
    left.plotly_chart(result_chart, width="stretch")

    delay = run_query(queries.DELAY_VS_REVIEW, params)
    right.plotly_chart(bar_chart(delay, "delay_group", "average_review", "Delivery delay vs average review score",
                                 "Delivery vs estimated date", "Average review score"), width="stretch")

    by_state = run_query(queries.DELIVERY_BY_STATE, params)
    st.plotly_chart(bar_chart(by_state, "state", "average_delivery_days", "Average delivery time by state",
                              "Customer state", "Average delivery time (days)"), width="stretch")
    st.dataframe(by_state.round(1), width="stretch", hide_index=True)


def show_customer_experience(params):
    """Page 6: review score distribution, reviews by category and rating vs delivery performance."""
    st.header("Customer Experience")
    distribution = run_query(queries.REVIEW_DISTRIBUTION, params)
    if distribution.empty:
        show_empty_message()
        return

    left, right = st.columns(2)
    distribution["review_score"] = distribution["review_score"].astype(int).astype(str)
    left.plotly_chart(bar_chart(distribution, "review_score", "orders", "Review score distribution",
                                "Review score", "Number of orders"), width="stretch")

    by_time = run_query(queries.REVIEW_BY_DELIVERY_TIME, params)
    right.plotly_chart(bar_chart(by_time, "delivery_time", "average_review", "Rating vs delivery time",
                                 "Delivery time", "Average review score"), width="stretch")

    st.subheader("Average review score by category (categories with 100+ reviews)")
    by_category = run_query(queries.REVIEW_BY_CATEGORY, params)
    lowest = by_category.head(10)
    highest = by_category.tail(10)
    left2, right2 = st.columns(2)
    left2.plotly_chart(bar_chart(lowest, "category", "average_review", "10 lowest-rated categories",
                                 "Category", "Average review score", horizontal=True), width="stretch")
    right2.plotly_chart(bar_chart(highest, "category", "average_review", "10 highest-rated categories",
                                  "Category", "Average review score", horizontal=True), width="stretch")


# ------------------------------------------------------------------ main
def main():
    """Build the sidebar, then show the page the user selected."""
    apply_styles()
    page, params = build_sidebar()
    page_functions = {
        "Business Overview": show_business_overview,
        "Sales": show_sales,
        "Customers": show_customers,
        "Sellers & Products": show_sellers_and_products,
        "Delivery": show_delivery,
        "Customer Experience": show_customer_experience,
    }
    page_functions[page](params)


main()
