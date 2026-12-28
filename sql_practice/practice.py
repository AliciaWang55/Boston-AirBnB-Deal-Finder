import csv
import gzip
import io
import sqlite3
from pathlib import Path
from urllib.request import urlopen

DATA_URL = "https://data.insideairbnb.com/united-states/ma/boston/2026-06-15/data/listings.csv.gz"

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE neighborhoods (
    neighborhood_id INTEGER PRIMARY KEY,
    name TEXT UNIQUE
);
CREATE TABLE listings (
    listing_id INTEGER PRIMARY KEY,
    neighborhood_id INTEGER,
    room_type TEXT,
    price REAL,
    rating REAL,
    number_of_reviews INTEGER
);
""")

# Read the Airbnb CSV
with urlopen(DATA_URL, timeout=60) as response:
    with gzip.GzipFile(fileobj=response) as file:
        with io.TextIOWrapper(file, encoding="utf-8") as text:
            for row in csv.DictReader(text):
                try:
                    price = float(row["price"].replace("$", "").replace(",", ""))
                    rating = float(row["review_scores_rating"]) if row["review_scores_rating"] else None
                    reviews = int(row["number_of_reviews"] or 0)
                    listing_id = int(row["id"])
                except ValueError:
                    continue
                name = row["neighbourhood_cleansed"]
                if price <= 0 or not name:
                    continue
                db.execute("INSERT OR IGNORE INTO neighborhoods (name) VALUES (?)", (name,))
                neighborhood_id = db.execute(
                    "SELECT neighborhood_id FROM neighborhoods WHERE name = ?", (name,)
                ).fetchone()[0]
                db.execute(
                    "INSERT OR IGNORE INTO listings VALUES (?, ?, ?, ?, ?, ?)",
                    (listing_id, neighborhood_id, row["room_type"], price, rating, reviews),
                )

# Run the SQL files
query_folder = Path(__file__).parent / "queries"
for query in sorted(query_folder.glob("*.sql")):
    print("\n" + query.name)
    cursor = db.execute(query.read_text())
    print(*(column[0] for column in cursor.description), sep=" | ")
    for row in cursor:
        print(*row, sep=" | ")

db.close()
