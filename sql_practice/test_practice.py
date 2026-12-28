"""Offline tests for the SQL learning example."""
import csv
import io
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

import practice


def listing_csv():
    stream = io.StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(["id", "neighbourhood_cleansed", "room_type", "price",
                     "review_scores_rating", "number_of_reviews"])
    writer.writerow([1, "Back Bay", "Private room", "$50.00", 4.9, 3])
    for listing_id in range(2, 7):
        writer.writerow([listing_id, "Back Bay", "Private room", "$100.00",
                         "" if listing_id == 6 else 4.9, 3])
    writer.writerow([1, "Back Bay", "Private room", "$50.00", 4.9, 3])
    writer.writerow([7, "Back Bay", "Private room", "", 5, 3])
    writer.writerow([8, "South End", "Entire home/apt", "$200.00", 5, 1])
    stream.seek(0)
    return stream


class PracticeTests(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        practice.create_tables(self.connection)
        self.assertEqual(practice.load_listings(self.connection, listing_csv()), 7)

    def tearDown(self):
        self.connection.close()

    def query(self, filename):
        sql = (practice.QUERY_DIR / filename).read_text()
        return self.connection.execute(sql).fetchall()

    def test_filter_and_sort(self):
        self.assertEqual(self.query("01_inexpensive_listings.sql"), [(1, "Private room", 50.0, 4.9)])

    def test_join_and_aggregates(self):
        self.assertEqual(self.query("02_neighborhood_prices.sql"), [("Back Bay", 6, 91.67)])
        self.assertEqual(self.query("03_room_types.sql"), [("Private room", 6, 91.67)])

    def test_practice_deal_denominator(self):
        self.assertEqual(self.query("04_practice_deal_share.sql"), [("Back Bay", 5, 1, 20.0)])

    def test_original_labels(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scores.csv"
            path.write_text("neighbourhood_cleansed,good_deal\nBack Bay,1\nBack Bay,0\nSouth End,0\n")
            practice.load_scores(self.connection, path)
            self.assertEqual(self.query("05_original_deal_share.sql"),
                             [("Back Bay", 2, 1, 50.0), ("South End", 1, 0, 0.0)])

    def test_database_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "practice.sqlite"
            practice.save_database(self.connection, path)
            with self.assertRaises(FileExistsError):
                practice.save_database(self.connection, path)
            with sqlite3.connect(path) as saved:
                self.assertEqual(saved.execute("SELECT COUNT(*) FROM listings").fetchone()[0], 7)

    def test_cli_offline(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "listings.csv"
            source.write_text(listing_csv().getvalue())
            result = subprocess.run(
                [sys.executable, str(Path(practice.__file__)), "--input", str(source)],
                capture_output=True, text=True, check=True,
            )
            self.assertIn("Loaded 7 listings", result.stdout)
            self.assertIn("Back Bay,5,1,20.0", result.stdout)
            self.assertNotIn("05_original_deal_share", result.stdout)


if __name__ == "__main__":
    unittest.main()
