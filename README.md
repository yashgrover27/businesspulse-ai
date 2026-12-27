# BusinessPulse AI

**From raw business data to actionable business decisions.**

**Live dashboard:** https://businesspulse-yash.streamlit.app

A decision support dashboard for a multi-country retailer: why revenue changed, which products have weak margins, and what to do next.

> The data is **synthetic** (SQLBI Contoso). Findings show the method, not real market insights. No machine learning model is used; results come from SQL, statistics and rules.

## Key findings
- Revenue fell 27.8% from 2023 to 2024 (orders -17.0%, average order value -13.1%).
- Computers accounted for about half of that fall.
- Store countries: the United Kingdom (-47.1%) and United States (-44.5%) declined most by percentage.
- 6,188 "Champion" customers produced 27.8% of revenue (RFM).

## Architecture
```mermaid
flowchart LR
  A[Contoso CSV] --> B[Python cleaning and validation]
  B --> C[Parquet files]
  C --> D[PostgreSQL star schema]
  D --> E[SQL analysis]
  C --> F[Streamlit dashboard]
```

## Run locally (Python 3.13)
```bash
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.ingest
python -m src.clean
streamlit run app/streamlit_app.py
```

PostgreSQL (optional, for the SQL analysis): create a database named `businesspulse`, run `sql/01_schema.sql`, then `python -m src.load_postgres`. Queries are in `sql/02_revenue_analysis.sql`.

## Test
```bash
python -m pytest -q
```

## Deploy
On Streamlit Community Cloud, choose this repository, branch `main`, file `app/streamlit_app.py` and Python 3.13. No secrets are needed.

## Dataset
See [docs/dataset.md](docs/dataset.md) and [docs/DATA_LICENSE.txt](docs/DATA_LICENSE.txt).

## Limitations
- Synthetic data; causes of changes cannot be identified.
- Gross profit only; no operating costs or returns.
- Inactive customers are not confirmed churn.
- Anomaly detection and cohort analysis are not built yet.

---
Prepared by **Yash Grover** · [GitHub](https://github.com/yashgrover27)
