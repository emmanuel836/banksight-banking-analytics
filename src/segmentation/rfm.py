import pandas as pd

def segment_customers(tx, as_of=None, customer_ids=None):
    d=tx.copy(); d["transaction_datetime"]=pd.to_datetime(d.transaction_datetime)
    if d.empty:
        ids=pd.Series(customer_ids if customer_ids is not None else [],name="customer_id").drop_duplicates()
        return pd.DataFrame({"customer_id":ids,"recency_days":999999,"frequency":0,"monetary_ugx":0,"segment":"Dormant"})
    as_of=pd.Timestamp(as_of) if as_of is not None else d.transaction_datetime.max()+pd.Timedelta(days=1)
    r=d.groupby("customer_id").agg(recency_days=("transaction_datetime",lambda x:(as_of-x.max()).days),frequency=("transaction_id","count"),monetary_ugx=("amount_ugx","sum")).reset_index()
    if customer_ids is not None:
        r=pd.DataFrame({"customer_id":pd.Series(customer_ids).drop_duplicates()}).merge(r,on="customer_id",how="left")
        r["frequency"]=r.frequency.fillna(0).astype(int); r["monetary_ugx"]=r.monetary_ugx.fillna(0)
        r["recency_days"]=r.recency_days.fillna((as_of-d.transaction_datetime.min()).days+1)
    r["segment"]="Low activity"
    r.loc[r.recency_days>90,"segment"]="Dormant"
    r.loc[(r.recency_days<=90)&(r.frequency>=r.frequency.quantile(.7)),"segment"]="Highly active"
    r.loc[(r.recency_days<=90)&(r.frequency>=r.frequency.quantile(.3))&(r.segment=="Low activity"),"segment"]="Regular"
    hi=r.monetary_ugx>=r.monetary_ugx.quantile(.9); r.loc[hi,"segment"]="High transaction value"
    return r
