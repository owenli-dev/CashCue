# CashCue

![Tests](https://github.com/owenli-dev/CashCue/actions/workflows/tests.yml/badge.svg)

A personal expense tracker with a command-line tool and a web app, built with Python, Flask and SQLite.
<img width="1919" height="1031" alt="CashCueWebsite" src="https://github.com/user-attachments/assets/2839d64e-6715-4f70-82de-5e5cd01c7a72" />

## Features
- Add, list and delete expenses
- See totals by category, with a chart on the website
- Input validation shared by both interfaces
- Password protection for online use

## Setup
```bash
git clone https://github.com/owenli-dev/CashCue.git
cd CashCue
pip install -r requirements.txt
```
On Windows, use `py -m pip` for `pip` and `py` for `python`.

## Web app
```bash
python app.py
```
Open http://127.0.0.1:5000. When hosting it online, set the `CASHCUE_PASSWORD` environment variable.

## Command line
```bash
python expenses.py add 12.50 food
python expenses.py list
python expenses.py summary
python expenses.py delete 1
```

## Tests
```bash
python -m pytest
```
