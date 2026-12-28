# SQL Practice

I used SQLite to practice SQL with Boston Airbnb data from [Inside Airbnb](https://insideairbnb.com/).

## Run

From the main project folder:

    python3 sql_practice/practice.py

This downloads the CSV and runs the SQL files in the queries folder. No extra packages are needed.

## Queries

- 01 shows cheap, highly rated listings.
- 02 shows the average price and listing count by neighborhood.
- 03 compares prices by room type.
- 04 shows the percent of listings under $100 with a rating of 4.82 or more.

The queries use listings with more than one review. Query 04 uses a simple practice deal rule. The main project uses a regression model to define good deals.

Data: [June 15, 2026 Boston listings](https://data.insideairbnb.com/united-states/ma/boston/2026-06-15/data/listings.csv.gz), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
