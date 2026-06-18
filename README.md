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

## Sample queries for testing

Once you've run `create_sample_db.py`, paste any of these into the SQL editor.
The sample database has three tables: **students**, **courses**, and
**enrollments**.

```sql
-- Browse everything
SELECT * FROM students;
SELECT * FROM courses;
SELECT * FROM enrollments;

-- Filter and sort
SELECT name, gpa FROM students WHERE gpa >= 3.8 ORDER BY gpa DESC;
SELECT title, credits FROM courses WHERE credits = 4;
SELECT * FROM students WHERE name LIKE '%a%';

-- Join: who is enrolled in what, with grades
SELECT s.name, c.title, e.grade
FROM enrollments e
JOIN students s ON s.id = e.student_id
JOIN courses  c ON c.id = e.course_id
ORDER BY s.name;

-- Aggregate: number of students per course
SELECT c.title, COUNT(e.student_id) AS num_students
FROM courses c
LEFT JOIN enrollments e ON e.course_id = c.id
GROUP BY c.id
ORDER BY num_students DESC;

-- Aggregate: total credits each student is taking
SELECT s.name, SUM(c.credits) AS total_credits
FROM students s
JOIN enrollments e ON e.student_id = s.id
JOIN courses     c ON c.id = e.course_id
GROUP BY s.id;

-- Average GPA across all students
SELECT ROUND(AVG(gpa), 2) AS avg_gpa FROM students;

-- Students not enrolled in anything
SELECT name FROM students
WHERE id NOT IN (SELECT student_id FROM enrollments);

-- Empty result set (good for testing "no rows" rendering)
SELECT * FROM students WHERE gpa > 5.0;

-- Inspect the schema
SELECT name, sql FROM sqlite_master WHERE type = 'table';
PRAGMA table_info(students);

-- Data-changing statements (reports rows affected)
INSERT INTO students (id, name, email, gpa) VALUES (5, 'Katherine Johnson', 'kj@example.com', 4.0);
UPDATE students SET gpa = 3.95 WHERE name = 'Ada Lovelace';
DELETE FROM students WHERE id = 5;
```

## Notes for the report / demo

- Table names used in `PRAGMA` and preview queries are validated against the
  real table list before being used, which guards against SQL injection.
- Data-changing statements (INSERT/UPDATE/etc.) are committed automatically and
  report how many rows were affected.
- Row previews are capped at 500 rows to keep the UI responsive.
