"""CSV extraction, validation, rejection capture, and transactional SQLite refresh."""
import json, logging, sqlite3
import pandas as pd
from config.settings import RAW, PROCESSED, DB_PATH
logging.basicConfig(level=logging.INFO)
LOG=logging.getLogger("banksight.etl")

def run_etl(raw_dir=RAW, db_path=DB_PATH):
    expected={"customers":{"customer_id","customer_type"},"accounts":{"account_id","customer_id","account_type"},"transactions":{"transaction_id","customer_id","account_id","transaction_datetime","amount_ugx","balance_before_ugx","balance_after_ugx","direction","reference"}}
    frames={}
    for table,cols in expected.items():
        path=raw_dir/f"{table}.csv"
        if not path.exists(): raise FileNotFoundError(f"Required input missing: {path}")
        df=pd.read_csv(path); missing=cols-set(df.columns)
        if missing: raise ValueError(f"{table} missing columns: {sorted(missing)}")
        frames[table]=df
    c,a,tx=(frames[k] for k in ("customers","accounts","transactions")); received=len(tx)
    tx.columns=tx.columns.str.strip().str.lower(); null_count=int(tx.isna().sum().sum())
    duplicates=tx.duplicated(subset=["transaction_id"],keep="first")
    duplicate_rows=tx.loc[duplicates].copy(); duplicate_rows["rejection_reason"]="duplicate_transaction_id;"
    tx=tx.loc[~duplicates].copy().reset_index(drop=True)
    duplicate_references=tx.reference.astype("string").duplicated(keep="first")
    tx["transaction_datetime"]=pd.to_datetime(tx.transaction_datetime,errors="coerce")
    tx["amount_ugx"]=pd.to_numeric(tx.amount_ugx,errors="coerce")
    tx["rejection_reason"]=""
    checks=[(tx.transaction_datetime.isna(),"invalid_timestamp"),(tx.amount_ugx.isna()|tx.amount_ugx.le(0),"nonpositive_or_invalid_amount"),
        (tx.customer_id.ne(tx.account_id.map(a.set_index("account_id").customer_id)),"account_customer_mismatch"),
        (~tx.customer_id.isin(c.customer_id),"unknown_customer"),
        (pd.to_numeric(tx.balance_before_ugx,errors="coerce").isna()|pd.to_numeric(tx.balance_after_ugx,errors="coerce").isna(),"invalid_balance"),
        (tx.reference.isna()|tx.reference.astype("string").str.strip().eq(""),"invalid_reference"),
        (duplicate_references,"duplicate_transaction_reference"),
        (pd.to_numeric(tx.balance_after_ugx,errors="coerce").ne(pd.to_numeric(tx.balance_before_ugx,errors="coerce")+pd.to_numeric(tx.amount_ugx,errors="coerce").where(tx.direction.eq("Credit"),-pd.to_numeric(tx.amount_ugx,errors="coerce"))),"balance_math_mismatch")]
    for mask,reason in checks: tx.loc[mask,"rejection_reason"]+=reason+";"
    invalid_rejected=tx[tx.rejection_reason.ne("")].copy()
    rejected=pd.concat([invalid_rejected,duplicate_rows],ignore_index=True,sort=False)
    clean=tx[tx.rejection_reason.eq("")].drop(columns="rejection_reason").copy()
    PROCESSED.mkdir(parents=True,exist_ok=True); db_path.parent.mkdir(parents=True,exist_ok=True)
    rejected.to_csv(PROCESSED/"rejected_transactions.csv",index=False)
    report={"synthetic_data":True,"transactions_received":received,"duplicates_detected":int(duplicates.sum()),"missing_cells_before_cleaning":null_count,
        "invalid_records_rejected":len(invalid_rejected),"duplicate_records_quarantined":int(duplicates.sum()),"transactions_loaded":len(clean),"quality_issues_resolved":int(duplicates.sum())+len(invalid_rejected),"generated_at_utc":pd.Timestamp.now(tz="UTC").isoformat()}
    # Replace atomically: build fresh constrained tables in a temp database, then swap.
    temp=db_path.with_suffix(".tmp.sqlite")
    if temp.exists(): temp.unlink()
    with sqlite3.connect(temp) as con:
        con.execute("PRAGMA foreign_keys=ON")
        con.executescript("""CREATE TABLE customers(customer_id INTEGER PRIMARY KEY, customer_type TEXT NOT NULL);
        CREATE TABLE accounts(account_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(customer_id), account_type TEXT NOT NULL);
        CREATE TABLE transactions(transaction_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(customer_id), account_id INTEGER NOT NULL REFERENCES accounts(account_id), transaction_datetime TEXT NOT NULL, amount_ugx INTEGER NOT NULL CHECK(amount_ugx>0), currency TEXT, transaction_type TEXT, channel TEXT, branch TEXT, status TEXT, reference TEXT, balance_before_ugx INTEGER, balance_after_ugx INTEGER, direction TEXT, is_controlled_anomaly INTEGER, synthetic_data INTEGER);""")
        c[["customer_id","customer_type"]].to_sql("customers",con,index=False,if_exists="append")
        a[["account_id","customer_id","account_type"]].to_sql("accounts",con,index=False,if_exists="append")
        clean.to_sql("transactions",con,index=False,if_exists="append")
        con.execute("CREATE INDEX idx_tx_date ON transactions(transaction_datetime)"); con.execute("CREATE INDEX idx_tx_customer ON transactions(customer_id)"); con.execute("CREATE INDEX idx_tx_branch ON transactions(branch)")
        con.execute("CREATE TABLE etl_runs(run_id INTEGER PRIMARY KEY, generated_at_utc TEXT, report_json TEXT)")
        con.execute("INSERT INTO etl_runs(generated_at_utc,report_json) VALUES (?,?)",(report["generated_at_utc"],json.dumps(report)))
    con.close()
    temp.replace(db_path)
    for name,df in (("customers",c),("accounts",a),("transactions",clean)): df.to_csv(PROCESSED/f"{name}.csv",index=False)
    (PROCESSED/"data_quality_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    LOG.info("Loaded %d records, rejected %d",len(clean),len(rejected)); return report
