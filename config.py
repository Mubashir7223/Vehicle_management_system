"""
===========================================
  FILE: config.py
  PURPOSE: Database credentials + App settings
  EDIT THIS FILE with your Oracle details!
===========================================
"""

import cx_Oracle

# ─────────────────────────────────────────
# ORACLE INSTANT CLIENT FIX
# Points cx_Oracle to the 64-bit Oracle client
# Download from: https://www.oracle.com/database/technologies/instant-client/winx64-64-downloads.html
# Extract to C:\oracle\instantclient
# ─────────────────────────────────────────
cx_Oracle.init_oracle_client(lib_dir=r"C:\instantclient_21_8")


# ─────────────────────────────────────────
# YOUR ORACLE DATABASE CREDENTIALS
# ─────────────────────────────────────────

DB_USERNAME    = "hr"
DB_PASSWORD    = "12345678"
DB_HOST        = "localhost"
DB_PORT        = "1521"
DB_SERVICE     = "xe"


# ─────────────────────────────────────────
# APP SETTINGS
# ─────────────────────────────────────────

APP_TITLE      = "Smart Fleet Hub"
WINDOW_W       = 1200
WINDOW_H       = 750


# ─────────────────────────────────────────
# HELPER: builds the connection string
# ─────────────────────────────────────────

def get_dsn():
    """
    Returns the full Oracle DSN (Data Source Name).
    Example output: "hr/12345678@localhost:1521/xe"
    """
    return f"{DB_USERNAME}/{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_SERVICE}"