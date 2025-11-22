from typing import List, Optional

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
    QLineEdit,
    QLabel,
    QMessageBox,
    QAbstractItemView,
)
from PySide6.QtCore import Qt
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ...models.session import get_session
from ...models.project import Project
from ...models.client import Client
from ..dialogs.project_dialog import ProjectDialog


class ProjectsWindow(QDialog):
    """
    Projects manager:
    - View all projects
    - Search
    - Add / Edit / Delete
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Projects")
        self.resize(950, 550)

        self._projects: List[Project] = []
        self._current_search: str = ""

        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------------ UI

    def _build_ui(self):
        root = QVBoxLayout(self)

        # Search row
        search_row = QHBoxLayout()
        lbl_search = QLabel("Search:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Project #, name, client…")
        btn_search = QPushButton("Search")
        btn_clear = QPushButton("Clear")

        search_row.addWidget(lbl_search)
        search_row.addWidget(self.search_input)
        search_row.addWidget(btn_search)
        search_row.addWidget(btn_clear)

        root.addLayout(search_row)

        # Table of projects
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["Project #", "Name", "Client", "Pricing", "Est. Hours", "Due Date"]
        )
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.itemDoubleClicked.connect(self._edit_selected_project)

        root.addWidget(self.table)

        # Buttons row
        btn_row = QHBoxLayout()
        self.btn_add = QPushButton("Add")
        self.btn_edit = QPushButton("Edit")
        self.btn_delete = QPushButton("Delete")
        self.btn_close = QPushButton("Close")

        btn_row.addWidget(self.btn_add)
        btn_row.addWidget(self.btn_edit)
        btn_row.addWidget(self.btn_delete)
        btn_row.addStretch()
        btn_row.addWidget(self.btn_close)

        root.addLayout(btn_row)

        # Wire signals
        btn_search.clicked.connect(self._on_search_clicked)
        btn_clear.clicked.connect(self._on_clear_clicked)
        self.btn_add.clicked.connect(self._on_add_clicked)
        self.btn_edit.clicked.connect(self._on_edit_clicked)
        self.btn_delete.clicked.connect(self._on_delete_clicked)
        self.btn_close.clicked.connect(self.accept)

    # ------------------------------------------------------------------ data / search

    def refresh(self):
        """Reload projects from DB with the current search filter."""
        term = self._current_search.strip()
        db: Session
        with get_session() as db:
            # Join with Client for searching by client name/company
            query = db.query(Project, Client).join(
                Client, Project.client_id == Client.id, isouter=True
            )

            if term:
                like = f"%{term}%"
                query = query.filter(
                    or_(
                        Project.project_number.ilike(like),
                        Project.name.ilike(like),
                        Client.first_name.ilike(like),
                        Client.last_name.ilike(like),
                        Client.company.ilike(like),
                    )
                )

            query = query.order_by(Project.project_number)
            rows = query.all()

        # Flatten rows into list of (Project, Client|None)
        self._projects = [p for (p, _c) in rows]
        self._rows = rows  # keep full tuple for client display

        self._populate_table()

    def _populate_table(self):
        self.table.setRowCount(len(self._rows))
        for row_index, (p, c) in enumerate(self._rows):
            client_label = ""
            if c is not None:
                name_parts = [
                    (c.first_name or "").strip(),
                    (c.last_name or "").strip(),
                ]
                name = " ".join(part for part in name_parts if part).strip()
                client_label = name or (c.company or "")
                if not client_label:
                    client_label = "(No name)"

            pricing = p.pricing_type or ""
            est_hours = "" if p.estimated_hours is None else f"{p.estimated_hours:.2f}"
            due_str = p.due_date.isoformat() if p.due_date is not None else ""

            self.table.setItem(row_index, 0, QTableWidgetItem(p.project_number or ""))
            self.table.setItem(row_index, 1, QTableWidgetItem(p.name or ""))
            self.table.setItem(row_index, 2, QTableWidgetItem(client_label))
            self.table.setItem(row_index, 3, QTableWidgetItem(pricing))
            self.table.setItem(row_index, 4, QTableWidgetItem(est_hours))
            self.table.setItem(row_index, 5, QTableWidgetItem(due_str))

        if self._rows:
            self.table.setCurrentCell(0, 0)
        else:
            self.table.clearSelection()

    # ------------------------------------------------------------------ helpers

    def _get_selected_project_id(self) -> Optional[int]:
        row = self.table.currentRow()
        if row < 0 or row >= len(self._projects):
            return None
        return self._projects[row].id

    # ------------------------------------------------------------------ buttons

    def _on_search_clicked(self):
        self._current_search = self.search_input.text()
        self.refresh()

    def _on_clear_clicked(self):
        self.search_input.clear()
        self._current_search = ""
        self.refresh()

    def _on_add_clicked(self):
        dlg = ProjectDialog(self)
        if dlg.exec():
            self.refresh()

    def _on_edit_clicked(self):
        self._edit_selected_project()

    def _on_delete_clicked(self):
        project_id = self._get_selected_project_id()
        if project_id is None:
            QMessageBox.warning(self, "No selection", "Please select a project first.")
            return

        answer = QMessageBox.question(
            self,
            "Delete project",
            "Are you sure you want to delete this project?",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        db: Session
        with get_session() as db:
            obj = db.get(Project, project_id)
            obj = db.get(Project, project_id)
            if obj:
                db.delete(obj)
                db.commit()

        self.refresh()

    def _edit_selected_project(self):
        project_id = self._get_selected_project_id()
        if project_id is None:
            QMessageBox.information(self, "No selection", "Please select a project to edit.")
            return

        dlg = ProjectDialog(self, project_id=project_id)
        if dlg.exec():
            self.refresh()
