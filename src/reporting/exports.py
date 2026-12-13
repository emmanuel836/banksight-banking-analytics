from io import BytesIO
from reportlab.pdfgen import canvas
from src.analytics.metrics import transaction_metrics, branch_performance
def management_pdf(tx, risks, quality, period):
    m=transaction_metrics(tx); b=branch_performance(tx); stream=BytesIO(); pdf=canvas.Canvas(stream)
    y=750; pdf.setFont("Helvetica-Bold",16); pdf.drawString(45,y,"BankSight Management Summary | Synthetic Activity"); y-=35; pdf.setFont("Helvetica",10)
    lines=[f"Reporting period: {period}","Fictional UGX activity; transaction flows are not revenue or profit.",f"Completed transactions: {m['transactions']:,}",f"Transaction value: UGX {m['transaction_value_ugx']:,.0f}",f"Cash deposits: UGX {m['deposits_ugx']:,.0f}",f"Cash withdrawals: UGX {m['withdrawals_ugx']:,.0f}",f"Active transacting customers: {m['active_customers']:,}",f"Analytical flags: {len(risks):,}; review candidates, not confirmed fraud.","Top branch by value: "+(str(b.iloc[0].branch) if len(b) else "N/A"),f"Rejected invalid rows: {quality.get('invalid_records_rejected',0)}; duplicate rows: {quality.get('duplicates_detected',0)}.","Recommendation: review alerts with account context and tune thresholds using reviewed cases.","Limitations: synthetic, modeled data; no verified fraud outcomes or profit data."]
    for line in lines: pdf.drawString(45,y,line[:110]); y-=22
    pdf.save(); stream.seek(0); return stream.getvalue()
