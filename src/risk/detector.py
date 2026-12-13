"""Explainable statistical alerts. Alerts indicate review candidates, not fraud."""
import numpy as np
import pandas as pd

def detect_risks(tx, amount_quantile=.995, frequency_window="1h", frequency_limit=5, iqr_multiplier=1.5, zscore_limit=3.0):
    d=tx.copy().sort_values("transaction_datetime")
    # Explicitly remove controlled labels before evaluating any detector.
    d=d.drop(columns=["is_controlled_anomaly"],errors="ignore")
    threshold=float(d.amount_ugx.quantile(amount_quantile)) if len(d) else 0
    flags=[]
    def add(mask, label, explanation, score):
        sub=d.loc[mask].copy()
        if sub.empty: return
        sub["risk_indicator"]=label; sub["explanation"]=explanation; sub["risk_score"]=score
        sub["review_priority"]=np.where(score>=.9,"High",np.where(score>=.7,"Medium","Low")); flags.append(sub)
    add(d.amount_ugx.ge(threshold),"Large transaction",f"Amount meets or exceeds dataset {amount_quantile:.3%} quantile ({threshold:,.0f} UGX); configurable statistical screen, not a regulatory limit.",.85)
    q1,q3=d.amount_ugx.quantile([.25,.75]); iqr=q3-q1; upper=q3+iqr_multiplier*iqr
    add(d.amount_ugx.gt(upper),"IQR amount outlier",f"Amount exceeds Q3 + {iqr_multiplier:g} × IQR ({upper:,.0f} UGX); configurable sample outlier screen.",.78)
    sd=d.amount_ugx.std(ddof=0); mean=d.amount_ugx.mean()
    if sd and np.isfinite(sd):
        z=(d.amount_ugx-mean)/sd
        add(z.abs().gt(zscore_limit),"Z-score amount outlier",f"Absolute amount Z-score exceeds {zscore_limit:g} using this dataset's mean and standard deviation.",.72)
    # Repeated activity: transactions grouped by customer and rolling time bin.
    count=d.set_index("transaction_datetime").groupby("customer_id").amount_ugx.rolling(frequency_window).count().reset_index(name="window_count")
    frequent=count[count.window_count>=frequency_limit]
    if len(frequent):
        ids=set(d.merge(frequent[["customer_id","transaction_datetime"]],on=["customer_id","transaction_datetime"]).transaction_id)
        add(d.transaction_id.isin(ids),"Short-interval frequency",f"At least {frequency_limit} customer transactions within {frequency_window}.",.75)
    if not flags: return pd.DataFrame(columns=list(d.columns)+["risk_indicator","explanation","risk_score","review_priority"])
    out=pd.concat(flags).drop_duplicates(subset=["transaction_id","risk_indicator"])
    return out.sort_values(["risk_score","transaction_datetime"],ascending=[False,False])
