# app.py
# Main entry point for the Streamlit dashboard
# Run with: streamlit run app.py
# ─────────────────────────────────────────────

import streamlit as st
import sqlite3
import pandas as pd

# ── PAGE CONFIG ───────────────────────────────
# This must be the FIRST streamlit command
st.set_page_config(
    page_title="Brand Visibility Dashboard",
    page_icon="📊",
    layout="wide",
)

# ── LOAD DATA FROM DATABASE ───────────────────
@st.cache_data
def load_data():
    """
    Loads data from SQLite database.
    @st.cache_data means it only loads ONCE
    and remembers the result — makes app faster
    """
    conn = sqlite3.connect("data/brand_visibility.db")
    df = pd.read_sql("SELECT * FROM products", conn)
    conn.close()
    return df

df_full = load_data()

# ── SIDEBAR FILTERS ───────────────────────────
st.sidebar.title("Filters")

# Keyword filter
keywords = ["All"] + sorted(df_full["keyword"].unique().tolist())
keyword = st.sidebar.selectbox("Keyword", keywords)

# Platform filter
platforms = ["All"] + sorted(df_full["platform"].unique().tolist())
platform = st.sidebar.selectbox("Platform", platforms)

# Brand filter
brands = ["All"] + sorted(df_full["brand"].unique().tolist())
brand = st.sidebar.selectbox("Brand", brands)

# Price range filter
price_ranges = ["All"] + ["Budget", "Economy", "Mid-range", "Premium", "Luxury"]
price_range = st.sidebar.selectbox("Price Range", price_ranges)

# Rating filter
min_rating = st.sidebar.slider("Min Rating", 0.0, 5.0, 0.0, 0.5)

# ── APPLY FILTERS ─────────────────────────────
df = df_full.copy()

if keyword != "All":
    df = df[df["keyword"] == keyword]

if platform != "All":
    df = df[df["platform"] == platform]

if brand != "All":
    df = df[df["brand"] == brand]

if price_range != "All":
    df = df[df["price_range"] == price_range]

if min_rating > 0:
    df = df[df["rating"] >= min_rating]

# Show filtered count in sidebar
st.sidebar.divider()
st.sidebar.metric("Filtered Products", len(df))

# ── MAIN TITLE ────────────────────────────────
st.title("📊 Brand Visibility Intelligence Dashboard")
st.caption("E-commerce analytics across Amazon · Flipkart · Croma · Reliance Digital")

# ── TABS ──────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🏠 Overview",
    "🏷️ Brand Insights",
    "💰 Pricing",
    "🏪 Platforms",
    "👁️ Visibility",
    "🔍 Product Explorer",
])

with tab1:
    st.header("Overview")

    # ── KPI CARDS ─────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Products",    len(df))
    c2.metric("Avg Price",         f"₹{df['price'].mean():,.0f}")
    c3.metric("Avg Rating",        f"{df['rating'].mean():.2f}")
    c4.metric("Total Reviews",     f"{df['reviews'].sum():,}")
    c5.metric("Avg Visibility",    f"{df['visibility_score'].mean():.2f}")

    st.divider()

    # ── CHARTS ROW 1 ──────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        # Price Distribution
        import plotly.express as px
        fig = px.histogram(df, x="price", nbins=40,
                           title="Price Distribution",
                           color_discrete_sequence=["#378ADD"])
        fig.add_vline(x=df["price"].median(),
                      line_dash="dash", line_color="red",
                      annotation_text=f"Median ₹{df['price'].median():,.0f}")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Products per keyword
        kw = df["keyword"].value_counts().reset_index()
        kw.columns = ["keyword", "count"]
        fig2 = px.bar(kw, x="count", y="keyword",
                      orientation="h",
                      title="Products per Keyword",
                      color_discrete_sequence=["#1D9E75"],
                      text="count")
        fig2.update_traces(textposition="outside")
        st.plotly_chart(fig2, use_container_width=True)

    # ── CHARTS ROW 2 ──────────────────────────
    col3, col4 = st.columns(2)

    with col3:
        # Platform pie chart
        plat = df["platform"].value_counts().reset_index()
        plat.columns = ["platform", "count"]
        fig3 = px.pie(plat, values="count", names="platform",
                      title="Platform Share",
                      hole=0.35)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        # Rating distribution
        fig4 = px.histogram(df, x="rating", nbins=20,
                            title="Rating Distribution",
                            color_discrete_sequence=["#EF9F27"])
        st.plotly_chart(fig4, use_container_width=True)

with tab2:
    st.header("Brand Insights")

    # ── KPI CARDS ─────────────────────────────
    top_brand     = df["brand"].value_counts().idxmax()
    top_brand_cnt = df["brand"].value_counts().max()
    total_brands  = df["brand"].nunique()
    best_vis      = df.groupby("brand")["visibility_score"].mean().idxmax()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Brands",          total_brands)
    c2.metric("Top Brand",             f"{top_brand} ({top_brand_cnt})")
    c3.metric("Best Visibility Brand", best_vis)
    c4.metric("Avg Rating",            f"{df['rating'].mean():.2f}")

    st.divider()

    # ── CHARTS ROW 1 ──────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        top9 = df["brand"].value_counts().head(9).reset_index()
        top9.columns = ["brand", "count"]
        fig = px.bar(top9, x="brand", y="count",
                     title="Top 9 Brands by Product Count",
                     color="brand", text="count")
        fig.update_traces(textposition="outside")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        rat9 = df.groupby("brand")["rating"].mean().round(2).sort_values(ascending=False).head(9).reset_index()
        rat9.columns = ["brand", "avg_rating"]
        fig2 = px.bar(rat9, x="brand", y="avg_rating",
                      title="Top 9 Brands by Avg Rating",
                      color="brand", text="avg_rating")
        fig2.update_traces(textposition="outside")
        fig2.update_layout(showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

    # ── CHARTS ROW 2 ──────────────────────────
    col3, col4 = st.columns(2)

    with col3:
        top10 = df[df["position"] <= 10]["brand"].value_counts().head(9).reset_index()
        top10.columns = ["brand", "count"]
        fig3 = px.bar(top10, x="brand", y="count",
                      title="Brands in Top 10 Positions",
                      color="brand", text="count")
        fig3.update_traces(textposition="outside")
        fig3.update_layout(showlegend=False)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        vis9 = df.groupby("brand")["visibility_score"].mean().round(2).sort_values(ascending=False).head(9).reset_index()
        vis9.columns = ["brand", "avg_visibility"]
        fig4 = px.bar(vis9, x="brand", y="avg_visibility",
                      title="Top 9 Brands by Avg Visibility Score",
                      color="brand", text="avg_visibility")
        fig4.update_traces(textposition="outside")
        fig4.update_layout(showlegend=False)
        st.plotly_chart(fig4, use_container_width=True)

with tab3:
    st.header("Pricing Analysis")

    # ── KPI CARDS ─────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Avg Price",     f"₹{df['price'].mean():,.0f}")
    c2.metric("Highest Price", f"₹{df['price'].max():,.0f}")
    c3.metric("Lowest Price",  f"₹{df['price'].min():,.0f}")
    c4.metric("Total Products", len(df))

    st.divider()

    # ── CHARTS ROW 1 ──────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        fig = px.histogram(df, x="price", nbins=40,
                           title="Price Distribution",
                           color_discrete_sequence=["#378ADD"])
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        pr_order = ["Budget", "Economy", "Mid-range", "Premium", "Luxury"]
        pr = df["price_range"].value_counts().reindex(pr_order).reset_index()
        pr.columns = ["price_range", "count"]
        fig2 = px.bar(pr, x="price_range", y="count",
                      title="Products by Price Range",
                      color="price_range", text="count")
        fig2.update_traces(textposition="outside")
        fig2.update_layout(showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

    # ──

with tab4:
    st.header("Platform Analysis")

    # ── KPI CARDS ─────────────────────────────
    best_plat  = df.groupby("platform")["rating"].mean().idxmax()
    cheap_plat = df.groupby("platform")["price"].mean().idxmin()
    most_prods = df["platform"].value_counts().idxmax()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Platforms",    df["platform"].nunique())
    c2.metric("Most Products",      most_prods)
    c3.metric("Highest Rated",      best_plat)
    c4.metric("Cheapest Platform",  cheap_plat)

    st.divider()

    # ── CHARTS ROW 1 ──────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        plat_count = df["platform"].value_counts().reset_index()
        plat_count.columns = ["platform", "count"]
        fig = px.bar(plat_count, x="platform", y="count",
                     title="Platform vs Product Count",
                     color="platform", text="count")
        fig.update_traces(textposition="outside")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        plat_rat = df.groupby("platform")["rating"].mean().round(2).reset_index()
        plat_rat.columns = ["platform", "avg_rating"]
        fig2 = px.bar(plat_rat, x="platform", y="avg_rating",
                      title="Platform vs Avg Rating",
                      color="platform", text="avg_rating")
        fig2.update_traces(textposition="outside")
        fig2.update_layout(showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

    # ── CHARTS ROW 2 ──────────────────────────
    col3, col4 = st.columns(2)

    with col3:
        plat_price = df.groupby("platform")["price"].mean().round(0).reset_index()
        plat_price.columns = ["platform", "avg_price"]
        fig3 = px.bar(plat_price, x="platform", y="avg_price",
                      title="Platform vs Avg Price",
                      color="platform", text="avg_price")
        fig3.update_traces(texttemplate="₹%{text:,.0f}",
                           textposition="outside")
        fig3.update_layout(showlegend=False)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        plat_pos = df.groupby("platform")["position"].mean().round(1).reset_index()
        plat_pos.columns = ["platform", "avg_position"]
        fig4 = px.bar(plat_pos, x="platform", y="avg_position",
                      title="Platform vs Avg Position",
                      color="platform", text="avg_position")
        fig4.update_traces(textposition="outside")
        fig4.update_layout(showlegend=False)
        st.plotly_chart(fig4, use_container_width=True)

    # ── CHART ROW 3 — Stacked brand per platform ──
    top5b = df["brand"].value_counts().head(5).index.tolist()
    pivot = df[df["brand"].isin(top5b)].groupby(
        ["platform", "brand"]).size().reset_index(name="count")
    fig5 = px.bar(pivot, x="platform", y="count", color="brand",
                  title="Top 5 Brand Distribution per Platform",
                  barmode="stack", text="count")
    fig5.update_traces(textposition="inside")
    st.plotly_chart(fig5, use_container_width=True)

with tab5:
    st.header("Visibility & Ranking")

    # ── KPI CARDS ─────────────────────────────
    c1, c2, c3 = st.columns(3)
    c1.metric("Avg Position",        f"{df['position'].mean():.1f}")
    c2.metric("Avg Visibility Score", f"{df['visibility_score'].mean():.2f}")
    c3.metric("Total Products",       len(df))

    st.divider()

    # ── CHARTS ROW 1 ──────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        fig = px.histogram(df, x="position", nbins=30,
                           title="Ranking Distribution",
                           color_discrete_sequence=["#7F77DD"])
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        sample = df.sample(min(400, len(df)), random_state=1)
        fig2 = px.scatter(sample, x="position", y="rating",
                          trendline="ols",
                          title="Rating vs Ranking",
                          color_discrete_sequence=["#378ADD"],
                          hover_data=["title", "brand"])
        fig2.update_traces(marker=dict(opacity=0.4, size=5))
        st.plotly_chart(fig2, use_container_width=True)

    # ── CHARTS ROW 2 ──────────────────────────
    col3, col4 = st.columns(2)

    with col3:
        sample2 = df.sample(min(300, len(df)), random_state=7)
        fig3 = px.scatter(sample2,
                          x="position", y="rating",
                          size="reviews", color="brand",
                          title="Reviews vs Ranking (Bubble)",
                          hover_data=["title", "price"])
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        vis9 = df.groupby("brand")["visibility_score"].mean().round(2).sort_values(ascending=False).head(9).reset_index()
        vis9.columns = ["brand", "avg_visibility"]
        fig4 = px.bar(vis9, x="brand", y="avg_visibility",
                      title="Visibility Score by Brand",
                      color="brand", text="avg_visibility")
        fig4.update_traces(textposition="outside")
        fig4.update_layout(showlegend=False)
        st.plotly_chart(fig4, use_container_width=True)

    # ── INSIGHT BOX ───────────────────────────
    st.info("""
        **Key Finding:** Price, rating and reviews all have 
        weak correlation with position (corr ≈ 0.2). 
        Brand visibility in Indian e-commerce is not driven 
        by a single product metric — platform algorithms 
        and sponsored listings play a larger role.
    """)
with tab6:
    st.header("Product Explorer")

    # ── KPI CARDS ─────────────────────────────
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Products (Filtered)", len(df))
    c2.metric("Avg Price (Filtered)",      f"₹{df['price'].mean():,.0f}")
    c3.metric("Avg Rating (Filtered)",     f"{df['rating'].mean():.2f}")

    st.divider()

    # ── SEARCH BOX ────────────────────────────
    search = st.text_input("🔍 Search by product title",
                           placeholder="e.g. Samsung, Philips, Nike...")

    # Filter by search
    if search:
        df_search = df[df["title"].str.contains(
            search, case=False, na=False)]
        st.caption(f"{len(df_search)} results for '{search}'")
    else:
        df_search = df

    # ── SORT OPTIONS ──────────────────────────
    col1, col2 = st.columns(2)
    with col1:
        sort_col = st.selectbox("Sort by", [
            "visibility_score", "price",
            "rating", "reviews", "position"
        ])
    with col2:
        sort_order = st.radio("Order", ["High to Low", "Low to High"],
                              horizontal=True)

    ascending = sort_order == "Low to High"

    # ── PRODUCT TABLE ─────────────────────────
    display_cols = ["title", "brand", "price", "rating",
                    "reviews", "platform", "position",
                    "visibility_score", "price_range", "keyword"]

    table = df_search[display_cols].sort_values(
        sort_col, ascending=ascending
    ).reset_index(drop=True).head(50)

    st.dataframe(
        table.style.format({
            "price":            "₹{:,.0f}",
            "rating":           "{:.2f}",
            "visibility_score": "{:.2f}",
        }),
        use_container_width=True,
        height=400,
    )

    st.divider()

    # ── CHARTS ────────────────────────────────
    col3, col4 = st.columns(2)

    with col3:
        fig = px.scatter(df_search.head(300),
                         x="price", y="rating",
                         color="platform",
                         title="Rating vs Price",
                         hover_data=["title", "brand"])
        fig.update_traces(marker=dict(opacity=0.6, size=7))
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        fig2 = px.scatter(df_search.head(300),
                          x="position", y="rating",
                          size="reviews", color="brand",
                          title="Reviews vs Ranking (Bubble)",
                          hover_data=["title", "price"])
        st.plotly_chart(fig2, use_container_width=True)

