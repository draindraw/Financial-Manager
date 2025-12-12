# main.py
import sys
from db import init_db
from auth import register, authenticate, get_username
from utils import prompt_password, parse_date
import transactions, reports, budget, backup_restore
from datetime import datetime

def show_menu():
    print("\nCommands:")
    print("  register             - create new user")
    print("  login                - login")
    print("  add                  - add transaction")
    print("  list                 - list transactions")
    print("  update               - update transaction")
    print("  delete               - delete transaction")
    print("  monthly_report       - monthly summary")
    print("  yearly_report        - yearly summary")
    print("  set_budget           - set monthly budget")
    print("  check_budgets        - check budget alerts")
    print("  backup               - backup DB to path")
    print("  restore              - restore DB from path")
    print("  exit                 - quit\n")

def run():
    init_db()
    current_user = None
    current_user_id = None
    print("Welcome to Personal Finance CLI")
    while True:
        if not current_user:
            cmd = input("Type 'register', 'login' or 'exit': ").strip()
            if cmd == "register":
                username = input("Username: ").strip()
                pwd = prompt_password("Password: ")
                ok = register(username, pwd)
                print("Registered." if ok else "Registration failed (maybe username taken).")
            elif cmd == "login":
                username = input("Username: ").strip()
                pwd = prompt_password("Password: ")
                uid = authenticate(username, pwd)
                if uid:
                    current_user = username
                    current_user_id = uid
                    print(f"Welcome {username}!")
                else:
                    print("Login failed.")
            elif cmd == "exit":
                sys.exit(0)
            else:
                print("Unknown command.")
            continue

        # logged in
        inp = input(f"{current_user}> ").strip()
        if inp in ("help","?"):
            show_menu(); continue
        if inp == "exit" or inp == "logout":
            print("Logged out.")
            current_user = None
            current_user_id = None
            continue

        if inp == "add":
            ttype = input("Type (income/expense): ").strip()
            amt = float(input("Amount: "))
            cat = input("Category: ").strip()
            note = input("Note (optional): ").strip()
            date = input("Date (YYYY-MM-DD) [default today]: ").strip() or None
            txid = transactions.add_transaction(current_user_id, ttype, amt, cat, note, date)
            print(f"Added transaction id={txid}")

        elif inp == "list":
            start = input("Start date (YYYY-MM-DD) or blank: ").strip() or None
            end = input("End date (YYYY-MM-DD) or blank: ").strip() or None
            rows = transactions.list_transactions(current_user_id, start, end)
            if not rows:
                print("No transactions.")
            else:
                for r in rows:
                    print(f"{r['id']:4d} {r['date']} {r['type']:7s} {r['amount']:8.2f} {r['category']:12s} {r['note']}")

        elif inp == "update":
            txid = int(input("Transaction id: "))
            field = input("Field to update (type/amount/category/note/date): ")
            value = input("New value: ")
            if field == "amount": value = float(value)
            ok = transactions.update_transaction(txid, current_user_id, **{field: value})
            print("Updated." if ok else "Update failed")

        elif inp == "delete":
            txid = int(input("Transaction id: "))
            ok = transactions.delete_transaction(txid, current_user_id)
            print("Deleted." if ok else "Delete failed")

        elif inp == "monthly_report":
            year = int(input("Year (YYYY): "))
            month = int(input("Month (1-12): "))
            rpt = reports.monthly_report(current_user_id, year, month)
            print(f"Report for {year}-{month:02d}")
            print(f"Income: {rpt['income']:.2f}  Expense: {rpt['expense']:.2f}  Savings: {rpt['savings']:.2f}")
            print("By category (expenses):")
            for c,a in rpt["by_category"].items():
                print(f"  {c}: {a:.2f}")

        elif inp == "yearly_report":
            year = int(input("Year (YYYY): "))
            rpt = reports.yearly_report(current_user_id, year)
            print(f"Year {year} Income: {rpt['income']:.2f} Expense: {rpt['expense']:.2f} Savings: {rpt['savings']:.2f}")

        elif inp == "set_budget":
            year = int(input("Year: "))
            month = int(input("Month: "))
            cat = input("Category: ")
            amt = float(input("Amount: "))
            ok = budget.set_budget(current_user_id, year, month, cat, amt)
            print("Budget set." if ok else "Failed.")

        elif inp == "check_budgets":
            year = int(input("Year: "))
            month = int(input("Month: "))
            alerts = budget.check_budget_alerts(current_user_id, year, month)
            if not alerts:
                print("No budget alerts.")
            else:
                for a in alerts:
                    print(f"ALERT: {a['category']} spent {a['spent']:.2f} > budget {a['budget']:.2f}")

        elif inp == "backup":
            path = input("Backup file path: ")
            ok = backup_restore.backup(path)
            print("Backed up." if ok else "Backup failed.")

        elif inp == "restore":
            path = input("Restore from file path: ")
            ok = backup_restore.restore(path)
            print("Restored and database replaced." if ok else "Restore failed.")

        else:
            print("Unknown command. Type 'help' to see commands.")

if __name__ == "__main__":
    run()
