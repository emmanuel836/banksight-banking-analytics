import pandas as pd

def transaction_metrics(tx):
    completed=tx[tx.status.eq("Completed")] if "status" in tx else tx
    deposits=completed.loc[completed.transaction_type.eq("Cash Deposit"),"amount_ugx"].sum()
    withdrawals=completed.loc[completed.transaction_type.eq("Cash Withdrawal"),"amount_ugx"].sum()
    signed=completed.amount_ugx.where(completed.direction.eq("Credit"),-completed.amount_ugx).sum() if "direction" in completed else 0
    return {"transactions":int(len(completed)),"transaction_value_ugx":float(completed.amount_ugx.sum()),"average_amount_ugx":float(completed.amount_ugx.mean()) if len(completed) else 0,
        "deposits_ugx":float(deposits),"withdrawals_ugx":float(withdrawals),"deposit_withdrawal_net_flow_ugx":float(deposits-withdrawals),
        "net_transaction_flow_ugx":float(signed),
        "active_customers":int(completed.customer_id.nunique())}

def branch_performance(tx):
    out=tx.groupby("branch",dropna=False).agg(transaction_count=("transaction_id","count"),transaction_value_ugx=("amount_ugx","sum")).reset_index()
    flows=tx.pivot_table(index="branch",columns="transaction_type",values="amount_ugx",aggfunc="sum",fill_value=0)
    out["cash_deposits_ugx"]=out.branch.map(flows.get("Cash Deposit",pd.Series(dtype=float))).fillna(0)
    out["cash_withdrawals_ugx"]=out.branch.map(flows.get("Cash Withdrawal",pd.Series(dtype=float))).fillna(0)
    return out.sort_values("transaction_value_ugx",ascending=False).reset_index(drop=True)
