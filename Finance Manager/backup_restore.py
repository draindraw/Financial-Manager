# backup_restore.py
import shutil
from db import DB_PATH
from pathlib import Path

def backup(to_path: str):
    tgt = Path(to_path)
    shutil.copy(DB_PATH, tgt)
    return tgt.exists()

def restore(from_path: str):
    src = Path(from_path)
    if not src.exists():
        return False
    shutil.copy(src, DB_PATH)
    return True
