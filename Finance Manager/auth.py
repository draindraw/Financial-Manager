# auth.py
from db import get_conn
from utils import hash_password

def register(username: str, password: str) -> bool:
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, hash_password(password))
        )
        conn.commit()
        return True
    except Exception as e:
        return False
    finally:
        conn.close()

def authenticate(username: str, password: str):
    conn = get_conn()
    cur = conn.execute("SELECT id, password_hash FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    if row["password_hash"] == hash_password(password):
        return row["id"]
    return None

def get_username(user_id: int):
    conn = get_conn()
    cur = conn.execute("SELECT username FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return row["username"] if row else None
