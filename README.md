# Brand Visibility Intelligence Dashboard

## Project Overview
This project builds an end-to-end Brand Visibility Intelligence 
Dashboard for Indian e-commerce products. Data was extracted from 
Google Shopping using SerpAPI and combined with a provided dataset 
covering 5 product categories across 4 major platforms.

## Problem Statement
Analyze how different brands perform in search rankings, pricing 
strategies, and platform competition across Indian e-commerce 
platforms including Amazon, Flipkart, Croma, and Reliance Digital.

## Dataset
- Source 1: SerpAPI Google Shopping API (200 products)
- Source 2: brand_dirty_dataset.csv (1,320 products)
- Final merged dataset: 1,426 products across 5 keywords
- Platforms: Amazon, Flipkart, Croma, Reliance Digital

## Keywords Searched
1. Air Fryer India
2. Men Running Shoes
3. Microwave Oven Convection
4. Office Chair Ergonomic
5. Power Bank Fast Charging

## Project Steps
1. Data Extraction — SerpAPI Google Shopping API
2. Load CSV — brand_dirty_dataset.csv
3. Data Merging — Combined API + CSV using pd.concat()
4. Data Cleaning — Fixed types, nulls, duplicates, outliers
5. Feature Engineering — Brand, visibility score, price range
6. SQL Storage — SQLite database (brand_visibility.db)
7. EDA — Answered 30 questions with charts
8. Dashboard — Power BI + Streamlit
9. Insights — Business recommendations

## Data Cleaning Steps
- Converted price and reviews from string to numeric
- Filled 218 missing prices with keyword-level median
- Filled 131 missing ratings with keyword-level median
- Standardised platform names (8 variants → 4 clean names)
- Removed 136 noisy titles (!!!)
- Removed 94 duplicate rows
- Capped 47 outlier prices at ₹68,858 (IQR method)

## Key Business Insights

### 1. Price does not determine ranking
Correlation between price and position = 0.21 (weak).
Expensive products do not automatically rank higher.
Brands should focus on platform optimisation rather than 
assuming premium pricing drives visibility.

### 2. Rating does not determine ranking
Correlation between rating and position = -0.09 (near zero).
Even highly rated products (4.5+) appear at position 200+.
Platform algorithms favour other factors over customer ratings.

### 3. LG is the most consistent brand
LG appears in top 10 positions 10 times across all keywords.
It maintains strong presence across all 4 platforms.

### 4. Amazon leads in product listings
Amazon has 372 products (26% of all listings) — the highest 
among all platforms. It is the most competitive platform.

### 5. Croma offers best value
Croma has the highest average rating (3.83) and the lowest 
average price (₹24,446) among the big 4 platforms — making 
it the best value platform for customers.

### 6. Mid-range dominates
507 products (35%) fall in the Mid-range category (₹15,000–₹30,000).
This is the most competitive price segment for all brands.

### 7. Reliance Digital is most expensive
Reliance Digital has the highest average price at ₹26,884 — 
₹3,561 more expensive than Amazon on average.

### 8. Small brands dominate visibility
Wipro and HRX both score 100 visibility (position 1) despite 
being smaller brands. Niche positioning can beat large brands 
in specific search categories.

## Tools Used
- Python 3
- Pandas — data cleaning and analysis
- NumPy — numerical operations
- Matplotlib / Seaborn — EDA charts
- Plotly — interactive dashboard charts
- Streamlit — web dashboard
- Power BI — business intelligence dashboard
- SQLite — data storage
- SerpAPI — data extraction

## How to Run

### Jupyter Notebook (EDA)