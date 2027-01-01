import argparse
import sqlite3

def main():
    parser = argparse.ArgumentParser(description="Track your expenses")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Add an expense")
    add.add_argument("amount", type=float)
    add.add_argument("category")

    sub.add_parser("list", help="List all expenses")
    sub.add_parser("summary", help="Total spending by category")
    delete = sub.add_parser("delete", help="Delete an expense by ID")
    delete.add_argument("id", type=int)
    args = parser.parse_args()

    db = sqlite3.connect("expenses.db")
    db.execute("""CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY,
        date TEXT DEFAULT (date('now', 'localtime')),
        cents INTEGER NOT NULL,
        category TEXT NOT NULL)""")

    if args.command == "add":
        with db:
            db.execute("INSERT INTO expenses (cents, category) VALUES (?, ?)",
                       (round(args.amount * 100), args.category))
        print("Added.")
    elif args.command == "summary":
        query = "SELECT category, SUM(cents) FROM expenses GROUP BY category"
        for category, cents in db.execute(query):
            print(f"{category}: ${cents / 100:.2f}")
    elif args.command == "delete":
        with db:
            cursor = db.execute("DELETE FROM expenses WHERE id = ?", (args.id,))
        if cursor.rowcount:
            print(f"Deleted expense {args.id}.")
        else:
            print(f"No expense with ID {args.id}.")
    else:
        for row_id, date, cents, category in db.execute("SELECT * FROM expenses"):
            print(f"{row_id}  {date}  ${cents / 100:.2f}  {category}")

    db.close()

if __name__ == "__main__":
    main()