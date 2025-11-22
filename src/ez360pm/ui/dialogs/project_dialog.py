from typing import Optional
from datetime import date

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QComboBox,
    QDoubleSpinBox,
    QDateEdit,
    QDialogButtonBox,
)
from PySide6.QtCore import QDate
from sqlalchemy.orm import Session

from ...models.session import get_session
from ...models.project import Project
from ...models.client import Client


class ProjectDialog(QDialog):
    """
    Add / Edit project dialog.

    - If project_id is None -> creates a new project.
    - If project_id is set   -> loads and updates existing project.
    """

    def __init__(self, parent=None, project_id: Optional[int] = None):
        super().__init__(parent)
        self._project_id = project_id
        self.setWindowTitle("Edit Project" if project_id is not None else "Add Project")

        self._client_choices: list[tuple[int | None, str]] = []

        self._build_ui()
        self._load_clients()

        if self._project_id is not None:
            self._load_project()

    # ------------------------------------------------------------------ UI

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.project_number = QLineEdit()
        self.name = QLineEdit()
        self.details = QTextEdit()

        self.pricing_type = QComboBox()
        self.pricing_type.addItems(["hourly", "fixed"])

        self.hourly_rate = QDoubleSpinBox()
        self.hourly_rate.setMaximum(1_000_000)
        self.hourly_rate.setPrefix("$")
        self.hourly_rate.setDecimals(2)

        self.fixed_price = QDoubleSpinBox()
        self.fixed_price.setMaximum(10_000_000)
        self.fixed_price.setPrefix("$")
        self.fixed_price.setDecimals(2)

        self.estimated_hours = QDoubleSpinBox()
        self.estimated_hours.setMaximum(100_000)
        self.estimated_hours.setDecimals(2)

        self.due_date = QDateEdit()
        self.due_date.setCalendarPopup(True)
        self.due_date.setDate(QDate.currentDate())

        # Client dropdown
        self.client_combo = QComboBox()

        form.addRow("Project #", self.project_number)
        form.addRow("Name", self.name)
        form.addRow("Details", self.details)
        form.addRow("Pricing Type", self.pricing_type)
        form.addRow("Hourly Rate", self.hourly_rate)
        form.addRow("Fixed Price", self.fixed_price)
        form.addRow("Estimated Hours", self.estimated_hours)
        form.addRow("Due Date", self.due_date)
        form.addRow("Client", self.client_combo)

        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    # ------------------------------------------------------------------ load helpers

    def _load_clients(self):
        """Populate client dropdown choices."""
        self.client_combo.clear()
        self._client_choices.clear()

        # First option: no client
        self.client_combo.addItem("— No client —")
        self._client_choices.append((None, "— No client —"))

        db: Session
        with get_session() as db:
            clients = db.query(Client).order_by(Client.last_name, Client.first_name).all()

        for c in clients:
            name = f"{(c.first_name or '').strip()} {(c.last_name or '').strip()}".strip()
            label = name or "(No name)"
            if c.company:
                label = f"{label} – {c.company}"
            self.client_combo.addItem(label)
            self._client_choices.append((c.id, label))
    def _load_project(self):
        """Load existing project data into the form."""
        db: Session
        with get_session() as db:
            obj = db.get(Project, self._project_id)
            obj = db.get(Project, self._project_id)
            if not obj:
                return

            self.project_number.setText(obj.project_number or "")
            self.name.setText(obj.name or "")
            self.details.setPlainText(obj.details or "")

            # Pricing info
            if obj.pricing_type in ["hourly", "fixed"]:
                self.pricing_type.setCurrentText(obj.pricing_type)
            if obj.hourly_rate is not None:
                self.hourly_rate.setValue(float(obj.hourly_rate))
            if obj.fixed_price is not None:
                self.fixed_price.setValue(float(obj.fixed_price))
            if obj.estimated_hours is not None:
                self.estimated_hours.setValue(float(obj.estimated_hours))

            if obj.due_date is not None:
                self.due_date.setDate(QDate(obj.due_date.year, obj.due_date.month, obj.due_date.day)) # type: ignore

            # Client selection
            target_client_id = obj.client_id
            if target_client_id is not None:
                for index, (cid, _label) in enumerate(self._client_choices):
                    if cid == target_client_id:
                        self.client_combo.setCurrentIndex(index)
                        break

    def _save(self):
        db: Session
        with get_session() as db:
            if self._project_id is None:
                obj = Project()
                db.add(obj)
            else:
                obj = db.get(Project, self._project_id)
                if obj is None:
                    obj = Project()
                    db.add(obj)

            obj.project_number = self.project_number.text().strip()
            obj.name = self.name.text().strip()
            obj.details = self.details.toPlainText().strip() or None

            obj.hourly_rate = float(self.hourly_rate.value()) or None
            obj.fixed_price = float(self.fixed_price.value()) or None
            obj.estimated_hours = float(self.estimated_hours.value()) or None
            qdate_value = self.due_date.date().toPython()
            obj.due_date = qdate_value if isinstance(qdate_value, date) else None  # type: ignore[assignment]

            # Client assignment
            idx = self.client_combo.currentIndex()
            client_id = None
            if 0 <= idx < len(self._client_choices):
                client_id = self._client_choices[idx][0]
            obj.client_id = client_id

            db.commit()

        self.accept()
