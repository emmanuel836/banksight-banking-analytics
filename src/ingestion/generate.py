"""Create linked, reproducible fictional Ugandan banking records."""
import numpy as np
import pandas as pd

BRANCHES = ["Kampala Central", "Entebbe", "Jinja", "Mbarara", "Gulu", "Mbale", "Fort Portal", "Arua", "Masaka", "Lira"]
TYPES = ["Cash Deposit", "Cash Withdrawal", "Bank Transfer", "Mobile Money Transfer", "Account Transfer", "Utility Payment", "Merchant Payment"]

def generate_data(out, customers=5000, accounts=10000, transactions=100000, seed=836):
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    cid = np.arange(1, customers + 1)
    c = pd.DataFrame({"customer_id":cid,"customer_type":rng.choice(["Individual","SME","Corporate"],customers,p=[.82,.15,.03]),
        "age":rng.integers(18,81,customers),"gender":rng.choice(["Female","Male","Prefer not to say"],customers,p=[.49,.48,.03]),
        "district":rng.choice(["Kampala","Wakiso","Jinja","Mbarara","Gulu","Mbale","Masaka","Lira","Arua","Kabarole"],customers),
        "onboard_date":pd.Timestamp("2018-01-01")+pd.to_timedelta(rng.integers(0,2800,customers),unit="D"),"synthetic_data":True})
    aid = np.arange(1, accounts + 1)
    owners = rng.choice(cid, accounts)
    if accounts >= customers: owners[:customers] = cid
    a = pd.DataFrame({"account_id":aid,"customer_id":owners,"account_type":rng.choice(["Savings","Current","Business","Fixed Deposit"],accounts,p=[.55,.25,.16,.04]),
        "currency":"UGX","opened_date":pd.Timestamp("2019-01-01")+pd.to_timedelta(rng.integers(0,2400,accounts),unit="D"),
        "account_status":rng.choice(["Active","Dormant","Closed"],accounts,p=[.88,.09,.03]),"opening_balance_ugx":rng.integers(10000,8000000,accounts),"synthetic_data":True})
    ai = rng.integers(0,accounts,transactions)
    ty = rng.choice(TYPES,transactions,p=[.17,.15,.20,.16,.10,.11,.11])
    amt = np.clip(np.exp(rng.normal(np.log(85000),1.05,transactions)),1000,12000000).round().astype("int64")
    inbound = (ty=="Cash Deposit") | ((ty=="Bank Transfer")&(rng.random(transactions)<.48)) | ((ty=="Mobile Money Transfer")&(rng.random(transactions)<.35)) | ((ty=="Account Transfer")&(rng.random(transactions)<.5))
    delta = np.where(inbound,amt,-amt)
    dt = pd.Timestamp("2025-01-01")+pd.to_timedelta(rng.integers(0,365,transactions),unit="D")+pd.to_timedelta(rng.integers(0,86400,transactions),unit="s")
    order=np.argsort(dt); ai,ty,amt,delta,dt=[x[order] for x in (ai,ty,amt,delta,dt)]
    before=np.zeros(transactions,dtype="int64"); after=np.zeros(transactions,dtype="int64"); running=a.opening_balance_ugx.to_numpy().copy()
    for i,idx in enumerate(ai):
        before[i]=running[idx]; after[i]=before[i]+delta[i]; running[idx]=after[i]
    tx=pd.DataFrame({"transaction_id":np.arange(1,transactions+1),"customer_id":owners[ai],"account_id":aid[ai],"transaction_datetime":dt,"transaction_type":ty,
        "amount_ugx":amt,"currency":"UGX","channel":rng.choice(["Branch","Mobile App","USSD","ATM","Agent","Internet Banking"],transactions,p=[.17,.27,.22,.12,.13,.09]),
        "branch":rng.choice(BRANCHES,transactions),"status":rng.choice(["Completed","Pending","Failed"],transactions,p=[.965,.02,.015]),
        "reference":[f"BS-{i:09d}" for i in range(1,transactions+1)],"balance_before_ugx":before,"balance_after_ugx":after,
        "direction":np.where(delta>=0,"Credit","Debit"),"is_controlled_anomaly":False,"synthetic_data":True})
    # Controlled amount and burst cases; test labels are never used as model features.
    picks=rng.choice(transactions,min(80,transactions),replace=False)
    tx.loc[picks[:30],"amount_ugx"]=15000000
    tx.loc[picks[:30],"balance_after_ugx"] = tx.loc[picks[:30],"balance_before_ugx"] + np.where(tx.loc[picks[:30],"direction"].eq("Credit"),15000000,-15000000)
    tx.loc[picks,"is_controlled_anomaly"]=True
    # Known defects for ETL: 10 missing channels, 5 negative amounts, 20 duplicate rows.
    if transactions>100:
        tx.loc[10:19,"channel"]=None; tx.loc[20:24,"amount_ugx"]=-tx.loc[20:24,"amount_ugx"].abs()
        tx=pd.concat([tx,tx.iloc[:20]],ignore_index=True)
    c.to_csv(out/"customers.csv",index=False); a.to_csv(out/"accounts.csv",index=False); tx.to_csv(out/"transactions.csv",index=False)
    pd.DataFrame({"branch":BRANCHES,"district":["Kampala","Wakiso","Jinja","Mbarara","Gulu","Mbale","Kabarole","Arua","Masaka","Lira"],"synthetic_data":True}).to_csv(out/"branches.csv",index=False)
    return {"customers":len(c),"accounts":len(a),"transactions_including_quality_duplicates":len(tx),"seed":seed}
