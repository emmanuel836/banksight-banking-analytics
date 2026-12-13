# Architecture

The `src` package contains generation, ETL, analytics, risk, segmentation, and reporting logic. The Streamlit `app.py` composes these functions and renders six navigable views. CSV is the reproducible interchange format; SQLite is rebuilt from validated data on ETL runs. Rejected transactions and the JSON quality summary are preserved beside processed CSVs. Generated runtime files are ignored by Git.
