# Data quality report

| Table | Raw rows | Duplicates removed | Rejected | Clean rows |
|---|---|---|---|---|
| customer | 104,990 | 0 | 0 | 104,990 |
| product | 2,517 | 0 | 0 | 2,517 |
| store | 74 | 0 | 0 | 74 |
| sales | 223,974 | 0 | 0 | 223,974 |

## Checks
- Order dates: 2016-05-18 to 2025-12-31
- sales.csv reconciles with orderrows.csv: PASS
- Lines sold below cost (kept, flagged): 0

## Profile (synthetic data)
- Revenue: 218,814,471.71
- Gross margin: 55.9%
- Customers who bought: 52,189 of 104,990
- Buyers with 2+ orders: 48.8%
