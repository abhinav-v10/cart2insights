"""Small helper functions for the dashboard: cached database access, filters, number formats and charts."""
import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import text

from database import get_engine

CHART_COLOR = "#f97316"


@st.cache_resource
def get_cached_engine():
    """Create the database engine once and reuse it (cache_resource keeps one shared connection pool)."""
    return get_engine()


@st.cache_data(ttl=3600, show_spinner=False)
def run_query(sql_text, params=None):
    """Run a SELECT query and return a DataFrame. Results are cached for an hour for the same SQL + parameters."""
    engine = get_cached_engine()
    return pd.read_sql(text(sql_text), engine, params=params or {})


def make_filter_params(start_date, end_date, category, state):
    """Turn the sidebar choices into the named parameters used by the queries (dates as YYYY-MM-DD text)."""
    return {
        "start_date": start_date.strftime("%Y-%m-%d"),
        "end_date": end_date.strftime("%Y-%m-%d"),
        "category": category,
        "state": state,
    }


def format_money(value):
    """Format a number as Brazilian reais, e.g. R$ 15,419,774."""
    if pd.isna(value):
        return "R$ 0"
    return "R$ {:,.0f}".format(value)


def format_number(value):
    """Format a whole number with thousand separators, e.g. 96,478."""
    if pd.isna(value):
        return "0"
    return "{:,.0f}".format(value)


def short_id(long_id):
    """Shorten a 32-character id to its first 8 characters so tables stay readable."""
    return str(long_id)[:8]


def bar_chart(df, x, y, title, x_label, y_label, horizontal=False):
    """Return a labelled Plotly bar chart (horizontal bars when horizontal=True)."""
    if horizontal:
        figure = px.bar(df, x=y, y=x, orientation="h", title=title)
        figure.update_layout(yaxis={"categoryorder": "total ascending"})
        figure.update_xaxes(title=y_label)
        figure.update_yaxes(title=x_label)
    else:
        figure = px.bar(df, x=x, y=y, title=title)
        figure.update_xaxes(title=x_label)
        figure.update_yaxes(title=y_label)
    figure.update_traces(marker_color=CHART_COLOR)
    return figure


def line_chart(df, x, y, title, x_label, y_label):
    """Return a labelled Plotly line chart with markers."""
    figure = px.line(df, x=x, y=y, markers=True, title=title)
    figure.update_xaxes(title=x_label)
    figure.update_yaxes(title=y_label)
    figure.update_traces(line_color=CHART_COLOR)
    return figure


def show_empty_message():
    """Tell the user that the current filters returned no data."""
    st.warning("No data for the selected filters. Try a wider date range or choose 'All'.")
