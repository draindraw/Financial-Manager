# transactions.py
from db import get_conn
from datetime import datetime

def add_transaction(user_id, ttype, amount, category, note="", date=None):
    date = date or datetime.now().strftime("%Y-%m-%d")
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO transactions (user_id, type, amount, category, note, date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, ttype, amount, category, note, date))
    conn.commit()
    tx_id = cur.lastrowid
    conn.close()
    return tx_id

def update_transaction(tx_id, user_id, **fields):
    if not fields:
        return False
    allowed = {"type","amount","category","note","date"}
    updates = []
    values = []
    for k,v in fields.items():
        if k in allowed:
            updates.append(f"{k} = ?")
            values.append(v)
    if not updates:
        return False
    values.extend([tx_id, user_id])
    conn = get_conn()
    conn.execute(f"UPDATE transactions SET {', '.join(updates)} WHERE id = ? AND user_id = ?", values)
    conn.commit()
    conn.close()
    return True

def delete_transaction(tx_id, user_id):
    conn = get_conn()
    cur = conn.execute("DELETE FROM transactions WHERE id = ? AND user_id = ?", (tx_id, user_id))
    conn.commit()
    count = cur.rowcount
    conn.close()
    return count > 0

def list_transactions(user_id, start_date=None, end_date=None):
    q = "SELECT * FROM transactions WHERE user_id = ?"
    params = [user_id]
    if start_date:
        q += " AND date >= ?"
        params.append(start_date)
    if end_date:
        q += " AND date <= ?"
        params.append(end_date)
    q += " ORDER BY date DESC"
    conn = get_conn()
    cur = conn.execute(q, params)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]
