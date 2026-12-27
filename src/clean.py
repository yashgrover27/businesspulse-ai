"""Type, validate and save the data, then write a quality report."""
import sys

import pandas as pd

from src.ingest import ROOT, RAW

OUT = ROOT / "data" / "processed"
REJECTED = ROOT / "data" / "rejected"

# table: (file, key columns, date columns, columns to keep)
TABLES = {
    "customer": ("customer.csv", ["CustomerKey"], [],
                 ["CustomerKey", "Gender", "Age", "City", "State", "Country",
                  "CountryFull", "Continent"]),
    "product": ("product.csv", ["ProductKey"], [],
                ["ProductKey", "ProductName", "Brand", "CategoryName",
                 "SubCategoryName", "Cost", "Price"]),
    "store": ("store.csv", ["StoreKey"], ["OpenDate", "CloseDate"],
              ["StoreKey", "CountryCode", "CountryName", "State", "OpenDate",
               "CloseDate", "Status"]),
    "sales": ("sales.csv", ["OrderKey", "LineNumber"], ["OrderDate", "DeliveryDate"],
              ["OrderKey", "LineNumber", "OrderDate", "DeliveryDate", "CustomerKey",
               "StoreKey", "ProductKey", "Quantity", "UnitPrice", "NetPrice",
               "UnitCost", "CurrencyCode", "ExchangeRate"]),
}
OPTIONAL = {"CloseDate", "Status"}  # blank means the store is still open


def read(file: str) -> pd.DataFrame:
    # keep_default_na=False: otherwise the code "NA" is silently read as missing
    return pd.read_csv(RAW / file, keep_default_na=False, na_values=[""],
                       low_memory=False)


def validate(df, keys, dates, columns):
    """Return (clean rows, rejected rows, duplicate count)."""
    missing = set(columns) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    df = df[columns].copy()  # also drops names and street addresses
    before = len(df)
    df = df.drop_duplicates()
    duplicates = before - len(df)
    for col in dates:
        df[col] = pd.to_datetime(df[col], format="%Y-%m-%d", errors="coerce")
    required = [c for c in columns if c not in OPTIONAL]
    bad = df[required].isna().any(axis=1) | df.duplicated(keys, keep=False)
    return df[~bad], df[bad], duplicates


def sales_rule_failures(s, dims):
    rules = {
        "quantity <= 0": ~(s.Quantity > 0),
        "negative price or cost": (s.NetPrice < 0) | (s.UnitCost < 0),
        "net price above list price": s.NetPrice > s.UnitPrice + 1e-6,
        "delivered before ordered": s.DeliveryDate < s.OrderDate,
    }
    for table, key in [("customer", "CustomerKey"), ("product", "ProductKey"),
                       ("store", "StoreKey")]:
        rules[f"unknown {key}"] = ~s[key].isin(dims[table][key])
    return pd.DataFrame(rules)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    REJECTED.mkdir(parents=True, exist_ok=True)
    clean, rows = {}, []
    for name, (file, keys, dates, columns) in TABLES.items():
        if not (RAW / file).exists():
            sys.exit(f"{file} not found. Run: python -m src.ingest")
        raw = read(file)
        df, bad, dupes = validate(raw, keys, dates, columns)
        if name == "sales":
            failures = sales_rule_failures(df, clean)
            failed = failures.any(axis=1)
            bad, df = pd.concat([bad, df[failed]]), df[~failed]
        if len(bad) > 0.01 * len(raw):
            sys.exit(f"{name}: {len(bad)} rows rejected (over 1%). Investigate.")
        bad.to_csv(REJECTED / f"{name}.csv", index=False)
        df.to_parquet(OUT / f"{name}.parquet", index=False)
        clean[name] = df
        rows.append(f"| {name} | {len(raw):,} | {dupes} | {len(bad)} | {len(df):,} |")

    s = clean["sales"]
    revenue = (s.Quantity * s.NetPrice).sum()
    cost = (s.Quantity * s.UnitCost).sum()
    lines = read("orderrows.csv")
    reconciled = (len(lines) == len(s) and
                  abs((lines.Quantity * lines.NetPrice).sum() - revenue) < 0.01)
    orders = s.groupby("CustomerKey").OrderKey.nunique()

    report = [
        "# Data quality report", "",
        "| Table | Raw rows | Duplicates removed | Rejected | Clean rows |",
        "|---|---|---|---|---|", *rows, "",
        "## Checks",
        f"- Order dates: {s.OrderDate.min():%Y-%m-%d} to {s.OrderDate.max():%Y-%m-%d}",
        f"- sales.csv reconciles with orderrows.csv: {'PASS' if reconciled else 'FAIL'}",
        f"- Lines sold below cost (kept, flagged): {(s.NetPrice < s.UnitCost).sum():,}",
        "",
        "## Profile (synthetic data)",
        f"- Revenue: {revenue:,.2f}",
        f"- Gross margin: {(revenue - cost) / revenue:.1%}",
        f"- Customers who bought: {len(orders):,} of {len(clean['customer']):,}",
        f"- Buyers with 2+ orders: {(orders > 1).mean():.1%}",
    ]
    (ROOT / "docs" / "data_quality_report.md").write_text(
        "\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    if not reconciled:
        sys.exit("Reconciliation failed.")


if __name__ == "__main__":
    main()
