
import sqlite3
from pathlib import Path
import pandas as pd
from contextlib import contextmanager


# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "stayfinder.db"
CSV_PATH = BASE_DIR / "data" / "house_rent.csv"


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

@contextmanager
def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        with connection:
            yield connection
    finally:
        connection.close()


# --------------------------------------------------
# CREATE DATABASE TABLES
# --------------------------------------------------

def init_db():
    with get_db() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS rental_listings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                posted_on TEXT,
                bhk INTEGER,
                rent REAL,
                size REAL,
                floor TEXT,
                area_type TEXT,
                locality TEXT,
                city TEXT,
                furnishing TEXT,
                tenant_preferred TEXT,
                bathroom INTEGER,
                point_of_contact TEXT
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_city
            ON rental_listings(city)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_rent
            ON rental_listings(rent)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_locality
            ON rental_listings(locality)
        """)

    print("Database initialized successfully!")


# --------------------------------------------------
# IMPORT KAGGLE DATASET
# --------------------------------------------------

def import_dataset():

    if not CSV_PATH.exists():
        print(f"Dataset not found: {CSV_PATH}")
        print("Place house_rent.csv inside the data folder.")
        return

    df = pd.read_csv(CSV_PATH)

    # Rename CSV columns to database column names
    df = df.rename(columns={
        "Posted On": "posted_on",
        "BHK": "bhk",
        "Rent": "rent",
        "Size": "size",
        "Floor": "floor",
        "Area Type": "area_type",
        "Area Locality": "locality",
        "City": "city",
        "Furnishing Status": "furnishing",
        "Tenant Preferred": "tenant_preferred",
        "Bathroom": "bathroom",
        "Point of Contact": "point_of_contact"
    })

    columns = [
        "posted_on",
        "bhk",
        "rent",
        "size",
        "floor",
        "area_type",
        "locality",
        "city",
        "furnishing",
        "tenant_preferred",
        "bathroom",
        "point_of_contact"
    ]

    df = df[columns]

    # Replace missing values with None for SQLite
    df = df.astype(object).where(pd.notna(df), None)

    records = [
        tuple(row)
        for row in df.itertuples(index=False, name=None)
    ]

    with get_db() as conn:

        # Refresh the dataset to avoid duplicate records
        conn.execute("DELETE FROM rental_listings")

        conn.executemany("""
            INSERT INTO rental_listings (
                posted_on,
                bhk,
                rent,
                size,
                floor,
                area_type,
                locality,
                city,
                furnishing,
                tenant_preferred,
                bathroom,
                point_of_contact
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, records)

    print(f"Successfully imported {len(records)} rental listings!")


# --------------------------------------------------
# RUN DATABASE SETUP
# --------------------------------------------------

if __name__ == "__main__":

    init_db()
    import_dataset()

    with get_db() as conn:
        result = conn.execute(
            "SELECT COUNT(*) FROM rental_listings"
        ).fetchone()

        print(f"Total listings in database: {result[0]}")
