from typing import Optional, List, Dict, Any

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QPushButton,
    QWidget,
)
from PySide6.QtCore import Qt
from sqlalchemy.orm import Session

from ...models.session import get_session
from ...models.client import Client
from ...models.client_phone import ClientPhone


PHONE_TYPES = ["office", "cell", "home", "other"]


class ClientDialog(QDialog):
    """
    Add / Edit client dialog with:
    - First / last name
    - Company
    - Email
    - Primary phone (with type)
    - Additional phones (dynamic list)
    - Address (line1, line2, city, state, postal code)
    - Notes
    """

    def __init__(self, parent=None, client_id: Optional[int] = None):
        super().__init__(parent)
        self._client_id = client_id
        self.setWindowTitle("Edit Client" if client_id is not None else "Add Client")

        self._extra_phone_rows: List[Dict[str, Any]] = []

        self._build_ui()

        if self._client_id is not None:
            self._load_client()

    # ------------------------------------------------------------------ UI

    def _build_ui(self):
        root = QVBoxLayout(self)

        form = QFormLayout()

        # Name
        name_row = QHBoxLayout()
        self.first_name = QLineEdit()
        self.last_name = QLineEdit()
        self.first_name.setPlaceholderText("First name")
        self.last_name.setPlaceholderText("Last name")
        name_row.addWidget(self.first_name)
        name_row.addWidget(self.last_name)
        name_container = QWidget()
        name_container.setLayout(name_row)
        form.addRow("Name", name_container)

        # Company
        self.company = QLineEdit()
        form.addRow("Company", self.company)

        # Email
        self.email = QLineEdit()
        form.addRow("Email", self.email)

        # Primary phone
        primary_row = QHBoxLayout()
        self.primary_phone = QLineEdit()
        self.primary_phone_type = QComboBox()
        self.primary_phone_type.addItems(PHONE_TYPES)
        primary_row.addWidget(self.primary_phone)
        primary_row.addWidget(self.primary_phone_type)
        primary_container = QWidget()
        primary_container.setLayout(primary_row)
        form.addRow("Primary phone", primary_container)

        # Additional phones (dynamic)
        self.extra_phones_container = QVBoxLayout()
        extra_header_row = QHBoxLayout()
        extra_header_label = QLabel("Additional phones")
        extra_header_label.setStyleSheet("font-weight: bold;")
        extra_add_btn = QPushButton("Add phone")
        extra_header_row.addWidget(extra_header_label)
        extra_header_row.addStretch()
        extra_header_row.addWidget(extra_add_btn)

        extra_wrapper = QVBoxLayout()
        extra_wrapper.addLayout(extra_header_row)
        extra_wrapper.addLayout(self.extra_phones_container)

        extra_widget = QWidget()
        extra_widget.setLayout(extra_wrapper)
        form.addRow("", extra_widget)

        extra_add_btn.clicked.connect(self._add_phone_row)

        # Address fields
        self.address_line1 = QLineEdit()
        self.address_line2 = QLineEdit()
        addr_city_state_row = QHBoxLayout()
        self.city = QLineEdit()
        self.state = QLineEdit()
        self.postal_code = QLineEdit()
        self.city.setPlaceholderText("City")
        self.state.setPlaceholderText("State")
        self.postal_code.setPlaceholderText("Zip")
        addr_city_state_row.addWidget(self.city)
        addr_city_state_row.addWidget(self.state)
        addr_city_state_row.addWidget(self.postal_code)
        city_state_widget = QWidget()
        city_state_widget.setLayout(addr_city_state_row)

        form.addRow("Address 1", self.address_line1)
        form.addRow("Address 2", self.address_line2)
        form.addRow("City / State / Zip", city_state_widget)

        # Notes
        self.notes = QTextEdit()
        form.addRow("Notes", self.notes)

        root.addLayout(form)

        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)

    # ------------------------------------------------------------------ extra phones

    def _add_phone_row(self, existing_number: str | None = "", existing_label: str = "office"):
        # Always convert to string so QLineEdit.setText never gets a bool
        safe_number = str(existing_number or "")
    
        row_layout = QHBoxLayout()
        phone_edit = QLineEdit()
        phone_edit.setText(safe_number)
    
        phone_type = QComboBox()
        phone_type.addItems(PHONE_TYPES)
        if existing_label in PHONE_TYPES:
            phone_type.setCurrentText(existing_label)
    
        remove_button = QPushButton("Remove")
    
        row_layout.addWidget(phone_edit)
        row_layout.addWidget(phone_type)
        row_layout.addWidget(remove_button)
    
        row_widget = QWidget()
        row_widget.setLayout(row_layout)
        self.extra_phones_container.addWidget(row_widget)
    
        row_info = {
            "widget": row_widget,
            "edit": phone_edit,
            "combo": phone_type,
            "remove": remove_button,
        }
        self._extra_phone_rows.append(row_info)
    
        def on_remove():
            self.extra_phones_container.removeWidget(row_widget)
            row_widget.setParent(None)
            self._extra_phone_rows.remove(row_info)
    
        remove_button.clicked.connect(on_remove)


    def _load_client(self):
        """Load existing client data into the form."""
        db: Session
        with get_session() as db:
            obj = db.get(Client, self._client_id)
            if not obj:
                return

            self.first_name.setText(obj.first_name or "")
            self.last_name.setText(obj.last_name or "")
            self.company.setText(obj.company or "")
            self.email.setText(obj.email or "")

            self.primary_phone.setText(obj.primary_phone or "")
            if obj.primary_phone_type and obj.primary_phone_type in PHONE_TYPES:
                self.primary_phone_type.setCurrentText(obj.primary_phone_type)

            self.address_line1.setText(obj.address_line1 or "")
            self.address_line2.setText(obj.address_line2 or "")
            self.city.setText(obj.city or "")
            self.state.setText(obj.state or "")
            self.postal_code.setText(obj.postal_code or "")
            self.notes.setPlainText(obj.notes or "")

            # Load extra phones
            for ph in obj.phones:
                self._add_phone_row(existing_number=ph.phone_number, existing_label=ph.label)

    # ------------------------------------------------------------------ save
    def _save(self):
        db: Session
        with get_session() as db:
            if self._client_id is None:
                obj = Client()
                db.add(obj)
            else:
                obj = db.get(Client, self._client_id)
                if obj is None:
                    obj = Client()
                    db.add(obj)

            # Basic fields
            obj.first_name = self.first_name.text().strip()
            obj.last_name = self.last_name.text().strip()
            obj.company = self.company.text().strip() or None
            obj.email = self.email.text().strip() or None

            # Primary phone
            obj.primary_phone = self.primary_phone.text().strip() or None
            obj.primary_phone_type = self.primary_phone_type.currentText()

            # Address
            obj.address_line1 = self.address_line1.text().strip() or None
            obj.address_line2 = self.address_line2.text().strip() or None
            obj.city = self.city.text().strip() or None
            obj.state = self.state.text().strip() or None
            obj.postal_code = self.postal_code.text().strip() or None

            # Notes
            obj.notes = self.notes.toPlainText().strip() or None

            # Extra phones: clear and re-add
            obj.phones.clear()
            for row in self._extra_phone_rows:
                number = row["edit"].text().strip()
                if not number:
                    continue
                label = row["combo"].currentText() or "other"
                ph = ClientPhone(
                    label=label,
                    phone_number=number,
                )
                obj.phones.append(ph)

            db.commit()

        self.accept()
