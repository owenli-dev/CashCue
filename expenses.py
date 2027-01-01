import argparse
import sqlite3
import math

def parse_amount(text):
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a number")
    if not math.isfinite(value) or round(value * 100) <= 0:
        raise argparse.ArgumentTypeError("amount must be at least 0.01")
    return value

def parse_category(text):
    category = text.strip().lower()
    if not category:
        raise argparse.ArgumentTypeError("category cannot be blank")
    return category

def main():
    parser = argparse.ArgumentParser(description="Track your expenses")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Add an expense")
    add.add_argument("amount", type=parse_amount)
    add.add_argument("category", type=parse_category)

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