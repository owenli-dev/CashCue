import argparse
import sqlite3
import os
from urllib.parse import urlsplit

from pathlib import Path

from flask import Flask, redirect, render_template, request, url_for

from expenses import parse_amount, parse_category

app = Flask(__name__)
@app.before_request
def protect():
    # block forms submitted from other websites
    origin = request.headers.get("Origin")
    if request.method == "POST" and origin and urlsplit(origin).netloc != request.host:
        return "Forbidden", 403
    password = os.environ.get("CASHCUE_PASSWORD")
    if not password:
        if request.host.split(":")[0] in ("127.0.0.1", "localhost"):
            return None
        return "Password not set", 503
    auth = request.authorization
    if not auth or auth.password != password:
        return "Login required", 401, {"WWW-Authenticate": 'Basic realm="CashCue"'}
DB_PATH = Path(__file__).parent / "expenses.db"

# category: (label, icon, colour)
STYLES = {
    "food": ("Food and drink", "food", "#c2850c"),
    "education": ("Education", "cap", "#4b2a7b"),
    "entertainment": ("Entertainment", "music", "#e4572e"),
    "travel": ("Travel", "plane", "#0f766e"),
    "transport": ("Transport", "bus", "#2563a8"),
}


def style(category):
    return STYLES.get(category, (category.title(), "tag", "#64748b"))


def query(sql, params=()):
    db = sqlite3.connect(DB_PATH)
    db.execute("""CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY,
        date TEXT DEFAULT (date('now', 'localtime')),
        cents INTEGER NOT NULL,
        category TEXT NOT NULL)""")
    with db:
        rows = db.execute(sql, params).fetchall()
    db.close()
    return rows


@app.template_filter("money")
def money(cents):
    return f"${cents / 100:,.2f}"


def page(view, **extra):
    totals = query("SELECT category, SUM(cents) FROM expenses "
                   "GROUP BY category ORDER BY SUM(cents) DESC")
    total = sum(cents for _, cents in totals)
    categories, stops, start = [], [], 0
    for name, cents in totals:
        label, icon, colour = style(name)
        end = start + cents / total * 100
        categories.append((label, icon, colour, cents))
        # the last 0.8% of each slice is a white gap
        gap = max(start, end - 0.8)
        stops.append(f"{colour} {start}% {gap}%, #fff {gap}% {end}%")
        start = end
    expenses = [(row_id, date, cents, *style(name)) for row_id, date, cents, name
                in query("SELECT * FROM expenses ORDER BY date DESC, id DESC")]
    return render_template(
        "index.html", view=view, total=total, categories=categories,
        donut=", ".join(stops) or "#e5e7eb 0 100%", expenses=expenses,
        styles=STYLES, **extra)


@app.get("/")
def home():
    return page("home")


@app.get("/spending")
def spending():
    return page("spending", show_all="all" in request.args)


@app.get("/history")
def history():
    return page("history")


@app.route("/add", methods=["GET", "POST"])
def add():
    error = None
    if request.method == "POST":
        try:
            amount = parse_amount(request.form.get("amount", ""))
            category = parse_category(request.form.get("category", ""))
        except argparse.ArgumentTypeError as e:
            error = str(e)
        else:
            query("INSERT INTO expenses (cents, category) VALUES (?, ?)",
                  (round(amount * 100), category))
            return redirect(url_for("spending"))
    return page("add", error=error, form=request.form)


@app.post("/delete/<int:expense_id>")
def delete(expense_id):
    query("DELETE FROM expenses WHERE id = ?", (expense_id,))
    return redirect(url_for("history"))


if __name__ == "__main__":
    app.run()
