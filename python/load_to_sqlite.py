"""
load_to_sqlite.py
------------------
Loads the two generated CSVs (fact_transactions, dim_users) into a
SQLite database called payments.db, so we can run SQL queries against
them with a proper JOIN between the fact and dimension table.
"""

import sqlite3
import pandas as pd

DB_PATH = "payments.db"

def main():
    conn = sqlite3.connect(DB_PATH)

    fact = pd.read_csv("data/fact_transactions.csv")
    dim = pd.read_csv("data/dim_users.csv")

    fact.to_sql("fact_transactions", conn, if_exists="replace", index=False)
    dim.to_sql("dim_users", conn, if_exists="replace", index=False)

    print(f"Loaded fact_transactions ({len(fact)} rows) and dim_users ({len(dim)} rows) into {DB_PATH}")
    conn.close()

if __name__ == "__main__":
    main()
