# Dataset

- Source: https://github.com/sql-bi/Contoso-Data-Generator-V2-Data (release `ready-to-use-data`, `csv-100k.7z`)
- Publisher: SQLBI. Licence: MIT (keep SQLBI's copyright and licence notice if you redistribute the data).
- Nature: **synthetic** data for a fictitious company. Findings are not real market insights.
- Integrity: the download is pinned by SHA-256 in `src/ingest.py`.
- Money: in the 100K files, UnitPrice matches the product list price in every currency (median ratio 1.0), so amounts are treated as one base currency (USD). ExchangeRate is not applied to them.
- Privacy: names and street addresses are dropped during cleaning.
