from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import streamlit as st
from src.risk.detector import detect_risks
from src.segmentation.rfm import segment_customers
from src.analytics.metrics import transaction_metrics, branch_performance
from src.reporting.exports import management_pdf
from src.visualization.theme import style_dataframe, style_plotly, theme_css
ROOT=Path(__file__).parent; DATA=ROOT/"data/processed"
st.set_page_config(page_title="BankSight",page_icon=":material/account_balance:",layout="wide")
light_mode=st.sidebar.toggle("Use light theme",key="theme_mode",bind="query-params",persist_state="session")
theme_mode="light" if light_mode else "dark"
st.sidebar.caption(f"Current appearance: {theme_mode.title()}")
st.html(theme_css(theme_mode))
st.title("BankSight",icon=":material/account_balance:")
st.caption("Banking Transaction Intelligence & Financial Risk Analytics | Fictional UGX data")
def render_chart(fig,alt,container=None):
    target=container or st
    target.plotly_chart(style_plotly(fig,theme_mode),width="stretch",alt=alt)

if not (DATA/"transactions.csv").exists(): st.error("Processed data missing. See README instructions."); st.stop()
tx=pd.read_csv(DATA/"transactions.csv",parse_dates=["transaction_datetime"])
customers=pd.read_csv(DATA/"customers.csv")
qpath=DATA/"data_quality_report.json"; quality=json.loads(qpath.read_text()) if qpath.exists() else {}
with st.sidebar:
    st.header("Explore")
    page=st.radio("Page",["Executive Overview","Transaction Intelligence","Risk Monitoring","Customer Intelligence","Branch Performance","Data Quality"],key="dashboard_page")
    dates=st.date_input("Date range",(tx.transaction_datetime.min().date(),tx.transaction_datetime.max().date()))
    branches=["All branches"]+sorted(tx.branch.dropna().unique()); branch=st.selectbox("Branch",branches)
start,end=dates if isinstance(dates,tuple) and len(dates)==2 else (tx.transaction_datetime.min().date(),tx.transaction_datetime.max().date())
d=tx[(tx.transaction_datetime.dt.date>=start)&(tx.transaction_datetime.dt.date<=end)]
if branch!="All branches": d=d[d.branch.eq(branch)]
complete=d[d.status.eq("Completed")]; risks=detect_risks(d)
if page=="Executive Overview":
    m=transaction_metrics(d); cols=st.columns(6)
    for col,label,val in zip(cols,["Transactions","Transaction value","Cash deposits","Cash withdrawals","Active customers","Flagged transactions"],[f"{m['transactions']:,}",f"UGX {m['transaction_value_ugx']:,.0f}",f"UGX {m['deposits_ugx']:,.0f}",f"UGX {m['withdrawals_ugx']:,.0f}",f"{m['active_customers']:,}",f"{risks.transaction_id.nunique():,}"]): col.metric(label,val)
    trend=complete.assign(day=complete.transaction_datetime.dt.date).groupby("day").size().rename("Transactions").reset_index()
    render_chart(px.line(trend,x="day",y="Transactions",title="Daily transaction activity"),"Daily completed transaction activity over the selected period")
    render_chart(px.bar(branch_performance(complete),x="branch",y="transaction_value_ugx",title="Branch transaction value (not revenue)"),"Recorded transaction value by branch; values are not profit")
elif page=="Transaction Intelligence":
    st.subheader("Transaction mix and trends"); c1,c2=st.columns(2)
    render_chart(px.pie(d,names="transaction_type",values="amount_ugx",title="Value by transaction type"),"Transaction value share by transaction type",c1)
    render_chart(px.histogram(d,x="amount_ugx",color="channel",title="Amount distribution by channel"),"Transaction amount distribution grouped by channel",c2)
    monthly=d.assign(month=d.transaction_datetime.dt.to_period("M").astype(str)).groupby("month").size().reset_index(name="count")
    render_chart(px.bar(monthly,x="month",y="count",title="Monthly transaction count"),"Monthly transaction count for the selected branch and date range")
    st.download_button("Export filtered transactions CSV",d.to_csv(index=False),"filtered_transactions.csv","text/csv",width="stretch")
elif page=="Risk Monitoring":
    st.subheader("Analytical review candidates"); st.caption("Statistical flags support investigation; they do not establish fraud or regulatory status.")
    st.metric("Flagged transactions",risks.transaction_id.nunique())
    if len(risks):
        c1,c2=st.columns(2)
        render_chart(px.histogram(risks,x="risk_indicator",title="Review indicator categories"),"Counts of analytical review flags by written risk indicator",c1)
        risk_trend=risks.assign(day=pd.to_datetime(risks.transaction_datetime).dt.date).groupby("day").size().rename("flags").reset_index()
        render_chart(px.line(risk_trend,x="day",y="flags",title="Daily analytical flags"),"Daily counts of analytical risk indicators",c2)
    st.dataframe(style_dataframe(risks,theme_mode),width="stretch",alt="Transactions flagged for review with indicator, explanation, score, and priority")
    st.download_button("Export flagged transactions CSV",risks.to_csv(index=False),"flagged_transactions.csv","text/csv",width="stretch")
elif page=="Customer Intelligence":
    seg=segment_customers(d,customer_ids=customers.customer_id); c1,c2=st.columns(2)
    render_chart(px.histogram(seg,x="segment",title="Behavioral RFM segments"),"Customer counts by activity-based RFM segment",c1)
    render_chart(px.scatter(seg,x="frequency",y="monetary_ugx",color="segment",title="Customer frequency and transaction value"),"Customer transaction frequency versus transaction value by descriptive segment",c2)
    st.dataframe(style_dataframe(seg,theme_mode),width="stretch",alt="Customer recency, transaction frequency, transaction value, and assigned RFM segment")
    st.download_button("Export customer segmentation CSV",seg.to_csv(index=False),"customer_segments.csv","text/csv",width="stretch")
elif page=="Branch Performance":
    perf=branch_performance(d); st.dataframe(style_dataframe(perf,theme_mode),width="stretch",alt="Branch transaction counts, values, deposits, and withdrawals")
    render_chart(px.bar(perf,x="branch",y="transaction_count",title="Branch transaction volume"),"Transaction counts ranked by branch")
    render_chart(px.bar(perf,x="branch",y=["cash_deposits_ugx","cash_withdrawals_ugx"],barmode="group",title="Cash deposits and withdrawals by branch"),"Cash deposits and withdrawals compared across branches")
    branch_month=d.assign(month=d.transaction_datetime.dt.to_period("M").astype(str)).groupby(["month","branch"]).size().rename("transactions").reset_index()
    render_chart(px.line(branch_month,x="month",y="transactions",color="branch",title="Monthly branch activity"),"Monthly transaction counts for each branch")
    st.download_button("Export branch report CSV",perf.to_csv(index=False),"branch_performance.csv","text/csv",width="stretch")
elif page=="Data Quality":
    st.subheader("ETL quality summary"); st.json(quality)
    st.download_button("Export data-quality report CSV",pd.DataFrame([quality]).to_csv(index=False),"data_quality_report.csv","text/csv",width="stretch")
    rej=DATA/"rejected_transactions.csv"
    if rej.exists(): st.dataframe(style_dataframe(pd.read_csv(rej).head(500),theme_mode),width="stretch",alt="Rejected transaction records and their ETL rejection reasons")
st.divider()
st.download_button("Download management summary PDF",management_pdf(d,risks,quality,f"{start} to {end}"),"banksight_management_summary.pdf","application/pdf",width="stretch")
