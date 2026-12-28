# Boston Airbnb SQL practice

A standalone beginner SQL exercise using the same Inside Airbnb Boston scrape as the original analysis. It loads a small set of columns into SQLite and runs readable queries. The notebook, its dependencies, and its outputs remain unchanged.

## Run it

From the repository root, use Python 3.9 or newer. The exercise uses only Python's standard library.

```bash
python3 sql_practice/practice.py
```

This downloads the [June 15, 2026 listings CSV](https://data.insideairbnb.com/united-states/ma/boston/2026-06-15/data/listings.csv.gz) from [Inside Airbnb](https://insideairbnb.com/) (data licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). An internet connection is needed for the download. The script prints the query results and keeps the database in memory by default.

To save a database for exploring or use a local copy of the source, run

```bash
python3 sql_practice/practice.py --database boston-practice.sqlite
python3 sql_practice/practice.py --input /path/to/listings.csv.gz
```

A plain `listings.csv` also works. The database option creates a new file and refuses to overwrite an existing one. If the SQLite command-line program is installed, open the saved file with

```bash
sqlite3 boston-practice.sqlite
```

Then enter `.headers on`, `.mode column`, and `.read sql_practice/queries/02_neighborhood_prices.sql` in the SQLite shell. Use `.quit` to exit.

## Explore the queries

| File | Question and SQL concepts |
| --- | --- |
| [01](queries/01_inexpensive_listings.sql) | Which reviewed listings cost less than $100 and have a rating of at least 4.8? Practice `SELECT`, `WHERE`, and `ORDER BY`. |
| [02](queries/02_neighborhood_prices.sql) | How many reviewed listings does each neighborhood have, and what is their average price? Practice `JOIN`, `GROUP BY`, `COUNT`, and `AVG`. |
| [03](queries/03_room_types.sql) | How do average prices vary by room type? Practice grouping and sorting. |
| [04](queries/04_practice_deal_share.sql) | What share of eligible listings in each neighborhood meet a simple practice deal rule? This introduces a grouped subquery, `JOIN`, and `CASE`. |
| [05](queries/05_original_deal_share.sql) | What share of the original notebook's exported listings are model-labeled good deals? This runs when a scored CSV is supplied. |

In query 02, `l` and `n` are short names for the listings and neighborhoods tables. The join matches their neighborhood IDs. `WHERE` filters rows before grouping, `COUNT(*)` counts rows in each group, and `AVG` calculates the mean price. Try changing the sort direction or adding a neighborhood filter in a copy of the query.

## How the data and deal rules work

The loader keeps one row per listing ID with a valid positive price, removes dollar signs and commas from prices, and stores missing ratings as SQL NULL. It creates `listings` and `neighborhoods` tables linked by `neighborhood_id`. Queries 01–04 use listings with more than one review. Missing neighborhoods or room types are excluded where the query needs them.

Query 04 defines a **practice deal** as a price below 80% of the average for the same neighborhood and room type, with a rating of at least 4.82. The benchmark includes reviewed listings in groups of at least five. The percentage denominator includes only listings with a rating in those groups. This is a simple comparison for SQL practice. The original project defines a good deal using the regression residual and rating.

To query the original model-based labels, run the original notebook and provide its `boston_airbnb_good_deals.csv` map export

```bash
python3 sql_practice/practice.py --scored-csv /path/to/boston_airbnb_good_deals.csv
```

The optional `scored_listings` table contains one row per exported listing and joins to neighborhoods by ID. Query 05 reports shares for the exported rows, which may differ from all raw listings. The original export has no listing ID, so it is kept separate from the raw listings table.

## Test

```bash
python3 -m unittest discover -s sql_practice -p 'test_*.py' -v
```

The tests use small local examples and cover filtering, joins, aggregation, deal percentages, optional labels, the CLI, and database overwrite protection.
