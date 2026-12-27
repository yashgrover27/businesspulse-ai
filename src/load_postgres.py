"""Load the cleaned Parquet files into the PostgreSQL tables."""
import getpass
import os
import sys

import pandas as pd
import psycopg

from src.ingest import ROOT

# parquet file -> table. Column order matches sql/01_schema.sql.
# Dimensions come first because fact_sales refers to them.
TABLES = {
    "customer": "dim_customer",
    "product": "dim_product",
    "store": "dim_store",
    "sales": "fact_sales",
}


def load(conn) -> None:
    with conn.cursor() as cur:
        cur.execute("TRUNCATE fact_sales, dim_customer, dim_product, dim_store")
        for file, table in TABLES.items():
            df = pd.read_parquet(ROOT / "data" / "processed" / f"{file}.parquet")
            df = df.astype(object).where(df.notna(), None)  # blanks become NULL
            with cur.copy(f"COPY {table} FROM STDIN") as copy:
                for row in df.itertuples(index=False, name=None):
                    copy.write_row(row)
            cur.execute(f"SELECT COUNT(*) FROM {table}")
            count = cur.fetchone()[0]
            if count != len(df):
                raise ValueError(f"{table}: expected {len(df)} rows, got {count}")
            print(f"{table}: {count:,} rows")


def main() -> None:
    password = os.getenv("PGPASSWORD") or getpass.getpass("PostgreSQL password: ")
    try:
        # one transaction: if anything fails, nothing is half-loaded
        with psycopg.connect(host="localhost", port=os.getenv("PGPORT", "5432"),
                             dbname="businesspulse", user="postgres",
                             password=password) as conn:
            load(conn)
    except (psycopg.Error, FileNotFoundError, ValueError) as exc:
        sys.exit(f"Load failed: {exc}")
    print("Load complete.")


if __name__ == "__main__":
    main()
