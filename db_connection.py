# ============================================================
# utils/db_connection.py
# Handles: Step 6 — SQLite storage + all reusable query functions
# ============================================================

import sqlite3
import pandas as pd
import os

DB_PATH = "data/brand_visibility.db"   # Single file — commit this to Git


# ══════════════════════════════════════════════════════════════
#  CONNECTION HELPER
# ══════════════════════════════════════════════════════════════

def get_connection():
    """
    Returns a live SQLite connection.
    Called by every query function below.
    check_same_thread=False is needed for Streamlit
    (Streamlit runs multiple threads — SQLite needs this flag)
    """
    return sqlite3.connect(DB_PATH, check_same_thread=False)


# ══════════════════════════════════════════════════════════════
#  CREATE TABLE + INSERT DATA
# ══════════════════════════════════════════════════════════════

def create_table(conn):
    """
    Defines the products table schema.
    Run ONCE when setting up the DB.
    DROP TABLE IF EXISTS lets you re-run safely during development.
    """
    conn.execute("DROP TABLE IF EXISTS products")
    conn.execute("""
        CREATE TABLE products (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            keyword          TEXT    NOT NULL,
            title            TEXT    NOT NULL,
            brand            TEXT,
            price            REAL,
            raw_price        REAL,
            discount_pct     REAL,
            price_range      TEXT,
            rating           REAL,
            reviews          INTEGER,
            platform         TEXT,
            position         INTEGER,
            visibility_score REAL,
            delivery         TEXT,
            source           TEXT,
            link             TEXT,
            thumbnail        TEXT
        )
    """)
    conn.commit()
    print("[db] Table 'products' created.")


def insert_data(df, conn):
    """
    Inserts the cleaned DataFrame into the products table.
    to_sql() with if_exists='append' adds rows without touching schema.
    index=False prevents pandas from writing the 0,1,2 row index as a column.
    """
    cols = [
        'keyword', 'title', 'brand', 'price', 'raw_price',
        'discount_pct', 'price_range', 'rating', 'reviews',
        'platform', 'position', 'visibility_score',
        'delivery', 'source', 'link', 'thumbnail'
    ]
    df[cols].to_sql('products', conn, if_exists='append', index=False)
    conn.commit()

    # Verify
    cursor = conn.execute("SELECT COUNT(*) FROM products")
    count = cursor.fetchone()[0]
    print(f"[db] Inserted {count} rows into products table.")


def initialise_db(df):
    """
    Master function — creates DB from scratch and inserts all data.
    Call this ONCE from your pipeline (app.py or a setup script).
    """
    os.makedirs("data", exist_ok=True)
    conn = get_connection()
    create_table(conn)
    insert_data(df, conn)
    conn.close()
    print(f"[db] Database ready at: {DB_PATH}")


# ══════════════════════════════════════════════════════════════
#  QUERY FUNCTIONS (used by Streamlit pages + EDA notebook)
# ══════════════════════════════════════════════════════════════

def load_all_products():
    """Loads entire products table as a DataFrame. Used for EDA."""
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM products", conn)
    conn.close()
    return df


def get_filtered_products(keyword=None, platform=None,
                          brand=None, min_price=None,
                          max_price=None, min_rating=None,
                          price_range=None):
    """
    Dynamic filter function for Streamlit sidebar.
    Builds a WHERE clause only for filters that are actually set.
    Uses ? placeholders — NEVER string format into SQL (SQL injection risk).

    How it works:
      conditions = []   → list of WHERE clauses
      params     = []   → list of values matching each ?
      → joined with AND → safe parameterised query
    """
    conditions = []
    params     = []

    if keyword:
        conditions.append("keyword = ?")
        params.append(keyword)

    if platform:
        conditions.append("platform = ?")
        params.append(platform)

    if brand:
        conditions.append("brand = ?")
        params.append(brand)

    if min_price is not None:
        conditions.append("price >= ?")
        params.append(min_price)

    if max_price is not None:
        conditions.append("price <= ?")
        params.append(max_price)

    if min_rating is not None:
        conditions.append("rating >= ?")
        params.append(min_rating)

    if price_range:
        conditions.append("price_range = ?")
        params.append(price_range)

    # Build SQL
    where = "WHERE " + " AND ".join(conditions) if conditions else ""
    query = f"SELECT * FROM products {where} ORDER BY position ASC"

    conn = get_connection()
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df


# ── Specific query functions (used by each Streamlit page) ───

def get_kpis():
    """Returns headline KPIs for the Overview tab."""
    conn = get_connection()
    cur  = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM products")
    total_products = cur.fetchone()[0]

    cur.execute("SELECT ROUND(AVG(price), 2) FROM products")
    avg_price = cur.fetchone()[0]

    cur.execute("SELECT ROUND(AVG(rating), 2) FROM products")
    avg_rating = cur.fetchone()[0]

    cur.execute("SELECT SUM(reviews) FROM products")
    total_reviews = cur.fetchone()[0]

    cur.execute("SELECT ROUND(AVG(visibility_score), 2) FROM products")
    avg_visibility = cur.fetchone()[0]

    conn.close()
    return {
        "total_products":  total_products,   # 1226
        "avg_price":       avg_price,         # ₹25,968
        "avg_rating":      avg_rating,        # 3.80
        "total_reviews":   total_reviews,     # sum of all reviews
        "avg_visibility":  avg_visibility     # avg score
    }


def get_brand_stats():
    """Brand analysis for Brand Insights page."""
    conn = get_connection()
    df = pd.read_sql("""
        SELECT
            brand,
            COUNT(*)                        AS product_count,
            ROUND(AVG(price), 2)            AS avg_price,
            ROUND(AVG(rating), 2)           AS avg_rating,
            ROUND(AVG(visibility_score), 2) AS avg_visibility,
            ROUND(AVG(position), 2)         AS avg_position,
            SUM(reviews)                    AS total_reviews
        FROM products
        GROUP BY brand
        ORDER BY product_count DESC
    """, conn)
    conn.close()
    return df


def get_platform_stats():
    """Platform comparison for Platform Analysis page."""
    conn = get_connection()
    df = pd.read_sql("""
        SELECT
            platform,
            COUNT(*)                        AS product_count,
            ROUND(AVG(price), 2)            AS avg_price,
            ROUND(AVG(rating), 2)           AS avg_rating,
            ROUND(AVG(position), 2)         AS avg_position,
            ROUND(AVG(visibility_score), 2) AS avg_visibility,
            ROUND(AVG(discount_pct), 2)     AS avg_discount
        FROM products
        GROUP BY platform
        ORDER BY product_count DESC
    """, conn)
    conn.close()
    return df


def get_top_products(limit=10):
    """Top products by visibility score for Product Explorer."""
    conn = get_connection()
    df = pd.read_sql(f"""
        SELECT
            title, brand, price, rating, reviews,
            platform, position, visibility_score,
            price_range, discount_pct, keyword
        FROM products
        ORDER BY visibility_score DESC
        LIMIT {limit}
    """, conn)
    conn.close()
    return df


def get_filter_options():
    """
    Returns all unique values for each Streamlit sidebar filter.
    Called once on app startup to populate the dropdowns.
    """
    conn = get_connection()
    cur  = conn.cursor()

    def fetch_list(col):
        cur.execute(f"SELECT DISTINCT {col} FROM products ORDER BY {col}")
        return [r[0] for r in cur.fetchall() if r[0]]

    options = {
        "keywords":     fetch_list("keyword"),
        "platforms":    fetch_list("platform"),
        "brands":       fetch_list("brand"),
        "price_ranges": fetch_list("price_range"),
        "deliveries":   fetch_list("delivery"),
    }
    conn.close()
    return options