# BankSight

BankSight is a reproducible, synthetic-data banking transaction intelligence and financial risk analytics portfolio application for a fictional Ugandan commercial bank. It demonstrates generation, validation, SQLite loading, flow analysis, customer segmentation, statistical alerting, an interactive Streamlit dashboard, and exportable reports. It is not a banking product or fraud decision system.

## Business problem and objectives

Bank operations need consistent transaction reporting, branch activity comparisons, behavior summaries, and explainable review queues. BankSight provides those analytical building blocks and preserves rejected source rows for review. UGX transaction volume is a measure of modeled activity, not bank revenue, customer profitability, or creditworthiness.

## Features and stack

Python, Pandas, NumPy, SQLite, Streamlit, Plotly, SciPy/scikit-learn dependencies for extension, Jupyter, pytest, and ReportLab. The core uses deterministic synthetic data, a transactional refresh ETL, referential checks, branch summaries, RFM behavior segmentation, amount-quantile and short-interval frequency screens, CSV downloads, and a management PDF.

## Architecture

```mermaid
flowchart LR
  G[Seeded synthetic generator] --> R[data/raw CSV]
  R --> E[Validation and ETL]
  E --> Q[Rejected records and quality report]
  E --> S[(SQLite analytical store)]
  S --> A[Metrics, risk screens, RFM]
  R --> N[Jupyter EDA]
  A --> D[Six-page Streamlit dashboard]
  A --> X[CSV and PDF exports]
```

## Dataset and methodology

Default generation creates 5,000 fictional customers, 10,000 UGX accounts, 100,000 transactions plus 20 intentional duplicate rows, and 10 Uganda branch labels. Dates span 2025. Customers include type, age, gender, district, and onboarding date; accounts include type, currency, status, and opening balance. Transactions include ID, customer/account keys, timestamp, transaction type, positive amount, direction, channel, branch, status, reference, before/after balances, and synthetic provenance. The generator labels controlled cases for evaluation only. ETL removes duplicates by transaction ID, rejects unparseable timestamps, nonpositive amounts, invalid account/customer relationships, unknown customers, and missing balances. Rejected rows and reasons are preserved separately; null channels are reported but retained. Database refresh atomically replaces tables, avoiding duplicate accumulation.

The analytical net flow shown in the module is cash deposits minus cash withdrawals. This partial flow measure excludes other transfer directions and is not a profit measure. RFM uses recency since latest transaction, frequency of observed rows, and aggregate transaction amount. Labels are descriptive and not a measure of customer value to the bank.

Risk screens use a configurable sample quantile, Tukey IQR fence, amount Z-score, and rolling customer counts for short-interval frequency. Each alert includes explanation, score, and review priority. Synthetic control labels are dropped before detection. Statistical outliers are not proof of fraud; screens can generate false positives and miss behavior that resembles the baseline. No regulatory thresholds or compliance claims are made.

## Windows setup and execution

Install Python 3.11+ and Git. The commands below use this workspace's Python 3.14; if your machine has 3.11, substitute `3.11` for `3.14`:

```powershell
cd C:\Users\EMMANUEL\Desktop\CV_PROJECTS\banksight
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Generate the default synthetic CSVs and build the SQLite database:

```powershell
python -c "from pathlib import Path; from src.ingestion.generate import generate_data; from config.settings import RAW, SEED; print(generate_data(RAW, seed=SEED))"
python -c "from src.preprocessing.etl import run_etl; print(run_etl())"
```

Run EDA from notebooks with Jupyter, or launch the dashboard:

```powershell
jupyter notebook notebooks/banking_eda.ipynb
streamlit run app.py
```

Run automated checks with `python -m pytest`. The dashboard has Executive Overview, Transaction Intelligence, Risk Monitoring, Customer Intelligence, Branch Performance, and Data Quality pages, with working date and branch filters. CSV downloads appear on relevant pages and the PDF management summary is available at the bottom.

## Quality, limitations, future work

Tests cover flow calculations, explainable risk output and provenance-label exclusion, and segmentation. The generator uses synthetic distributions and simplified account balance ordering; branch assignment is sampled per transaction and is not a physical account home branch. This project has no real customer information, observed fraud outcomes, regulatory interpretation, revenue model, authentication, access control, or production deployment configuration. Future improvements could include explicit transfer counterparty legs, balance reconciliation with direction-sensitive records, benchmarked alert calibration, report pagination, role-based access, and a richer notebook with statistical comparisons.

See [docs/architecture.md](docs/architecture.md), [docs/methodology.md](docs/methodology.md), [docs/data_dictionary.md](docs/data_dictionary.md), and [docs/user_guide.md](docs/user_guide.md).

## Dashboard screenshots

The dashboard runs locally from generated data. To capture portfolio screenshots, open `http://localhost:8501` after launching Streamlit and save the views under `docs/screenshots/`.

## Appearance and accessibility

The dashboard defaults to dark mode and provides a **Use light theme** switch at the top of the sidebar. The selection is stored in Streamlit session state and the `theme_mode` URL parameter, so it survives reruns and can be restored after a refresh. Shared light/dark color tokens style controls, KPI values, Plotly charts, tables, focus rings, and status messages. Contrast ratios for primary text, muted text, buttons, and alert labels are checked by `tests/test_theme.py`; this is a practical accessibility improvement, not a claim of WCAG certification.
