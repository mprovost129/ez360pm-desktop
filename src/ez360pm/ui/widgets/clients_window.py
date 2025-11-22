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
    QListWidget,
    QMessageBox,
    QAbstractItemView,
)
from PySide6.QtCore import Qt
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ...models.session import get_session
from ...models.client import Client
from ...models.project import Project
from ..dialogs.client_dialog import ClientDialog


class ClientsWindow(QDialog):
    """
    Full Clients manager:
    - View all clients
    - Search
    - Add / Edit / Delete
    - Shows projects belonging to the selected client
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Clients")
        self.resize(900, 550)

        self._clients: List[Client] = []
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
        self.search_input.setPlaceholderText("Name, email, company…")
        btn_search = QPushButton("Search")
        btn_clear = QPushButton("Clear")

        search_row.addWidget(lbl_search)
        search_row.addWidget(self.search_input)
        search_row.addWidget(btn_search)
        search_row.addWidget(btn_clear)

        root.addLayout(search_row)

        # Table of clients
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["Name", "Company", "Primary phone", "Email", "City/State"]
        )
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.itemDoubleClicked.connect(lambda item: self._edit_selected_client())

        root.addWidget(self.table)

        # Projects for selected client
        projects_label = QLabel("Projects for selected client:")
        root.addWidget(projects_label)

        self.projects_list = QListWidget()
        root.addWidget(self.projects_list)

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

        # When selection changes, update projects list
        self.table.currentCellChanged.connect(self._on_current_row_changed)

    # ------------------------------------------------------------------ Data / search

    def refresh(self):
        """Reload clients from DB with the current search filter."""
        term = self._current_search.strip()
        db: Session
        with get_session() as db:
            query = db.query(Client)
            if term:
                like = f"%{term}%"
                query = query.filter(
                    or_(
                        Client.first_name.ilike(like),
                        Client.last_name.ilike(like),
                        Client.email.ilike(like),
                        Client.company.ilike(like),
                    )
                )
            query = query.order_by(Client.last_name, Client.first_name)
            clients = query.all()

        self._clients = clients
        self._populate_table()
        self._refresh_projects_for_selected()

    def _populate_table(self):
        self.table.setRowCount(len(self._clients))
        for row, c in enumerate(self._clients):
            full_name = f"{(c.first_name or '').strip()} {(c.last_name or '').strip()}".strip()
            city_state = ""
            if c.city or c.state:
                city_state = ", ".join(filter(None, [c.city, c.state]))

            self.table.setItem(row, 0, QTableWidgetItem(full_name or "(No name)"))
            self.table.setItem(row, 1, QTableWidgetItem(c.company or ""))
            self.table.setItem(row, 2, QTableWidgetItem(c.primary_phone or ""))
            self.table.setItem(row, 3, QTableWidgetItem(c.email or ""))
            self.table.setItem(row, 4, QTableWidgetItem(city_state or ""))

        if self._clients:
            self.table.setCurrentCell(0, 0)
        else:
            self.table.clearSelection()
            self.projects_list.clear()

    # ------------------------------------------------------------------ helpers

    def _get_selected_client_id(self) -> Optional[int]:
        row = self.table.currentRow()
        if row < 0 or row >= len(self._clients):
            return None
        return self._clients[row].id

    def _edit_selected_client(self):
        client_id = self._get_selected_client_id()
        if client_id is None:
            QMessageBox.information(self, "No selection", "Please select a client to edit.")
            return

        dlg = ClientDialog(self, client_id=client_id)
        if dlg.exec():
            self.refresh()

    # ------------------------------------------------------------------ projects pane

    def _on_current_row_changed(self, current_row, current_col, prev_row, prev_col):
        _ = current_col, prev_row, prev_col  # unused
        self._refresh_projects_for_selected(current_row)
    def _refresh_projects_for_selected(self, row: Optional[int] = None):
        if row is None:
            row = self.table.currentRow()

        self.projects_list.clear()

        if row < 0 or row >= len(self._clients):
            return

        client = self._clients[row]
        db: Session
        with get_session() as db:
            projects = (
                db.query(Project)
                .filter(Project.client_id == client.id)
                .order_by(Project.project_number)
                .all()
            )

        for p in projects:
            label = f"{p.project_number or ''} – {p.name or ''}".strip(" –")
            self.projects_list.addItem(label or "(Untitled project)")

    # ------------------------------------------------------------------ buttons

    def _on_search_clicked(self):
        self._current_search = self.search_input.text()
        self.refresh()

    def _on_clear_clicked(self):
        self.search_input.clear()
        self._current_search = ""
        self.refresh()

    def _on_add_clicked(self):
        dlg = ClientDialog(self)
        if dlg.exec():
            self.refresh()

    def _on_edit_clicked(self):
        self._edit_selected_client()

    def _on_delete_clicked(self):
        client_id = self._get_selected_client_id()
        if client_id is None:
            QMessageBox.warning(self, "No selection", "Please select a client first.")
            return

        answer = QMessageBox.question(
            self,
            "Delete client",
            "Are you sure you want to delete this client?\n\n"
            "This will NOT delete associated projects.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        db: Session
        with get_session() as db:
            client = db.query(Client).filter(Client.id == client_id).first()
            if client:
                db.delete(client)
                db.commit()

        self.refresh()
