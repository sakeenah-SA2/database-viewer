"""
Create a small sample SQLite database ('sample.db') so you have something to
explore in the GUI right away. Run once:   python create_sample_db.py
"""

import sqlite3

conn = sqlite3.connect("sample.db")
cur = conn.cursor()

cur.executescript(
    """
    DROP TABLE IF EXISTS students;
    DROP TABLE IF EXISTS courses;
    DROP TABLE IF EXISTS enrollments;

    CREATE TABLE students (
        id        INTEGER PRIMARY KEY,
        name      TEXT NOT NULL,
        email     TEXT,
        gpa       REAL
    );

    CREATE TABLE courses (
        id        INTEGER PRIMARY KEY,
        title     TEXT NOT NULL,
        credits   INTEGER DEFAULT 3
    );

    CREATE TABLE enrollments (
        student_id INTEGER,
        course_id  INTEGER,
        grade      TEXT,
        FOREIGN KEY (student_id) REFERENCES students(id),
        FOREIGN KEY (course_id)  REFERENCES courses(id)
    );
    """
)

cur.executemany(
    "INSERT INTO students (id, name, email, gpa) VALUES (?, ?, ?, ?)",
    [
        (1, "Ada Lovelace", "ada@example.com", 3.9),
        (2, "Alan Turing", "alan@example.com", 4.0),
        (3, "Grace Hopper", "grace@example.com", 3.8),
        (4, "Linus Torvalds", "linus@example.com", 3.5),
    ],
)

cur.executemany(
    "INSERT INTO courses (id, title, credits) VALUES (?, ?, ?)",
    [
        (101, "Intro to Databases", 3),
        (102, "Algorithms", 4),
        (103, "Operating Systems", 4),
    ],
)

cur.executemany(
    "INSERT INTO enrollments (student_id, course_id, grade) VALUES (?, ?, ?)",
    [
        (1, 101, "A"),
        (1, 102, "A-"),
        (2, 102, "A"),
        (3, 101, "B+"),
        (4, 103, "B"),
    ],
)

conn.commit()
conn.close()
print("Created sample.db with tables: students, courses, enrollments.")
