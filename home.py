# pages/home.py  — how filters wire to SQL
import streamlit as st
from utils.db_connection import get_filtered_products, get_filter_options

# Sidebar
opts = get_filter_options()
keyword  = st.sidebar.selectbox("Keyword",  ["All"] + opts["keywords"])
platform = st.sidebar.selectbox("Platform", ["All"] + opts["platforms"])
brand    = st.sidebar.selectbox("Brand",    ["All"] + opts["brands"])
min_r, max_r = st.sidebar.slider("Price range ₹", 0, 70000, (0, 70000))
min_rating   = st.sidebar.slider("Min rating", 0.0, 5.0, 0.0)

# Pass only non-"All" values to the query builder
df = get_filtered_products(
    keyword   = None if keyword  == "All" else keyword,
    platform  = None if platform == "All" else platform,
    brand     = None if brand    == "All" else brand,
    min_price = min_r,
    max_price = max_r,
    min_rating = min_rating if min_rating > 0 else None,
)

# Every chart on the page now uses this filtered df ✅