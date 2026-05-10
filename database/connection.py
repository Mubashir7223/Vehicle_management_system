"""
===========================================
  FILE: database/connection.py
  PURPOSE: Handles connecting & disconnecting
           to the Oracle database
  USES: cx_Oracle library + config.py
===========================================
"""

import cx_Oracle                  # Oracle database driver
from config import get_dsn        # Our connection string from config.py


# ─────────────────────────────────────────
# MAIN CONNECTION CLASS
# ─────────────────────────────────────────

class Database:
    """
    A simple class to manage the Oracle database connection.

    How to use it anywhere in the project:
        db = Database()
        db.connect()
        results = db.fetch("SELECT * FROM vehicles")
        db.disconnect()
    """

    def __init__(self):
        # This variable holds the active connection
        # It starts as None (no connection yet)
        self.connection = None
        self.cursor     = None


    # ── CONNECT ──────────────────────────
    def connect(self):
        """
        Opens the connection to Oracle database.
        Returns True if successful, False if failed.
        """
        try:
            # Try to connect using the DSN from config.py
            self.connection = cx_Oracle.connect(get_dsn())
            self.cursor     = self.connection.cursor()
            print("✓ Database connected successfully!")
            return True

        except cx_Oracle.DatabaseError as e:
            # If connection fails, print the error
            print(f"✗ Database connection failed: {e}")
            return False


    # ── DISCONNECT ───────────────────────
    def disconnect(self):
        """
        Closes the connection safely.
        Always call this when you are done with the database.
        """
        try:
            if self.cursor:
                self.cursor.close()
            if self.connection:
                self.connection.close()
            print("✓ Database disconnected.")

        except cx_Oracle.DatabaseError as e:
            print(f"✗ Error while disconnecting: {e}")


    # ── EXECUTE (Insert / Update / Delete) ──
    def execute(self, query, params=None):
        """
        Runs a query that CHANGES data (INSERT, UPDATE, DELETE).

        Arguments:
            query  - the SQL query string
            params - a dictionary of values to insert safely
                     (prevents SQL injection)

        Example:
            db.execute(
                "INSERT INTO vehicles (model, reg_no) VALUES (:model, :reg_no)",
                {"model": "Toyota", "reg_no": "ABC-123"}
            )

        Returns True if successful, False if failed.
        """
        try:
            # Run the query with or without parameters
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)

            # Save the changes to the database
            self.connection.commit()
            return True

        except cx_Oracle.DatabaseError as e:
            # If something goes wrong, undo any partial changes
            self.connection.rollback()
            print(f"✗ Query failed: {e}")
            return False


    # ── FETCH (Select) ───────────────────
    def fetch(self, query, params=None):
        """
        Runs a query that READS data (SELECT).

        Arguments:
            query  - the SQL SELECT query
            params - optional filter values (dictionary)

        Example:
            rows = db.fetch("SELECT * FROM vehicles")
            rows = db.fetch(
                "SELECT * FROM vehicles WHERE type = :type",
                {"type": "Truck"}
            )

        Returns:
            list of rows  - if data found
            empty list [] - if no data found
            None          - if query failed
        """
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)

            # Get all matching rows
            return self.cursor.fetchall()

        except cx_Oracle.DatabaseError as e:
            print(f"✗ Fetch failed: {e}")
            return []


    # ── FETCH COLUMNS ────────────────────
    def get_columns(self):
        """
        Returns the column names of the last SELECT query.
        Useful for displaying headers in the UI table.

        Example:
            rows    = db.fetch("SELECT * FROM vehicles")
            columns = db.get_columns()
            # columns → ['VEHICLE_ID', 'MODEL', 'REG_NO', ...]
        """
        if self.cursor.description:
            return [col[0] for col in self.cursor.description]
        return []


# ─────────────────────────────────────────
# QUICK CONNECTION TEST
# ─────────────────────────────────────────
# Run this file directly to test your connection:
#   python database/connection.py

if __name__ == "__main__":
    print("=" * 45)
    print("  TESTING DATABASE CONNECTION")
    print("=" * 45)

    db = Database()

    if db.connect():
        print("\nRunning test query...")
        rows = db.fetch("SELECT 'Connection OK' AS status FROM dual")

        if rows:
            print(f"✓ Test passed! Oracle says: {rows[0][0]}")
        else:
            print("✗ Connected but query returned nothing.")

        db.disconnect()
    else:
        print("\nTip: Check your credentials in config.py")