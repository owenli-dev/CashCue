# CashCue

A command-line personal finance tracker for recording and reviewing expenses, built with Python and SQLite.

## Features
- Add an expense with an amount and category
- List all saved expenses with their dates
- Summarizes spending by category
- Deletes expenses that are added by the user, with error handling for items with ids which don't exist.

## Requirements
Python 3. No extra packages needed.

## Usage
```bash
git clone https://github.com/owenli-dev/CashCue.git
cd CashCue
python3 expenses.py add 12.50 food
python3 expenses.py list
```

## Roadmap
- [ ] Add tests