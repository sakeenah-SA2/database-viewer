"""
SQLite database manager.

This module keeps all of the database logic in one place so that the user
interface never has to talk to sqlite3 directly. Separating the "backend"
(this file) from the "frontend" (the ui package) makes the code easier to
read, test, and reuse.
"""

from __future__ import annotations

import csv
import sqlite3
from dataclasses import dataclass, field


@dataclass
class QueryResult:
    """The outcome of running a single SQL statement.

    Attributes:
        columns:  Column names for SELECT-style results.
        rows:     The data rows (each row is a tuple of values).
        rowcount: Number of rows affected by INSERT/UPDATE/DELETE statements.
        message:  A human-friendly status message to show the user.
    """

    columns: list[str] = field(default_factory=list)
    rows: list[tuple] = field(default_factory=list)
    rowcount: int = -1
    message: str = ""

    @property
    def returns_rows(self) -> bool:
        """True when the statement produced a table of results (a SELECT)."""
        return bool(self.columns)


class DatabaseManager:
    """A thin, friendly wrapper around a single SQLite connection."""

    def __init__(self) -> None:
        self._connection: sqlite3.Connection | None = None
        self.path: str | None = None

    # ------------------------------------------------------------------ #
    # Connection handling
    # ------------------------------------------------------------------ #
    @property
    def is_connected(self) -> bool:
        return self._connection is not None

    def connect(self, path: str) -> None:
        """Open (or create) a SQLite database file at *path*."""
        self.close()
        # check_same_thread=False keeps things simple for a desktop GUI.
        self._connection = sqlite3.connect(path, check_same_thread=False)
        self.path = path

    def close(self) -> None:
        """Close the active connection, if any."""
        if self._connection is not None:
            self._connection.close()
            self._connection = None
            self.path = None

    def _require_connection(self) -> sqlite3.Connection:
        if self._connection is None:
            raise RuntimeError("Not connected to a database.")
        return self._connection

    # ------------------------------------------------------------------ #
    # Schema inspection
    # ------------------------------------------------------------------ #
    def list_tables(self) -> list[str]:
        """Return the names of every table and view in the database."""
        conn = self._require_connection()
        cursor = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type IN ('table', 'view') "
            "AND name NOT LIKE 'sqlite_%' "
            "ORDER BY name"
        )
        return [row[0] for row in cursor.fetchall()]

    def get_schema(self, table: str) -> list[dict]:
        """Return column metadata for *table*.

        Each dict has keys: name, type, notnull, default, primary_key.
        Uses PRAGMA table_info, which is the standard SQLite way to inspect
        a table's structure.
        """
        conn = self._require_connection()
        # PRAGMA does not support parameter binding for the table name, so we
        # validate the name against the real table list to avoid SQL injection.
        if table not in self.list_tables():
            raise ValueError(f"Unknown table: {table!r}")

        cursor = conn.execute(f'PRAGMA table_info("{table}")')
        schema = []
        for cid, name, col_type, notnull, default, pk in cursor.fetchall():
            schema.append(
                {
                    "name": name,
                    "type": col_type or "",
                    "notnull": bool(notnull),
                    "default": default,
                    "primary_key": bool(pk),
                }
            )
        return schema

    def get_table_data(self, table: str, limit: int = 500) -> QueryResult:
        """Return the first *limit* rows of *table* (a convenient preview)."""
        if table not in self.list_tables():
            raise ValueError(f"Unknown table: {table!r}")
        # Table name is validated above; limit is an int we control.
        return self.execute(f'SELECT * FROM "{table}" LIMIT {int(limit)}')

    # ------------------------------------------------------------------ #
    # Running SQL
    # ------------------------------------------------------------------ #
    def execute(self, sql: str) -> QueryResult:
        """Execute a single SQL statement and return a QueryResult.

        SELECT statements come back with columns + rows. Statements that
        change data (INSERT/UPDATE/DELETE/CREATE/...) are committed and report
        how many rows were affected.
        """
        conn = self._require_connection()
        cursor = conn.execute(sql)

        if cursor.description is not None:
            # A result-producing statement, e.g. SELECT.
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()
            return QueryResult(
                columns=columns,
                rows=rows,
                message=f"{len(rows)} row(s) returned.",
            )

        # A data-changing statement: commit and report the affected rows.
        conn.commit()
        return QueryResult(
            rowcount=cursor.rowcount,
            message=f"OK. {cursor.rowcount} row(s) affected.",
        )

    # ------------------------------------------------------------------ #
    # Export
    # ------------------------------------------------------------------ #
    def export_to_csv(self, result: QueryResult, path: str) -> int:
        """Write a QueryResult to a CSV file. Returns the number of rows written."""
        if not result.returns_rows:
            raise ValueError("This result has no rows to export.")

        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(result.columns)
            writer.writerows(result.rows)
        return len(result.rows)

    def export_table_to_csv(self, table: str, path: str) -> int:
        """Export an entire table (all rows) to a CSV file."""
        if table not in self.list_tables():
            raise ValueError(f"Unknown table: {table!r}")
        result = self.execute(f'SELECT * FROM "{table}"')
        return self.export_to_csv(result, path)
