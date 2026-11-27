"""
=============================================================
FILE: analysis.py
PURPOSE: All data analysis functions + Plotly chart builders.

CONCEPT: Every function here answers one business question.
  - Which product earns the most?
  - Which region sells the most?
  - Is revenue growing month by month?
  - What is the profit margin per category?
=============================================================
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# ── Color palette (used across all charts for consistency) ───────────────────
COLORS = {
    "primary":  "#6366F1",   # Indigo
    "success":  "#10B981",   # Green
    "warning":  "#F59E0B",   # Amber
    "danger":   "#EF4444",   # Red
    "cyan":     "#22D3EE",
    "card":     "#1E293B",
    "bg":       "#0F172A",
}
TEMPLATE = "plotly_dark"


# ─────────────────────────────────────────────────────────────────────────────
# PRODUCT ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────

def get_product_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Revenue, profit, quantity sold per product.
    Sorted by sales descending → top sellers first.
    """
    return (
        df.groupby("product")
        .agg(
            total_sales   =("sales",    "sum"),
            total_profit  =("profit",   "sum"),
            total_quantity=("quantity", "sum"),
            num_records   =("product",  "count"),
        )
        .sort_values("total_sales", ascending=False)
        .reset_index()
    )


def get_category_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Revenue and profit by category."""
    return (
        df.groupby("category")
        .agg(
            total_sales =("sales",   "sum"),
            total_profit=("profit",  "sum"),
            num_products=("product", "nunique"),
        )
        .sort_values("total_sales", ascending=False)
        .reset_index()
    )


def get_region_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Revenue and profit by region."""
    return (
        df.groupby("region")
        .agg(
            total_sales =("sales",   "sum"),
            total_profit=("profit",  "sum"),
        )
        .sort_values("total_sales", ascending=False)
        .reset_index()
    )


# ─────────────────────────────────────────────────────────────────────────────
# TIME TREND ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────

def get_monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Monthly revenue and profit — for trend line chart."""
    monthly = (
        df.groupby(df["order_date"].dt.to_period("M"))
        .agg(sales=("sales", "sum"), profit=("profit", "sum"))
        .reset_index()
    )
    monthly["order_date"] = monthly["order_date"].dt.to_timestamp()
    return monthly.sort_values("order_date")


def get_yearly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Year-wise revenue — quick growth overview."""
    return (
        df.groupby("year")
        .agg(sales=("sales", "sum"), profit=("profit", "sum"))
        .reset_index()
    )


# ─────────────────────────────────────────────────────────────────────────────
# CHART BUILDERS
# ─────────────────────────────────────────────────────────────────────────────

def chart_top_products(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar — top products by revenue."""
    prod = get_product_summary(df)
    fig = px.bar(
        prod, x="total_sales", y="product", orientation="h",
        color="total_sales", color_continuous_scale="Viridis",
        title="🏆 Products by Total Revenue",
        labels={"total_sales": "Revenue (₹)", "product": ""},
        template=TEMPLATE,
    )
    fig.update_layout(
        yaxis=dict(autorange="reversed"),
        coloraxis_showscale=False,
        paper_bgcolor=COLORS["card"], plot_bgcolor=COLORS["card"],
    )
    return fig


def chart_profit_vs_sales(df: pd.DataFrame) -> go.Figure:
    """Bar chart comparing sales vs profit per product."""
    prod = get_product_summary(df)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Sales", x=prod["product"], y=prod["total_sales"],
        marker_color=COLORS["primary"]
    ))
    fig.add_trace(go.Bar(
        name="Profit", x=prod["product"], y=prod["total_profit"],
        marker_color=COLORS["success"]
    ))
    fig.update_layout(
        barmode="group",
        title="💰 Sales vs Profit by Product",
        xaxis_title="Product", yaxis_title="Amount (₹)",
        template=TEMPLATE,
        paper_bgcolor=COLORS["card"], plot_bgcolor=COLORS["card"],
    )
    return fig


def chart_category_pie(df: pd.DataFrame) -> go.Figure:
    """Donut chart — revenue share per category."""
    cat = get_category_summary(df)
    fig = px.pie(
        cat, names="category", values="total_sales",
        title="📦 Revenue by Category", hole=0.45,
        color_discrete_sequence=px.colors.qualitative.Vivid,
        template=TEMPLATE,
    )
    fig.update_layout(paper_bgcolor=COLORS["card"])
    return fig


def chart_region_bar(df: pd.DataFrame) -> go.Figure:
    """Revenue and profit by region."""
    reg = get_region_summary(df)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Sales",  x=reg["region"], y=reg["total_sales"],
        marker_color=COLORS["cyan"]
    ))
    fig.add_trace(go.Bar(
        name="Profit", x=reg["region"], y=reg["total_profit"],
        marker_color=COLORS["warning"]
    ))
    fig.update_layout(
        barmode="group",
        title="🌍 Sales & Profit by Region",
        template=TEMPLATE,
        paper_bgcolor=COLORS["card"], plot_bgcolor=COLORS["card"],
    )
    return fig


def chart_monthly_trend(df: pd.DataFrame) -> go.Figure:
    """Line chart — monthly revenue trend with fill."""
    monthly = get_monthly_trend(df)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly["order_date"], y=monthly["sales"],
        name="Revenue", mode="lines+markers",
        line=dict(color=COLORS["primary"], width=2.5),
        fill="tozeroy", fillcolor="rgba(99,102,241,0.12)",
    ))
    fig.add_trace(go.Scatter(
        x=monthly["order_date"], y=monthly["profit"],
        name="Profit", mode="lines+markers",
        line=dict(color=COLORS["success"], width=2),
    ))
    fig.update_layout(
        title="📈 Monthly Revenue & Profit Trend",
        xaxis_title="Month", yaxis_title="Amount (₹)",
        template=TEMPLATE,
        paper_bgcolor=COLORS["card"], plot_bgcolor=COLORS["card"],
    )
    return fig


def chart_weekday_sales(df: pd.DataFrame) -> go.Figure:
    """Sales by day of week."""
    order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    weekday = (
        df.groupby("day_of_week")["sales"]
        .sum().reindex(order).reset_index()
    )
    fig = px.bar(
        weekday, x="day_of_week", y="sales",
        color="sales", color_continuous_scale="Sunset",
        title="📅 Sales by Day of Week",
        labels={"sales": "Revenue (₹)", "day_of_week": ""},
        template=TEMPLATE,
    )
    fig.update_layout(
        coloraxis_showscale=False,
        paper_bgcolor=COLORS["card"], plot_bgcolor=COLORS["card"],
    )
    return fig


def chart_product_region_heatmap(df: pd.DataFrame) -> go.Figure:
    """Heatmap — which product sells best in which region."""
    pivot = df.pivot_table(
        index="product", columns="region",
        values="sales", aggfunc="sum", fill_value=0
    )
    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale="Viridis",
        text=pivot.values.round(0),
        texttemplate="%{text:,.0f}",
    ))
    fig.update_layout(
        title="🗺️ Product Sales Heatmap by Region",
        xaxis_title="Region", yaxis_title="Product",
        template=TEMPLATE,
        paper_bgcolor=COLORS["card"], plot_bgcolor=COLORS["card"],
    )
    return fig


def chart_quarterly_sales(df: pd.DataFrame) -> go.Figure:
    """Revenue per quarter per year."""
    q = (
        df.groupby(["year", "quarter"])["sales"]
        .sum().reset_index()
    )
    q["label"] = "Q" + q["quarter"].astype(str) + " " + q["year"].astype(str)
    fig = px.bar(
        q, x="label", y="sales", color="sales",
        color_continuous_scale="Plasma",
        title="📊 Quarterly Revenue",
        labels={"sales": "Revenue (₹)", "label": ""},
        template=TEMPLATE,
    )
    fig.update_layout(
        coloraxis_showscale=False,
        paper_bgcolor=COLORS["card"], plot_bgcolor=COLORS["card"],
    )
    return fig
