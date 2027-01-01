import argparse
import subprocess
import sys
from pathlib import Path

import pytest

from expenses import parse_amount, parse_category

SCRIPT = Path(__file__).parent / "expenses.py"

def run(folder, *args):
    # Running in a temporary folder keeps your real expenses.db safe
    result = subprocess.run([sys.executable, SCRIPT, *args], cwd=folder,
                            capture_output=True, text=True, check=True)
    return result.stdout

def test_valid_amount():
    assert parse_amount("12.50") == 12.5

@pytest.mark.parametrize("bad", ["abc", "-5", "0", "nan", "inf"])
def test_invalid_amount(bad):
    with pytest.raises(argparse.ArgumentTypeError):
        parse_amount(bad)

def test_category_is_cleaned():
    assert parse_category("  FOOD ") == "food"

def test_blank_category():
    with pytest.raises(argparse.ArgumentTypeError):
        parse_category("   ")

def test_add_and_summary(tmp_path):
    run(tmp_path, "add", "12.50", "food")
    run(tmp_path, "add", "7.50", "Food")
    assert "food: $20.00" in run(tmp_path, "summary")

def test_delete(tmp_path):
    run(tmp_path, "add", "5", "transport")
    assert "Deleted" in run(tmp_path, "delete", "1")
    assert "transport" not in run(tmp_path, "list")