# ============================================================
# utils/data_loader.py
# Handles: Step 2 (load CSV) + Step 3 (merge with API data)
# ============================================================

import pandas as pd
import numpy as np
import os

# ── Step 2: Load the dirty CSV ────────────────────────────────
def load_csv_data(filepath="data/brand_dirty_dataset.csv"):
    """Loads the provided dirty CSV dataset."""
    df = pd.read_csv(filepath)
    print(f"[data_loader] CSV loaded: {df.shape[0]} rows, {df.shape[1]} cols")
    return df


# ── Step 1 output loader (reads saved API CSV) ────────────────
def load_api_data(filepath="data/api_raw_data.csv"):
    """Loads the API-extracted data saved from api_helper.py."""
    if not os.path.exists(filepath):
        print(f"[data_loader] API file not found at {filepath}, skipping.")
        return pd.DataFrame()   # Return empty DataFrame safely
    df = pd.read_csv(filepath)
    print(f"[data_loader] API data loaded: {df.shape[0]} rows")
    return df


# ── Step 3: Merge both datasets ───────────────────────────────
def merge_datasets(df_api, df_csv):
    """
    Aligns columns and merges API + CSV data using concat().
    Returns a single unified DataFrame with a 'source' column.
    """
    ALL_COLUMNS = [
        'keyword', 'title', 'price', 'raw_price',
        'rating', 'reviews', 'platform', 'position',
        'delivery', 'link', 'thumbnail', 'source'
    ]

    # Add missing columns to CSV (API-only fields → NaN)
    for col in ['raw_price', 'position', 'link', 'thumbnail']:
        if col not in df_csv.columns:
            df_csv[col] = np.nan

    # Tag source for traceability
    if not df_api.empty:
        df_api['source'] = 'API'
    df_csv['source'] = 'CSV'

    # Align column order
    if not df_api.empty:
        df_api = df_api[ALL_COLUMNS]
    df_csv = df_csv[ALL_COLUMNS]

    # Stack rows
    frames = [df_api, df_csv] if not df_api.empty else [df_csv]
    df_merged = pd.concat(frames, ignore_index=True)

    print(f"[data_loader] Merged: {len(df_merged)} total rows")
    print(f"[data_loader] Source breakdown:\n{df_merged['source'].value_counts().to_string()}")
    return df_merged


# ── Convenience: run all in one call ─────────────────────────
def load_and_merge(
    csv_path="data/brand_dirty_dataset.csv",
    api_path="data/api_raw_data.csv",
    save_path="data/merged_dataset.csv"
):
    """One-liner to load both sources and merge. Called by app.py."""
    df_csv = load_csv_data(csv_path)
    df_api = load_api_data(api_path)
    df_merged = merge_datasets(df_api, df_csv)

    os.makedirs("data", exist_ok=True)
    df_merged.to_csv(save_path, index=False)
    print(f"[data_loader] Saved merged dataset → {save_path}")
    return df_merged