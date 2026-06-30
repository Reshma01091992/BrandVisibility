# ============================================================
# utils/data_cleaner.py
# Handles: Step 4 (Data Cleaning) + Step 5 (Feature Engineering)
# ============================================================

import pandas as pd
import numpy as np
import re


# ══════════════════════════════════════════════════════════════
#  STEP 4 — DATA CLEANING
# ══════════════════════════════════════════════════════════════

def fix_price_column(df):
    """
    Q3, Q8–Q10, Q14–Q19
    - Converts price from string → float (errors='coerce' turns
      "Not Available" into NaN safely — no crash, no data loss)
    - Replaces -999 sentinel values with NaN
    - Fills remaining nulls with per-keyword median
    - Caps outliers at Q3 + 1.5×IQR
    """
    # Convert string → numeric ("Not Available" → NaN)
    df['price'] = pd.to_numeric(df['price'], errors='coerce')

    # Replace sentinel -999 with NaN (not a real price)
    df.loc[df['price'] < 0, 'price'] = np.nan

    # Fill nulls with median per keyword group
    # groupby + transform keeps the same index → aligns back perfectly
    df['price'] = df.groupby('keyword')['price'].transform(
        lambda x: x.fillna(x.median())
    )

    # Cap outliers using IQR method
    Q1 = df['price'].quantile(0.25)          # 25th percentile = ₹12,012
    Q3 = df['price'].quantile(0.75)          # 75th percentile = ₹38,818
    IQR = Q3 - Q1                            # Interquartile range = ₹26,806
    upper_cap = Q3 + 1.5 * IQR              # Upper fence = ₹79,026
    # clip() replaces anything ABOVE upper_cap with upper_cap
    df['price'] = df['price'].clip(upper=upper_cap)

    return df


def fix_reviews_column(df):
    """
    Q3, Q8–Q10, Q29
    - Converts reviews from string → int
    - "many" → NaN → 0 (new products with no reviews yet)
    """
    df['reviews'] = pd.to_numeric(df['reviews'], errors='coerce')
    df['reviews'] = df['reviews'].fillna(0).astype(int)
    return df


def fix_rating_column(df):
    """
    Q4–Q6, Q28
    - rating is already float64 but has 131 nulls
    - Fill with per-keyword median (contextual fill)
    """
    df['rating'] = df.groupby('keyword')['rating'].transform(
        lambda x: x.fillna(x.median())
    )
    return df


def fix_platform_column(df):
    """
    Q22–Q24
    - 8 casing variants → 4 clean platform names
    - str.title() = "amazon" → "Amazon", "AMAZON" → "Amazon"
    - str.strip() removes accidental spaces
    """
    df['platform'] = df['platform'].str.strip().str.title()
    # After fix: Amazon, Flipkart, Croma, Reliance Digital
    return df


def clean_title_column(df):
    """
    Q20–Q21
    - Removes trailing "!!!" noise from 136 product titles
    - r'\s*!+$' = match zero or more spaces + one or more !
      at the END of the string ($), then replace with ""
    """
    df['title'] = df['title'].str.replace(
        r'\s*!+$', '', regex=True
    ).str.strip()
    return df


def remove_duplicates(df):
    """
    Q11–Q13
    - Same product title at same price = duplicate listing
    - keep='first' retains the first occurrence
    - Result: 1,320 → 1,226 rows (94 duplicates removed)
    """
    before = len(df)
    df = df.drop_duplicates(subset=['title', 'price'], keep='first')
    print(f"[cleaner] Removed {before - len(df)} duplicates → {len(df)} rows remain")
    return df


def standardise_keyword(df):
    """Lowercase + strip keyword for consistent grouping."""
    df['keyword'] = df['keyword'].str.strip().str.lower()
    return df


# ══════════════════════════════════════════════════════════════
#  STEP 5 — FEATURE ENGINEERING
# ══════════════════════════════════════════════════════════════

def extract_brand(df):
    """
    Q30
    Extracts brand as the first word of the product title.
    "Samsung microwave oven..." → "Samsung"
    str.split() splits on whitespace → list → [0] = first word
    str.title() ensures consistent Title Case
    """
    df['brand'] = df['title'].str.split().str[0].str.title()
    return df


def assign_position(df):
    """
    For CSV rows that have no API position, we use row order
    within each keyword group as a proxy ranking.
    cumcount() gives 0,1,2,3... per group → +1 to start at 1
    """
    # Only fill NaN positions (API rows already have real positions)
    mask = df['position'].isna()
    df.loc[mask, 'position'] = df[mask].groupby('keyword').cumcount() + 1
    df['position'] = df['position'].astype(int)
    return df


def create_visibility_score(df):
    """
    Visibility score: position 1 = most visible = score 100
    Formula: (1 / position) * 100
    Position 1  → 100.0  (top result)
    Position 2  → 50.0
    Position 5  → 20.0
    Position 10 → 10.0
    Higher score = better visibility in search results
    """
    df['visibility_score'] = (1 / df['position'] * 100).round(2)
    return df


def create_price_range(df):
    """
    Categorises prices into 5 bands using pd.cut()
    These bands are set for Indian e-commerce (₹ values)
    pd.cut() divides continuous data into discrete buckets
    """
    bins   = [0, 5000, 15000, 30000, 60000, float('inf')]
    labels = ['Budget', 'Economy', 'Mid-range', 'Premium', 'Luxury']
    df['price_range'] = pd.cut(
        df['price'],
        bins=bins,
        labels=labels,
        include_lowest=True     # Includes 0 in the first bin
    )
    return df


def calculate_discount(df):
    """
    Calculates discount % = (raw_price - price) / raw_price × 100
    For CSV rows where raw_price is NaN (no original price given),
    we set raw_price = price → discount becomes 0%
    clip(lower=0) prevents negative discounts from bad data
    """
    df['raw_price'] = df['raw_price'].fillna(df['price'])
    df['discount_pct'] = (
        (df['raw_price'] - df['price']) / df['raw_price'] * 100
    ).clip(lower=0).round(2)
    return df


# ══════════════════════════════════════════════════════════════
#  MASTER FUNCTION — run everything in order
# ══════════════════════════════════════════════════════════════

def clean_and_engineer(df):
    """
    Runs all cleaning + feature engineering steps in sequence.
    Returns a fully clean, analysis-ready DataFrame.
    Called by app.py and db_connection.py
    """
    print("[cleaner] Starting data cleaning...")

    # ── Step 4: Clean ─────────────────────────────────────────
    df = standardise_keyword(df)     # lowercase keywords
    df = fix_price_column(df)        # string→float, -999→NaN, fill, cap
    df = fix_reviews_column(df)      # string→int, "many"→0
    df = fix_rating_column(df)       # fill 131 nulls with keyword median
    df = fix_platform_column(df)     # 8 variants → 4 clean names
    df = clean_title_column(df)      # strip trailing !!!
    df = remove_duplicates(df)       # drop 94 title+price duplicates

    # ── Step 5: Engineer ──────────────────────────────────────
    df = extract_brand(df)           # first word of title
    df = assign_position(df)         # proxy rank for CSV rows
    df = create_visibility_score(df) # 1/position × 100
    df = create_price_range(df)      # 5 price bands
    df = calculate_discount(df)      # (raw_price-price)/raw_price%

    print(f"[cleaner] Done. Final shape: {df.shape}")
    print(f"[cleaner] Columns: {df.columns.tolist()}")

    return df


# ══════════════════════════════════════════════════════════════
#  VALIDATION — run after cleaning to confirm quality
# ══════════════════════════════════════════════════════════════

def validate_clean_data(df):
    """Prints a quick health check. Run this after clean_and_engineer()."""
    print("\n=== DATA QUALITY REPORT ===")
    print(f"Shape:          {df.shape}")

    nulls = df.isnull().sum()
    real_nulls = nulls[nulls > 0]
    if len(real_nulls) == 0:
        print("Nulls:          ✅ None (except link/thumbnail — expected)")
    else:
        print(f"Nulls remaining:\n{real_nulls}")

    print(f"Duplicates:     {df.duplicated(subset=['title','price']).sum()} (should be 0)")
    print(f"Negative price: {(df['price'] < 0).sum()} (should be 0)")
    print(f"Price range:    ₹{df['price'].min():.0f} – ₹{df['price'].max():.0f}")
    print(f"Platforms:      {sorted(df['platform'].unique().tolist())}")
    print(f"Brands:         {df['brand'].nunique()} unique")
    print(f"Price ranges:   {df['price_range'].value_counts().to_dict()}")
    print("===========================\n")