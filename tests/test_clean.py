import pandas as pd
import pytest

from src.clean import sales_rule_failures, validate

COLS = ["id", "day"]


def test_duplicates_and_bad_dates():
    df = pd.DataFrame({"id": [1, 1, 2], "day": ["2024-01-01", "2024-01-01", "oops"]})
    clean, bad, dupes = validate(df, ["id"], ["day"], COLS)
    assert (len(clean), len(bad), dupes) == (1, 1, 1)


def test_conflicting_keys_are_rejected():
    df = pd.DataFrame({"id": [1, 1], "day": ["2024-01-01", "2024-01-02"]})
    clean, bad, _ = validate(df, ["id"], ["day"], COLS)
    assert clean.empty and len(bad) == 2


def test_missing_column_raises():
    with pytest.raises(ValueError):
        validate(pd.DataFrame({"id": [1]}), ["id"], [], COLS)


def test_business_rules():
    s = pd.DataFrame({"Quantity": [0], "NetPrice": [12.0], "UnitPrice": [10.0],
                      "UnitCost": [5.0], "OrderDate": [2], "DeliveryDate": [1],
                      "CustomerKey": [9], "ProductKey": [1], "StoreKey": [1]})
    dims = {"customer": pd.DataFrame({"CustomerKey": [1]}),
            "product": pd.DataFrame({"ProductKey": [1]}),
            "store": pd.DataFrame({"StoreKey": [1]})}
    failed = sales_rule_failures(s, dims).iloc[0]
    assert set(failed[failed].index) == {
        "quantity <= 0", "net price above list price",
        "delivered before ordered", "unknown CustomerKey"}
