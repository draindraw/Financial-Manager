# budget.py
from db import get_conn

def set_budget(user_id, year, month, category, amount):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO budgets (user_id, year, month, category, amount)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(user_id, year, month, category) DO UPDATE SET amount=excluded.amount
        """, (user_id, year, month, category, amount))
        conn.commit()
        return True
    except Exception as e:
        return False
    finally:
        conn.close()

def get_budgets(user_id, year, month):
    conn = get_conn()
    cur = conn.execute("""
        SELECT category, amount FROM budgets
        WHERE user_id = ? AND year = ? AND month = ?
    """, (user_id, year, month))
    rows = cur.fetchall()
    conn.close()
    return {r["category"]: r["amount"] for r in rows}

def check_budget_alerts(user_id, year, month):
    # get budgets and current expense per category
    budgets = get_budgets(user_id, year, month)
    conn = get_conn()
    like_prefix = f"{year}-{month:02d}-%"
    cur = conn.execute("""
        SELECT category, SUM(amount) as spent FROM transactions
        WHERE user_id = ? AND type='expense' AND date LIKE ?
        GROUP BY category
    """, (user_id, like_prefix))
    rows = cur.fetchall()
    conn.close()
    alerts = []
    for r in rows:
        cat = r["category"]
        spent = r["spent"] or 0.0
        if cat in budgets and spent > budgets[cat]:
            alerts.append({"category": cat, "spent": spent, "budget": budgets[cat]})
    return alerts
