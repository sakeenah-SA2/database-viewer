"""
Database GUI Manager — entry point.

A lightweight desktop tool (inspired by phpMyAdmin / TablePlus) for browsing
SQLite databases: view tables and schemas, run custom SQL, and export to CSV.

Run with:   python main.py
"""

from ui import App


def main() -> None:
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
