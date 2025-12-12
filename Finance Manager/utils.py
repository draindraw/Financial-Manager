# utils.py
import hashlib
import getpass
from datetime import datetime

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def prompt_password(prompt="Password: "):
    return getpass.getpass(prompt)

def parse_date(s: str):
    # Accept 'YYYY-MM-DD' or 'YYYY-MM' or 'YYYY-MM-DD HH:MM'
    formats = ("%Y-%m-%d", "%Y-%m", "%Y-%m-%d %H:%M")
    for f in formats:
        try:
            return datetime.strptime(s, f)
        except ValueError:
            continue
    raise ValueError("Date not in supported format. Use YYYY-MM-DD or YYYY-MM")
