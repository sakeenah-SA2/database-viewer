# Database GUI Manager

A lightweight desktop application for working with **SQLite** databases —
inspired by tools like phpMyAdmin and TablePlus. Built with Python and
[CustomTkinter](https://github.com/TomSchimansky/CustomTkinter).

## Features

- 🔌 **Connect** to any local SQLite database file (`.db`, `.sqlite`, `.sqlite3`)
- 📋 **Browse tables** in a sidebar and preview their rows
- 🧱 **View schemas** — column names, types, NOT NULL, defaults, primary keys
- ⌨️ **Run custom SQL** in a built-in editor (SELECT, INSERT, UPDATE, CREATE, …)
- 📤 **Export to CSV** — either query results or an entire table

## Project structure

```
databasegui/
├── main.py                # Entry point — launches the GUI
├── create_sample_db.py    # Generates sample.db for testing
├── requirements.txt
├── db/
│   ├── __init__.py
│   └── manager.py         # All SQLite logic (the "backend")
└── ui/
    ├── __init__.py
    └── app.py             # CustomTkinter window (the "frontend")
```

The project deliberately separates the **database layer** (`db/`) from the
**user interface** (`ui/`). The UI never touches `sqlite3` directly — it only
calls `DatabaseManager`. This makes each part easier to read and test.

## Setup

```bash
# 1. (Optional but recommended) create a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate     # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt
```

`sqlite3`, `csv`, and `tkinter` are part of Python's standard library, so the
only third-party dependency is `customtkinter`.

## Running it

```bash
# (optional) create a database to play with
python create_sample_db.py

# launch the app
python main.py
```

Then click **Open Database…** and choose `sample.db`.

## How to use

1. **Open Database…** – pick a SQLite file (one is created if the path is new).
2. Click a **table** in the left sidebar to preview its rows and see its schema.
3. Type SQL in the editor and press **Run ▶**.
4. Use **Export Results → CSV** or **Export Table → CSV** to save data.

## Notes for the report / demo

- Table names used in `PRAGMA` and preview queries are validated against the
  real table list before being used, which guards against SQL injection.
- Data-changing statements (INSERT/UPDATE/etc.) are committed automatically and
  report how many rows were affected.
- Row previews are capped at 500 rows to keep the UI responsive.
