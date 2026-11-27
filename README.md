# Python API, Visualization and CSV Tasks

## Assumptions
- Books come from the public Open Library Search API (no key needed).
- "Publication year" means the first publication year; it may be missing.
- Books with the same title and author are treated as duplicates.
- No scores API was specified, so `mock_api.py` serves sample data locally.
- Scores range from 0 to 100; invalid records are ignored.
- The CSV has `name` and `email` columns. Email is unique, ignoring case.
- Email validation is a basic format check only.
- SQLite is stored in `app.db`.

## Setup
Requires Python 3.9 or newer.

Windows (PowerShell):

    py -m venv venv
    .\venv\Scripts\python -m pip install -r requirements.txt

macOS / Linux:

    python3 -m venv venv
    ./venv/bin/python -m pip install -r requirements.txt

## Run
Replace `PY` with `.\venv\Scripts\python` (Windows) or `./venv/bin/python`.

    PY books.py
    PY mock_api.py          # terminal 1, leave running
    PY scores.py            # terminal 2
    PY import_users.py
    PY -m unittest -v
