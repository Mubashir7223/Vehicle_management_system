"""
===========================================
  FILE: utils.py
  LOCATION: PythonProject2/utils.py
  PURPOSE: Small helper functions used
           everywhere in the project
===========================================
"""

from datetime import datetime


# ─────────────────────────────────────────
# DATE HELPERS
# ─────────────────────────────────────────

def today():
    """Returns today's date as a clean string.  e.g.  '2026-05-08' """
    return datetime.today().strftime("%Y-%m-%d")


def format_date(date_obj):
    """
    Converts an Oracle date object into a readable string.

    Example:
        format_date(some_oracle_date)  →  '2026-05-08'
    """
    if date_obj is None:
        return ""
    try:
        return date_obj.strftime("%Y-%m-%d")
    except Exception:
        return str(date_obj)


# ─────────────────────────────────────────
# INPUT VALIDATORS
# ─────────────────────────────────────────

def is_empty(text):
    """
    Checks if a text field is blank.

    Example:
        is_empty("")        →  True
        is_empty("Toyota")  →  False
    """
    return str(text).strip() == ""


def is_number(text):
    """
    Checks if a value is a valid number.

    Example:
        is_number("450.5")  →  True
        is_number("abc")    →  False
    """
    try:
        float(text)
        return True
    except (ValueError, TypeError):
        return False


def is_valid_year(year):
    """
    Checks if a year makes sense for a vehicle.
    Accepts years between 1980 and current year.

    Example:
        is_valid_year("2021")  →  True
        is_valid_year("1800")  →  False
    """
    current_year = datetime.today().year
    try:
        y = int(year)
        return 1980 <= y <= current_year
    except (ValueError, TypeError):
        return False


# ─────────────────────────────────────────
# NUMBER FORMATTER
# ─────────────────────────────────────────

def format_currency(amount):
    """
    Formats a number as Pakistani Rupees.

    Example:
        format_currency(6100)   →  'PKR 6,100.00'
        format_currency(None)   →  'PKR 0.00'
    """
    try:
        return f"PKR {float(amount):,.2f}"
    except (ValueError, TypeError):
        return "PKR 0.00"


# ─────────────────────────────────────────
# TABLE HELPER
# ─────────────────────────────────────────

def rows_to_list(rows):
    """
    Converts Oracle query result rows into a
    plain Python list of lists — ready to display
    in a PyQt5 table widget.

    Example:
        rows = db.fetch("SELECT * FROM vehicles")
        data = rows_to_list(rows)
        # data → [['1','Toyota','BWP-001',...], ...]
    """
    result = []
    for row in rows:
        # Convert every value to string so PyQt5 can display it
        result.append([str(val) if val is not None else "" for val in row])
    return result