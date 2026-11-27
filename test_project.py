"""Offline tests. Run: python -m unittest -v"""
import sqlite3
import unittest
from unittest.mock import patch

import books
import import_users
import scores


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.addCleanup(self.conn.close)

    def test_fetch_books_handles_missing_fields(self):
        with patch("books.requests.get") as get:
            get.return_value.json.return_value = {"docs": [
                {"title": "A", "author_name": ["X", "Y"],
                 "first_publish_year": 2000},
                {"title": "B"},
                {},
            ]}
            result = books.fetch_books("http://test", "q", 3)
        self.assertEqual(result, [("A", "X, Y", 2000), ("B", "Unknown", None)])

    def test_books_are_not_duplicated(self):
        data = [("A", "X", 2000)]
        self.assertEqual(books.save_books(self.conn, data), 1)
        self.assertEqual(books.save_books(self.conn, data), 0)

    def test_average_ignores_bad_records(self):
        cleaned = scores.clean_scores([
            {"name": "a", "score": 80}, {"name": "b", "score": "90"},
            {"name": "c", "score": "x"}, {"name": "d", "score": 500},
        ])
        self.assertEqual(scores.average(cleaned), 85)

    def test_csv_import(self):
        self.assertEqual(
            import_users.import_users("users.csv", self.conn), (3, 1, 2))


if __name__ == "__main__":
    unittest.main()
