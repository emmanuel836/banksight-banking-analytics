import pandas as pd
import sqlite3
import json
from pathlib import Path
from src.analytics.metrics import transaction_metrics
from src.risk.detector import detect_risks
from src.segmentation.rfm import segment_customers
from src.ingestion.generate import generate_data
from src.preprocessing.etl import run_etl
from src.reporting.exports import management_pdf

def sample():
    return pd.DataFrame({"transaction_id":[1,2,3],"customer_id":[1,1,2],"account_id":[1,1,2],"transaction_datetime":pd.to_datetime(["2025-01-01 00:00","2025-01-01 00:10","2025-01-02 00:00"]),"transaction_type":["Cash Deposit","Cash Withdrawal","Bank Transfer"],"amount_ugx":[100,50,1000],"status":["Completed"]*3,"direction":["Credit","Debit","Debit"],"branch":["Kampala"]*3,"is_controlled_anomaly":[False,False,True]})
def test_financial_flows():
    m=transaction_metrics(sample()); assert m["deposits_ugx"]==100 and m["withdrawals_ugx"]==50 and m["deposit_withdrawal_net_flow_ugx"]==50 and m["net_transaction_flow_ugx"]==-950
def test_risk_flags_explain_and_drop_test_label():
    d=sample(); flags=detect_risks(d,amount_quantile=.5); assert not flags.empty and "explanation" in flags and "is_controlled_anomaly" not in flags
def test_segmentation():
    out=segment_customers(sample()); assert set(out.customer_id)=={1,2} and "segment" in out

def test_generation_and_etl_refresh(tmp_path):
    raw=tmp_path/"raw"; generated=generate_data(raw,customers=20,accounts=30,transactions=300,seed=3)
    assert generated["customers"]==20 and generated["accounts"]==30
    db=tmp_path/"test.sqlite"; result=run_etl(raw,db)
    assert result["duplicates_detected"]==20 and result["invalid_records_rejected"]==5
    con=sqlite3.connect(db)
    assert con.execute("select count(*) from transactions").fetchone()[0]==295
    assert con.execute("pragma foreign_key_list(transactions)").fetchall()
    con.close()
    run_etl(raw,db)
    con=sqlite3.connect(db); assert con.execute("select count(*) from transactions").fetchone()[0]==295; con.close()
    generated_tx=pd.read_csv(raw/"transactions.csv").drop_duplicates("transaction_id").copy()
    generated_tx["transaction_datetime"]=pd.to_datetime(generated_tx.transaction_datetime)
    generated_tx=generated_tx[generated_tx.amount_ugx>0]
    expected=set(generated_tx.loc[generated_tx.is_controlled_anomaly,"transaction_id"])
    flagged=detect_risks(generated_tx,amount_quantile=.95)
    assert len(expected & set(flagged.transaction_id))>=20
    assert "is_controlled_anomaly" not in flagged.columns

def test_management_pdf_bytes():
    payload=management_pdf(sample(),pd.DataFrame(),{"invalid_records_rejected":2,"duplicates_detected":1},"2025")
    assert payload.startswith(b"%PDF") and len(payload)>500
