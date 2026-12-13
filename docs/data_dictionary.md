# Data dictionary

| File | Main fields |
|---|---|
| customers.csv | customer_id, customer_type, age, gender, district, onboard_date, synthetic_data |
| accounts.csv | account_id, customer_id, account_type, currency, opened_date, account_status, opening_balance_ugx |
| transactions.csv | transaction_id, customer_id, account_id, transaction_datetime, transaction_type, amount_ugx, currency, channel, branch, status, reference, balance_before_ugx, balance_after_ugx, direction |
| branches.csv | branch, district, synthetic_data |

The default generated data has synthetic provenance and no real customer records. `is_controlled_anomaly` is a generation/evaluation label; detection removes it before computing alerts. ETL rejected rows include `rejection_reason`.
