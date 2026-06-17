"""
The main application window, built with CustomTkinter.

Layout
------
+--------------------------------------------------------------+
|  Toolbar:  [Open Database]   <current file path>             |
+----------------+---------------------------------------------+
|  Sidebar       |  SQL editor  + [Run]  [Export CSV]          |
|  (table list)  +---------------------------------------------+
|  [Refresh]     |  Tabs:  [ Results ]  [ Schema ]             |
|  [Export]      |  (Treeview grid showing rows / columns)     |
+----------------+---------------------------------------------+
|  Status bar                                                  |
+--------------------------------------------------------------+
"""

from __future__ import annotations

from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk

from db import DatabaseManager, QueryResult

ctk.set_appearance_mode("system")  # "light", "dark", or "system"
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        self.db = DatabaseManager()
        self.current_result: QueryResult | None = None
        self.selected_table: str | None = None

        self.title("Database GUI Manager")
        self.geometry("1000x650")
        self.minsize(800, 500)

        # Make the centre area expand when the window is resized.
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_toolbar()
        self._build_sidebar()
        self._build_main_area()
        self._build_statusbar()

        self._style_treeview()
        self._set_controls_state(connected=False)

    # ================================================================== #
    # Building the widgets
    # ================================================================== #
    def _build_toolbar(self) -> None:
        bar = ctk.CTkFrame(self, corner_radius=0)
        bar.grid(row=0, column=0, columnspan=2, sticky="ew")

        self.open_btn = ctk.CTkButton(
            bar, text="Open Database…", width=140, command=self.on_open_database
        )
        self.open_btn.pack(side="left", padx=10, pady=10)

        self.path_label = ctk.CTkLabel(
            bar, text="No database connected", anchor="w", text_color="gray"
        )
        self.path_label.pack(side="left", padx=10)

    def _build_sidebar(self) -> None:
        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        sidebar.grid(row=1, column=0, sticky="nsw")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar, text="Tables", font=ctk.CTkFont(size=15, weight="bold")
        ).pack(padx=12, pady=(12, 4), anchor="w")

        # Scrollable list of tables. Each table becomes a button.
        self.table_list = ctk.CTkScrollableFrame(sidebar, width=200)
        self.table_list.pack(fill="both", expand=True, padx=8, pady=4)

        self.refresh_btn = ctk.CTkButton(
            sidebar, text="Refresh", command=self.refresh_tables
        )
        self.refresh_btn.pack(fill="x", padx=8, pady=(4, 4))

        self.export_table_btn = ctk.CTkButton(
            sidebar, text="Export Table → CSV", command=self.on_export_table
        )
        self.export_table_btn.pack(fill="x", padx=8, pady=(0, 10))

    def _build_main_area(self) -> None:
        main = ctk.CTkFrame(self, corner_radius=0)
        main.grid(row=1, column=1, sticky="nsew")
        main.grid_rowconfigure(2, weight=1)
        main.grid_columnconfigure(0, weight=1)

        # --- SQL editor -------------------------------------------------
        ctk.CTkLabel(
            main, text="SQL Query", font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(10, 0))

        self.sql_box = ctk.CTkTextbox(main, height=110, font=("Consolas", 13))
        self.sql_box.grid(row=1, column=0, sticky="ew", padx=10, pady=6)
        self.sql_box.insert("1.0", "SELECT * FROM sqlite_master;")

        button_row = ctk.CTkFrame(main, fg_color="transparent")
        button_row.grid(row=1, column=0, sticky="se", padx=20, pady=12)

        self.run_btn = ctk.CTkButton(
            button_row, text="Run  ▶", width=90, command=self.on_run_query
        )
        self.run_btn.pack(side="left", padx=4)

        self.export_result_btn = ctk.CTkButton(
            button_row,
            text="Export Results → CSV",
            fg_color="gray30",
            hover_color="gray25",
            command=self.on_export_result,
        )
        self.export_result_btn.pack(side="left", padx=4)

        # --- Tabbed output: Results grid + Schema view ------------------
        self.tabs = ctk.CTkTabview(main)
        self.tabs.grid(row=2, column=0, sticky="nsew", padx=10, pady=(6, 10))
        self.tabs.add("Results")
        self.tabs.add("Schema")

        self.results_tree = self._make_tree(self.tabs.tab("Results"))
        self.schema_tree = self._make_tree(self.tabs.tab("Schema"))

    def _make_tree(self, parent) -> ttk.Treeview:
        """Create a scrollable ttk.Treeview that fills its parent tab."""
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)

        tree = ttk.Treeview(parent, show="headings")
        tree.grid(row=0, column=0, sticky="nsew")

        vsb = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        vsb.grid(row=0, column=1, sticky="ns")
        hsb = ttk.Scrollbar(parent, orient="horizontal", command=tree.xview)
        hsb.grid(row=1, column=0, sticky="ew")
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        return tree

    def _build_statusbar(self) -> None:
        self.status = ctk.CTkLabel(
            self, text="Ready.", anchor="w", height=24, text_color="gray"
        )
        self.status.grid(row=2, column=0, columnspan=2, sticky="ew", padx=12)

    def _style_treeview(self) -> None:
        """Make the (ttk) Treeview blend in with the CustomTkinter theme."""
        is_dark = ctk.get_appearance_mode() == "Dark"
        bg = "#2b2b2b" if is_dark else "#ffffff"
        fg = "#ffffff" if is_dark else "#000000"
        heading_bg = "#1f6aa5"

        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Treeview",
            background=bg,
            foreground=fg,
            fieldbackground=bg,
            rowheight=24,
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background=heading_bg,
            foreground="white",
            relief="flat",
        )
        style.map("Treeview.Heading", background=[("active", "#155a8a")])

    # ================================================================== #
    # Enable / disable controls based on connection state
    # ================================================================== #
    def _set_controls_state(self, connected: bool) -> None:
        state = "normal" if connected else "disabled"
        for widget in (
            self.refresh_btn,
            self.export_table_btn,
            self.run_btn,
            self.export_result_btn,
        ):
            widget.configure(state=state)

    # ================================================================== #
    # Event handlers
    # ================================================================== #
    def on_open_database(self) -> None:
        path = filedialog.askopenfilename(
            title="Open SQLite Database",
            filetypes=[
                ("SQLite databases", "*.db *.sqlite *.sqlite3"),
                ("All files", "*.*"),
            ],
        )
        if not path:
            return
        try:
            self.db.connect(path)
        except Exception as exc:  # noqa: BLE001 - show any failure to the user
            messagebox.showerror("Connection failed", str(exc))
            return

        self.path_label.configure(text=path, text_color=("black", "white"))
        self._set_controls_state(connected=True)
        self.refresh_tables()
        self.set_status(f"Connected to {path}")

    def refresh_tables(self) -> None:
        """Reload the list of tables shown in the sidebar."""
        for child in self.table_list.winfo_children():
            child.destroy()

        if not self.db.is_connected:
            return

        try:
            tables = self.db.list_tables()
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Error", str(exc))
            return

        if not tables:
            ctk.CTkLabel(self.table_list, text="(no tables)", text_color="gray").pack(
                pady=8
            )
            return

        for name in tables:
            ctk.CTkButton(
                self.table_list,
                text=name,
                anchor="w",
                fg_color="transparent",
                text_color=("black", "white"),
                hover_color=("gray80", "gray30"),
                command=lambda n=name: self.on_select_table(n),
            ).pack(fill="x", pady=1)

    def on_select_table(self, table: str) -> None:
        """Show a preview of the table's rows and its schema."""
        self.selected_table = table
        try:
            result = self.db.get_table_data(table, limit=500)
            schema = self.db.get_schema(table)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Error", str(exc))
            return

        self.current_result = result
        self._show_result(result)
        self._show_schema(schema)
        self.tabs.set("Results")
        self.set_status(f"Showing '{table}' — {result.message} (preview limited to 500)")

    def on_run_query(self) -> None:
        sql = self.sql_box.get("1.0", "end").strip()
        if not sql:
            return
        try:
            result = self.db.execute(sql)
        except Exception as exc:  # noqa: BLE001 - SQL errors are user-facing
            messagebox.showerror("SQL Error", str(exc))
            self.set_status("Query failed.")
            return

        self.current_result = result
        if result.returns_rows:
            self._show_result(result)
            self.tabs.set("Results")
        else:
            # A non-SELECT statement may have changed the schema, so refresh.
            self._clear_tree(self.results_tree)
            self.refresh_tables()
        self.set_status(result.message)

    def on_export_result(self) -> None:
        if not self.current_result or not self.current_result.returns_rows:
            messagebox.showinfo("Nothing to export", "Run a query that returns rows first.")
            return
        path = self._ask_csv_path()
        if not path:
            return
        try:
            count = self.db.export_to_csv(self.current_result, path)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Export failed", str(exc))
            return
        self.set_status(f"Exported {count} row(s) to {path}")
        messagebox.showinfo("Export complete", f"Wrote {count} row(s) to:\n{path}")

    def on_export_table(self) -> None:
        if not self.selected_table:
            messagebox.showinfo("No table selected", "Click a table in the sidebar first.")
            return
        path = self._ask_csv_path(default_name=f"{self.selected_table}.csv")
        if not path:
            return
        try:
            count = self.db.export_table_to_csv(self.selected_table, path)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Export failed", str(exc))
            return
        self.set_status(f"Exported table '{self.selected_table}' ({count} rows) to {path}")
        messagebox.showinfo("Export complete", f"Wrote {count} row(s) to:\n{path}")

    # ================================================================== #
    # Helpers for filling the Treeview widgets
    # ================================================================== #
    def _clear_tree(self, tree: ttk.Treeview) -> None:
        tree.delete(*tree.get_children())
        tree["columns"] = ()

    def _show_result(self, result: QueryResult) -> None:
        tree = self.results_tree
        self._clear_tree(tree)
        tree["columns"] = result.columns
        for col in result.columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor="w")
        for row in result.rows:
            # Replace None with empty string so NULLs display cleanly.
            values = ["" if v is None else v for v in row]
            tree.insert("", "end", values=values)

    def _show_schema(self, schema: list[dict]) -> None:
        tree = self.schema_tree
        self._clear_tree(tree)
        columns = ["Column", "Type", "Not Null", "Default", "Primary Key"]
        tree["columns"] = columns
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=130, anchor="w")
        for col in schema:
            tree.insert(
                "",
                "end",
                values=[
                    col["name"],
                    col["type"],
                    "YES" if col["notnull"] else "",
                    "" if col["default"] is None else col["default"],
                    "🔑" if col["primary_key"] else "",
                ],
            )

    # ================================================================== #
    # Small utilities
    # ================================================================== #
    def _ask_csv_path(self, default_name: str = "export.csv") -> str:
        return filedialog.asksaveasfilename(
            title="Save CSV",
            defaultextension=".csv",
            initialfile=default_name,
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )

    def set_status(self, text: str) -> None:
        self.status.configure(text=text)

    def destroy(self) -> None:
        self.db.close()
        super().destroy()
