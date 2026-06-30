# utils/api_helper.py
# Handles all SerpAPI calls for the project
# ──────────────────────────────────────────

import requests
import pandas as pd
import time
import os

# ── YOUR API KEY ───────────────────────────────────────
API_KEY = "c72ead41b68d9f322fc18f98a402257833d17fffa3cf4a7cb9bf0f810a444993"

# ── KEYWORDS we want to search ─────────────────────────
KEYWORDS = [
    "air fryer India",
    "men running shoes",
    "microwave oven convection",
    "office chair ergonomic",
    "power bank fast charging",
]


# ── FUNCTION 1: search ONE keyword ─────────────────────
def fetch_products(keyword):

    params = {
        "engine":  "google_shopping",
        "q":       keyword,
        "api_key": API_KEY,
        "num":     40,
        "gl":      "in",
        "hl":      "en",
    }

    response = requests.get("https://serpapi.com/search", params=params)

    # If something went wrong, stop and show the error
    if response.status_code != 200:
        print(f"Error for '{keyword}': {response.status_code}")
        return []

    # Read the response as a dictionary
    data = response.json()

    # Get the products list from the dictionary
    results = data.get("shopping_results", [])

    # Pick only the columns we need
    products = []
    for item in results:
        row = {
            "keyword":  keyword,
            "title":    item.get("title"),
            "price":    item.get("extracted_price"),
            "rating":   item.get("rating"),
            "reviews":  item.get("reviews"),
            "platform": item.get("source"),
            "position": item.get("position"),
            "delivery": item.get("delivery"),
        }
        products.append(row)

    return products


# ── FUNCTION 2: search ALL keywords and save CSV ───────
def fetch_all_data():

    all_products = []

    for keyword in KEYWORDS:
        print(f"Searching: {keyword} ...")
        products = fetch_products(keyword)
        all_products.extend(products)
        print(f"  Got {len(products)} products")
        time.sleep(1)

    # Turn list into a table
    df = pd.DataFrame(all_products)

    # Save to CSV
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/api_raw_data.csv", index=False)

    print(f"\nTotal products collected: {len(df)}")
    print("Saved → data/api_raw_data.csv")

    return df