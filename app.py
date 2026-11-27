
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from html import escape as html_escape

from ollama_engine import (
    check_ollama_status,
    ai_recommend_for_product,
    ai_gap_recommendations
)

from data_loader import load_data, get_kpi_metrics, get_all_products, DATA_PATH
from analysis import (
    get_product_summary, get_category_summary, get_region_summary,
    get_monthly_trend, get_yearly_summary,
    chart_top_products, chart_profit_vs_sales, chart_category_pie,
    chart_region_bar, chart_monthly_trend, chart_weekday_sales,
    chart_product_region_heatmap, chart_quarterly_sales,
    COLORS,
)
from Recommendation import (
    get_recommendations_for_product,
    get_gap_recommendations,
    get_all_supported_products,
    PRODUCT_KNOWLEDGE_BASE,
)


# PAGE CONFIG

st.set_page_config(
    page_title="VendorIQ — Smarter Selling",
    page_icon="💡",
    layout="wide",
    initial_sidebar_state="expanded",
)


# CSS

st.markdown("""
<style>
    .stApp { background-color: #0F172A; color: #E2E8F0; }

    [data-testid="metric-container"] {
        background: linear-gradient(135deg, #1E293B 0%, #1a2744 100%);
        border: 1px solid #334155; border-radius: 12px;
        padding: 16px; box-shadow: 0 4px 16px rgba(0,0,0,0.3);
    }
    [data-testid="metric-container"] label { color: #94A3B8 !important; font-size: 0.82rem; }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #6366F1 !important; font-weight: 700; font-size: 1.5rem;
    }

    .section-header {
        font-size: 1.2rem; font-weight: 700; color: #6366F1;
        border-left: 4px solid #6366F1; padding-left: 12px;
        margin: 20px 0 14px 0;
    }

    .rec-card {
        background: linear-gradient(135deg, #1E293B, #162032);
        border: 1px solid #6366F1; border-radius: 10px;
        padding: 14px; margin: 8px 0;
        box-shadow: 0 2px 12px rgba(99,102,241,0.15);
    }
    .rec-card h4 { color: #6366F1; margin: 0 0 6px 0; font-size: 1.05rem; }
    .rec-card p  { color: #CBD5E1; margin: 3px 0; font-size: 0.88rem; }

    .gap-card {
        background: linear-gradient(135deg, #1E293B, #0d2818);
        border: 1px solid #10B981; border-radius: 10px;
        padding: 14px; margin: 8px 0;
        box-shadow: 0 2px 12px rgba(16,185,129,0.15);
    }
    .gap-card h4 { color: #10B981; margin: 0 0 6px 0; font-size: 1.05rem; }
    .gap-card p  { color: #CBD5E1; margin: 3px 0; font-size: 0.88rem; }

    .explain-box {
        background: #1E293B; border-left: 3px solid #F59E0B;
        border-radius: 8px; padding: 14px; margin: 12px 0;
        color: #CBD5E1; font-size: 0.9rem;
    }

    [data-testid="stSidebar"] { background-color: #0F172A; border-right: 1px solid #1E293B; }
    .stTabs [aria-selected="true"] { color: #6366F1 !important; border-bottom: 2px solid #6366F1; }
    .stButton > button {
        background: linear-gradient(90deg, #6366F1, #8B5CF6);
        color: white; border: none; border-radius: 8px;
        padding: 10px 24px; font-weight: 600;
    }
    #MainMenu { visibility: hidden; } footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)



# CACHED LOADERS


@st.cache_data
def cached_load():
    return load_data(DATA_PATH)



# SIDEBAR

with st.sidebar:
    st.markdown("## 💡 VendorIQ")
    st.markdown("*Smarter Selling, Powered by Data*")
    st.markdown("📁 Dataset: Electronics Sales (3500 records)")
    st.divider()

    st.markdown("### 📦 About")
    st.markdown("""
    This system recommends products to **add to your catalog** based on what you already sell.

    Select your products in the **Gap Finder** tab to see what's missing.
    """)
    st.divider()
    st.markdown("""
    **💡 Recommendation Logic**
    - **Consumable** → runs out, repeat purchase
    - **Accessory** → protects or enhances product  
    - **Complement** → used alongside product
    - **Peripheral** → connects/extends product
    - **Upgrade** → natural next purchase
    """)


# HEADER

st.markdown("""
<div style='text-align:center; padding:20px 0 8px 0;'>
    <h1 style='color:#6366F1; font-size:2.2rem; margin:0;'>
        💡 VendorIQ
    </h1>
    <p style='color:#94A3B8; font-size:0.95rem; margin:6px 0 0 0;'>
        Smarter Selling, Powered by Data &nbsp;
    </p>
</div>
""", unsafe_allow_html=True)
st.divider()


# LOAD

with st.spinner("Loading data..."):
    try:
        df = cached_load()
    except (FileNotFoundError, ValueError) as exc:
        st.error(str(exc))
        st.info("Add the required CSV file to the data/ folder, then refresh this page.")
        st.stop()
    kpis = get_kpi_metrics(df)
    all_products = get_all_products(df)


# TABS

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview",
    "🏆 Products",
    "📈 Trends",
    "🤖 Recommender",
    "🚀 Gap Finder",
])


# TAB 1 — OVERVIEW

with tab1:
    st.markdown('<div class="section-header">Key Performance Indicators</div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("💰 Total Revenue", f"₹{kpis['total_revenue']:,.0f}")
    c2.metric("📈 Total Profit", f"₹{kpis['total_profit']:,.0f}")
    c3.metric("🛍️ Products", f"{kpis['unique_products']}")
    c4.metric("📊 Profit Margin", f"{kpis['profit_margin']:.1f}%")

    c5, c6, c7 = st.columns(3)
    c5.metric("🏅 Top Product", kpis['top_product'])
    c6.metric("🌍 Top Region", kpis['top_region'])
    c7.metric("📦 Top Category", kpis['top_category'])

    st.divider()

    col_a, col_b = st.columns(2)
    with col_a:
        st.plotly_chart(chart_category_pie(df), use_container_width=True, key="chart_01_cat_pie")
    with col_b:
        st.plotly_chart(chart_region_bar(df), use_container_width=True, key="chart_02_region_bar")

    st.plotly_chart(chart_monthly_trend(df), use_container_width=True, key="chart_03_monthly_overview")

    # ollama_engine
    st.markdown('<div class="section-header">AI Recommendation Engine</div>', unsafe_allow_html=True)
    ollama_live = check_ollama_status()
    a1, a2 = st.columns(2)
    a1.metric("📦 Products in Dataset", f"{len(all_products)}")
    a2.metric("🤖 AI Engine", "🟢 llama3 Online" if ollama_live else "🔴 Ollama Offline")

    st.markdown("""
        <div class="explain-box">
        <b>How AI recommendations work:</b><br>
        • No hardcoded rules — llama3 reasons about any product dynamically<br>
        • <b>Recommender tab:</b> Ask AI what to sell alongside any product<br>
        • <b>Gap Finder tab:</b> Ask AI what's missing from your whole catalog<br>
        • Works for electronics, peripherals, accessories — anything in your dataset
        </div>
        """, unsafe_allow_html=True)
# TAB 2 — PRODUCTS

with tab2:
    st.markdown('<div class="section-header">Product Performance</div>', unsafe_allow_html=True)

    st.plotly_chart(chart_top_products(df), use_container_width=True, key="chart_04_top_products")
    st.plotly_chart(chart_profit_vs_sales(df), use_container_width=True, key="chart_05_profit_sales")
    st.plotly_chart(chart_product_region_heatmap(df), use_container_width=True, key="chart_06_heatmap")

    st.markdown("#### 📋 Full Product Summary")
    prod_df = get_product_summary(df).copy()
    prod_df["total_sales"] = prod_df["total_sales"].apply(lambda x: f"₹{x:,.2f}")
    prod_df["total_profit"] = prod_df["total_profit"].apply(lambda x: f"₹{x:,.2f}")
    st.dataframe(prod_df, use_container_width=True, hide_index=True)


# TAB 3 — TRENDS

with tab3:
    st.markdown('<div class="section-header">Sales Trends Over Time</div>', unsafe_allow_html=True)

    st.plotly_chart(chart_quarterly_sales(df), use_container_width=True, key="chart_07_quarterly")
    st.plotly_chart(chart_monthly_trend(df), use_container_width=True, key="chart_08_monthly_trends")

    col_a, col_b = st.columns(2)
    with col_a:
        st.plotly_chart(chart_weekday_sales(df), use_container_width=True, key="chart_09_weekday")
    with col_b:
        yearly = get_yearly_summary(df)
        yearly["sales"] = yearly["sales"].apply(lambda x: f"₹{x:,.0f}")
        yearly["profit"] = yearly["profit"].apply(lambda x: f"₹{x:,.0f}")
        st.markdown("#### 📅 Year-wise Summary")
        st.dataframe(yearly, use_container_width=True, hide_index=True)


# TAB 4 — RECOMMENDER

# TAB 4 — AI RECOMMENDER
with tab4:
    st.markdown('<div class="section-header">🤖 AI Product Recommender</div>', unsafe_allow_html=True)

    ollama_ok = check_ollama_status()
    if ollama_ok:
        st.success("🟢 llama3 is online and ready", icon="✅")
    else:
        st.error(
            "🔴 Ollama is not running. Open a terminal and run: `ollama serve`",
            icon="🚨"
        )

    st.markdown("""
    <div class="explain-box">
    Select any product your vendor sells. llama3 will recommend accessories and
    complementary products customers typically buy alongside it.<br><br>
    </div>
    """, unsafe_allow_html=True)

    col_sel, col_filter = st.columns([2, 1])
    with col_sel:
        selected = st.selectbox("Select a product:", sorted(all_products), key="rec_product")
    with col_filter:
        priority_filter = st.selectbox(
            "Filter by priority:", ["All", "High", "Medium", "Low"], key="rec_priority"
        )

    if st.button("✨ Get AI Recommendations", disabled=not ollama_ok, key="rec_btn"):
        with st.spinner(f"llama3 is analysing **{selected}**..."):
            recs = ai_recommend_for_product(selected, priority_filter)

        if not recs:
            st.warning(
                "llama3 returned no results. This can happen occasionally — try again.",
                icon="⚠️"
            )
        else:
            priority_colors = {"High": "#EF4444", "Medium": "#F59E0B", "Low": "#10B981"}
            st.success(f"🧠 llama3 found **{len(recs)}** recommendations for **{selected}**")

            # Summary metrics
            high   = sum(1 for r in recs if r["priority"] == "High")
            medium = sum(1 for r in recs if r["priority"] == "Medium")
            low    = sum(1 for r in recs if r["priority"] == "Low")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total", len(recs))
            c2.metric("🔴 High",   high)
            c3.metric("🟡 Medium", medium)
            c4.metric("🟢 Low",    low)

            # Cards grouped by priority
            for level in ["High", "Medium", "Low"]:
                level_recs = [r for r in recs if r["priority"] == level]
                if not level_recs:
                    continue

                p_color = priority_colors[level]
                emoji   = "🔴" if level == "High" else "🟡" if level == "Medium" else "🟢"
                st.markdown(f"""
                <div style='margin:20px 0 10px 0; font-size:1rem; font-weight:700;
                color:{p_color}; border-left:4px solid {p_color}; padding-left:10px;'>
                    {emoji} {level} Priority
                </div>""", unsafe_allow_html=True)

                for rec in level_recs:
                    st.markdown(f"""
                    <div class="rec-card">
                        <h4>🛍️ {html_escape(str(rec['name']))}
                            <span style='float:right; background:{p_color}; color:white;
                            padding:2px 10px; border-radius:12px; font-size:0.75rem;'>
                            {rec['priority']}</span>
                        </h4>
                        <p>💡 <b>Why sell it:</b> {html_escape(str(rec['reason']))}</p>
                        <p>💰 <b>Estimated Price:</b> ₹{rec['avg_price']:,}</p>
                        <p style="color:#6366F1; font-size:0.78rem; margin-top:6px;">
                            ⚡ Generated by llama3
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

            with st.expander("📋 View as table"):
                st.dataframe(pd.DataFrame(recs), use_container_width=True, hide_index=True)

            csv = pd.DataFrame(recs).to_csv(index=False)
            st.download_button(
                "⬇️ Download Recommendations as CSV",
                data=csv,
                file_name=f"vendoriq_ai_recs_{selected.lower().replace(' ','_')}.csv",
                mime="text/csv",
                key="rec_download"
            )
# TAB 5 — GAP FINDER ★ CORE FEATURE ★

# TAB 5 — AI GAP FINDER
with tab5:
    st.markdown(
        '<div class="section-header">🚀 AI Gap Finder — What New Products Should You Add?</div>',
        unsafe_allow_html=True
    )

    ollama_ok = check_ollama_status()
    if ollama_ok:
        st.success("🟢 llama3 is online — AI-powered gap analysis ready", icon="✅")
    else:
        st.error(
            "🔴 Ollama is not running. Open a terminal and run: `ollama serve`",
            icon="🚨"
        )

    st.markdown("""
    <div class="explain-box">
    <b>★ Core Feature - 100% AI-powered ★</b><br><br>
    1. Select the products your vendor <i>currently sells.</i><br>
    2. llama3 analyses the full catalog and identifies missing accessories.<br>
    3. Each gap recommendation explains. <b>why</b> it's missing and <b>which product triggers it</b><br>
    4. Works for any product combination.
    </div>
    """, unsafe_allow_html=True)

    vendor_products = st.multiselect(
        "📦 Select products your vendor currently sells:",
        options=sorted(all_products),
        default=["Printer", "Laptop", "Smartphone"],
        help="Choose what is already in your store catalog",
        key="gap_products"
    )

    if not vendor_products:
        st.warning("Please select at least one product.")
    else:
        if st.button("🤖 Run AI Gap Analysis", disabled=not ollama_ok, key="gap_btn"):
            with st.spinner(
                f"llama3 is analysing gaps in your catalog of {len(vendor_products)} products..."
            ):
                gaps = ai_gap_recommendations(vendor_products)

            if not gaps:
                st.warning(
                    "llama3 returned no results. This can happen occasionally — try again.",
                    icon="⚠️"
                )
            else:
                # Summary metrics
                high_count   = sum(1 for g in gaps if g["priority"] == "High")
                medium_count = sum(1 for g in gaps if g["priority"] == "Medium")
                low_count    = sum(1 for g in gaps if g["priority"] == "Low")

                c1, c2, c3, c4 = st.columns(4)
                c1.metric("🎯 Total Gaps Found", len(gaps))
                c2.metric("🔴 High Priority",    high_count)
                c3.metric("🟡 Medium Priority",  medium_count)
                c4.metric("🟢 Low Priority",     low_count)

                st.success(
                    f"🎯 llama3 identified **{len(gaps)}** products you should add to your store!"
                )

                # Priority bar chart
                df_gaps = pd.DataFrame(gaps)
                priority_num = {"High": 3, "Medium": 2, "Low": 1}
                df_gaps["priority_num"] = df_gaps["priority"].map(priority_num)
                df_gaps_sorted = df_gaps.sort_values("priority_num", ascending=False)

                fig_gap = px.bar(
                    df_gaps_sorted,
                    x="name", y="priority_num", color="priority",
                    color_discrete_map={
                        "High": "#EF4444", "Medium": "#F59E0B", "Low": "#10B981"
                    },
                    title="🚀 AI-Recommended Products to Add — by Priority",
                    labels={
                        "priority_num": "Priority Level",
                        "name": "",
                        "priority": "Priority"
                    },
                    template="plotly_dark",
                    text="triggered_by",
                )
                fig_gap.update_traces(textposition="outside", textfont_size=10)
                fig_gap.update_layout(
                    paper_bgcolor="#1E293B", plot_bgcolor="#1E293B",
                    xaxis_tickangle=-30,
                    yaxis=dict(tickvals=[1, 2, 3], ticktext=["Low", "Medium", "High"]),
                )
                st.plotly_chart(fig_gap, use_container_width=True, key="chart_10_ai_gap")

                # Cards grouped by priority
                for priority_label in ["High", "Medium", "Low"]:
                    priority_gaps = [g for g in gaps if g["priority"] == priority_label]
                    if not priority_gaps:
                        continue

                    colors  = {"High": "#EF4444", "Medium": "#F59E0B", "Low": "#10B981"}
                    p_color = colors[priority_label]
                    emoji   = "🔴" if priority_label == "High" else "🟡" if priority_label == "Medium" else "🟢"

                    st.markdown(f"""
                    <div style='margin:20px 0 10px 0; font-size:1rem; font-weight:700;
                    color:{p_color}; border-left:4px solid {p_color}; padding-left:10px;'>
                        {emoji} {priority_label} Priority — Add These First
                    </div>""", unsafe_allow_html=True)

                    for rec in priority_gaps:
                        st.markdown(f"""
                        <div class="gap-card" style="border-color:{p_color};">
                            <h4 style="color:{p_color};">➕ ADD: {html_escape(str(rec['name']))}</h4>
                            <p>🔗 <b>Because you sell:</b> <b>{html_escape(str(rec['triggered_by']))}</b></p>
                            <p>💡 <b>Why add it:</b> {html_escape(str(rec['reason']))}</p>
                            <p>💰 <b>Estimated Selling Price:</b> ₹{rec['avg_price']:,}</p>
                            <p style="color:#6366F1; font-size:0.78rem; margin-top:6px;">
                                ⚡ Generated by llama3
                            </p>
                        </div>""", unsafe_allow_html=True)

                # Full table + download
                with st.expander("📋 View full table"):
                    display_df = pd.DataFrame(gaps)[
                        ["name", "triggered_by", "priority", "reason", "avg_price"]
                    ]
                    display_df.columns = [
                        "Product to Add", "Because You Sell",
                        "Priority", "Why Add It", "Est. Price (₹)"
                    ]
                    st.dataframe(display_df, use_container_width=True, hide_index=True)

                csv = pd.DataFrame(gaps).to_csv(index=False)
                st.download_button(
                    "⬇️ Download AI Gap Analysis as CSV",
                    data=csv,
                    file_name="vendoriq_ai_gap_analysis.csv",
                    mime="text/csv",
                    key="gap_download"
                )
# ─────────────────────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────────────────────
st.divider()
st.markdown("""
<div style='text-align:center; color:#475569; font-size:0.82rem; padding:10px;'>
    💡 VendorIQ &nbsp;|&nbsp; Smarter Selling, Powered by Data &nbsp;
    
</div>
""", unsafe_allow_html=True)