"""Load Boston Airbnb listings into SQLite and run the learning queries."""
import argparse
import csv
import gzip
import io
import math
from contextlib import contextmanager, ExitStack
from pathlib import Path
import sqlite3
import sys
from urllib.request import urlopen

DATA_URL = "https://data.insideairbnb.com/united-states/ma/boston/2026-06-15/data/listings.csv.gz"
QUERY_DIR = Path(__file__).resolve().parent / "queries"


@contextmanager
def open_listings(path=None):
    """Read the same CSV from a local file or the original data URL."""
    with ExitStack() as stack:
        if path is None:
            raw = stack.enter_context(urlopen(DATA_URL, timeout=60))
            compressed = True
        else:
            raw = stack.enter_context(Path(path).open("rb"))
            compressed = str(path).lower().endswith(".gz")
        if compressed:
            raw = stack.enter_context(gzip.GzipFile(fileobj=raw))
        yield stack.enter_context(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""))


def number(value):
    try:
        result = float((value or "").replace("$", "").replace(",", "").strip())
        return result if math.isfinite(result) else None
    except ValueError:
        return None


def create_tables(connection):
    connection.executescript("""
        PRAGMA foreign_keys = ON;
        CREATE TABLE neighborhoods (
            neighborhood_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        );
        CREATE TABLE listings (
            listing_id INTEGER PRIMARY KEY,
            neighborhood_id INTEGER REFERENCES neighborhoods(neighborhood_id),
            room_type TEXT,
            price REAL NOT NULL CHECK (price > 0),
            rating REAL,
            number_of_reviews INTEGER
        );
    """)


def neighborhood_id(connection, name):
    name = (name or "").strip()
    if not name:
        return None
    connection.execute("INSERT OR IGNORE INTO neighborhoods(name) VALUES (?)", (name,))
    return connection.execute(
        "SELECT neighborhood_id FROM neighborhoods WHERE name = ?", (name,)
    ).fetchone()[0]


def load_listings(connection, stream):
    reader = csv.DictReader(stream)
    required = {"id", "neighbourhood_cleansed", "room_type", "price",
                "review_scores_rating", "number_of_reviews"}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError("Missing listing columns: " + ", ".join(sorted(required - set(reader.fieldnames or []))))
    loaded = 0
    with connection:
        for row in reader:
            try:
                listing_id = int(row["id"])
            except (TypeError, ValueError):
                continue
            price = number(row["price"])
            if price is None or price <= 0:
                continue
            rating = number(row["review_scores_rating"])
            if rating is not None and not 0 <= rating <= 5:
                rating = None
            reviews = number(row["number_of_reviews"])
            reviews = int(reviews) if reviews is not None and reviews >= 0 and reviews.is_integer() else None
            cursor = connection.execute(
                """INSERT OR IGNORE INTO listings
                   (listing_id, neighborhood_id, room_type, price, rating, number_of_reviews)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (listing_id, neighborhood_id(connection, row["neighbourhood_cleansed"]),
                 (row["room_type"] or "").strip() or None, price, rating, reviews),
            )
            loaded += cursor.rowcount
    return loaded


def load_scores(connection, path):
    """Import one row per listing from the original notebook's map export."""
    connection.execute("""CREATE TABLE scored_listings (
        export_row_id INTEGER PRIMARY KEY,
        neighborhood_id INTEGER NOT NULL REFERENCES neighborhoods(neighborhood_id),
        good_deal INTEGER NOT NULL CHECK (good_deal IN (0, 1))
    )""")
    with open_listings(path) as stream, connection:
        reader = csv.DictReader(stream)
        required = {"neighbourhood_cleansed", "good_deal"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Scored CSV needs neighbourhood_cleansed and good_deal columns")
        for row in reader:
            area = neighborhood_id(connection, row["neighbourhood_cleansed"])
            label = (row["good_deal"] or "").strip()
            if area is None or label not in ("0", "1"):
                raise ValueError(f"Invalid neighborhood or good_deal at CSV line {reader.line_num}")
            connection.execute(
                "INSERT INTO scored_listings(neighborhood_id, good_deal) VALUES (?, ?)",
                (area, int(label)),
            )


def run_queries(connection, include_scores=False):
    for path in sorted(QUERY_DIR.glob("*.sql")):
        if path.name.startswith("05_") and not include_scores:
            continue
        print("\n" + path.stem)
        cursor = connection.execute(path.read_text(encoding="utf-8"))
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow([column[0] for column in cursor.description])
        writer.writerows(cursor)


def save_database(connection, path):
    # Create exclusively so an existing file is never overwritten.
    path = Path(path)
    with path.open("xb"):
        pass
    try:
        destination = sqlite3.connect(str(path))
        try:
            connection.backup(destination)
        finally:
            destination.close()
    except Exception:
        path.unlink()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Local listings.csv or listings.csv.gz (default: download)")
    parser.add_argument("--database", type=Path, help="Save a new SQLite database; existing files are never overwritten")
    parser.add_argument("--scored-csv", type=Path, help="Optional original notebook map CSV with good_deal labels")
    args = parser.parse_args()
    connection = sqlite3.connect(":memory:")
    try:
        create_tables(connection)
        with open_listings(args.input) as stream:
            count = load_listings(connection, stream)
        print(f"Loaded {count} listings with valid IDs and positive prices.")
        if args.scored_csv:
            load_scores(connection, args.scored_csv)
        run_queries(connection, bool(args.scored_csv))
        if args.database:
            save_database(connection, args.database)
            print(f"\nSaved database to {args.database}")
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.exit(1, f"Error: {exc}\n")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
