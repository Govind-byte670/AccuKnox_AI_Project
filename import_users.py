"""Task 3: read users from a CSV file and insert them into SQLite."""
import argparse
import csv
import re
import sqlite3
import sys

# Deliberately simple check: something@something.something
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def import_users(csv_path, conn):
    """Import users. Return (inserted, duplicates, invalid)."""
    inserted = duplicates = invalid = 0

    # utf-8-sig also handles CSV files saved by Excel.
    with open(csv_path, newline="", encoding="utf-8-sig") as file, conn:
        reader = csv.DictReader(file)
        if not {"name", "email"} <= set(reader.fieldnames or []):
            raise ValueError("CSV must have 'name' and 'email' columns")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id    INTEGER PRIMARY KEY AUTOINCREMENT,
                name  TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE
            )
        """)

        for row in reader:
            name = (row["name"] or "").strip()
            email = (row["email"] or "").strip().lower()
            if not name or not EMAIL_PATTERN.match(email):
                print(f"Skipped invalid row at line {reader.line_num}")
                invalid += 1
                continue
            cursor = conn.execute(
                "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
                (name, email),
            )
            if cursor.rowcount:
                inserted += 1
            else:
                duplicates += 1

    return inserted, duplicates, invalid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", nargs="?", default="users.csv")
    parser.add_argument("--db", default="app.db")
    args = parser.parse_args()

    conn = sqlite3.connect(args.db)
    try:
        inserted, duplicates, invalid = import_users(args.csv_file, conn)
        print(f"Inserted: {inserted}, duplicates: {duplicates}, invalid: {invalid}")
        print("\nUsers in database:")
        for user_id, name, email in conn.execute(
            "SELECT id, name, email FROM users ORDER BY id"
        ):
            print(f"{user_id:<4} {name:<20} {email}")
    except (OSError, ValueError, csv.Error, sqlite3.Error) as error:
        sys.exit(f"Import failed: {error}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
