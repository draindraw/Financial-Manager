# reports.py
from db import get_conn
from collections import defaultdict
from datetime import datetime

def monthly_report(user_id, year, month):
    conn = get_conn()
    start = f"{year}-{month:02d}-01"
    # naive end: next month first day minus 1 day not required for this basic approach: use LIKE
    like_prefix = f"{year}-{month:02d}-%"
    cur = conn.execute("""
        SELECT type, SUM(amount) as total FROM transactions
        WHERE user_id = ? AND date LIKE ?
        GROUP BY type
    """, (user_id, like_prefix))
    rows = cur.fetchall()
    totals = {"income": 0.0,"expense": 0.0}
    for r in rows:
        totals[r["type"]] = r["total"] or 0.0
    # by category expenses
    cur = conn.execute("""
        SELECT category, SUM(amount) as total FROM transactions
        WHERE user_id = ? AND type='expense' AND date LIKE ?
        GROUP BY category
    """, (user_id, like_prefix))
    cat_rows = cur.fetchall()
    categories = {r["category"]: r["total"] for r in cat_rows}
    conn.close()
    savings = (totals["income"] or 0.0) - (totals["expense"] or 0.0)
    return {"year": year, "month": month, "income": totals["income"] or 0.0, "expense": totals["expense"] or 0.0, "savings": savings, "by_category": categories}

def yearly_report(user_id, year):
    conn = get_conn()
    like_prefix = f"{year}-%"
    cur = conn.execute("""
        SELECT type, SUM(amount) as total FROM transactions
        WHERE user_id = ? AND date LIKE ?
        GROUP BY type
    """, (user_id, like_prefix))
    rows = cur.fetchall()
    totals = {"income":0.0,"expense":0.0}
    for r in rows:
        totals[r["type"]] = r["total"] or 0.0
    conn.close()
    savings = (totals["income"] or 0.0) - (totals["expense"] or 0.0)
    return {"year": year, "income": totals["income"] or 0.0, "expense": totals["expense"] or 0.0, "savings": savings}
