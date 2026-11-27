"""Task 1: fetch books from a REST API, store them in SQLite, display them."""
import argparse
import sqlite3
import sys

import requests

API_URL = "https://openlibrary.org/search.json"
DB_FILE = "app.db"


def fetch_books(url, query, limit):
    """Return a list of (title, author, year) tuples from the API."""
    response = requests.get(
        url,
        params={"q": query, "limit": limit,
                "fields": "title,author_name,first_publish_year"},
        headers={"User-Agent": "book-assignment/1.0"},
        timeout=30,
    )
    response.raise_for_status()

    books = []
    for item in response.json().get("docs", []):
        title = item.get("title")
        if not title:
            continue
        author = ", ".join(item.get("author_name") or []) or "Unknown"
        books.append((title, author, item.get("first_publish_year")))
    return books


def save_books(conn, books):
    """Insert books, skipping duplicates. Return the number of new rows."""
    with conn:  # commits on success, rolls back on error
        conn.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id     INTEGER PRIMARY KEY AUTOINCREMENT,
                title  TEXT NOT NULL,
                author TEXT NOT NULL,
                publication_year INTEGER,
                UNIQUE (title, author)
            )
        """)
        before = conn.total_changes
        # "?" placeholders prevent SQL injection.
        conn.executemany(
            "INSERT OR IGNORE INTO books (title, author, publication_year) "
            "VALUES (?, ?, ?)",
            books,
        )
        return conn.total_changes - before


def show_books(conn):
    rows = conn.execute(
        "SELECT title, author, publication_year FROM books ORDER BY title"
    ).fetchall()
    print(f"{'TITLE':<50} {'AUTHOR':<30} YEAR")
    print("-" * 86)
    for title, author, year in rows:
        print(f"{title[:50]:<50} {author[:30]:<30} {year or 'N/A'}")
    print(f"\nTotal books stored: {len(rows)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", default="python programming")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--url", default=API_URL)
    parser.add_argument("--db", default=DB_FILE)
    args = parser.parse_args()

    try:
        books = fetch_books(args.url, args.query, args.limit)
    except (requests.RequestException, ValueError) as error:
        sys.exit(f"Could not fetch books: {error}")

    conn = sqlite3.connect(args.db)
    try:
        print(f"Fetched {len(books)} books, added {save_books(conn, books)} new.\n")
        show_books(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
