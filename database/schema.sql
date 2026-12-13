-- Canonical SQLite keys and indexes. ETL builds these tables with runtime data.
PRAGMA foreign_keys = ON;
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, customer_type TEXT NOT NULL);
CREATE TABLE accounts (account_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(customer_id), account_type TEXT NOT NULL);
CREATE TABLE transactions (transaction_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(customer_id), account_id INTEGER NOT NULL REFERENCES accounts(account_id), transaction_datetime TEXT NOT NULL, amount_ugx INTEGER NOT NULL CHECK(amount_ugx > 0), currency TEXT, transaction_type TEXT, channel TEXT, branch TEXT, status TEXT, reference TEXT, balance_before_ugx INTEGER, balance_after_ugx INTEGER, direction TEXT, is_controlled_anomaly INTEGER, synthetic_data INTEGER);
CREATE INDEX idx_tx_date ON transactions(transaction_datetime);
CREATE INDEX idx_tx_customer ON transactions(customer_id);
CREATE INDEX idx_tx_branch ON transactions(branch);
