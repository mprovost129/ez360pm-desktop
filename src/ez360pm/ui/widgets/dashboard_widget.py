from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QSizePolicy,
    QSpacerItem,
)
from PySide6.QtCore import Qt

from ...models.session import get_session
from ...models.client import Client
from ...models.project import Project


class DashboardWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.refresh_stats()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(16)

        title = QLabel("Dashboard")
        title_font = title.font()
        title_font.setPointSize(title_font.pointSize() + 6)
        title_font.setBold(True)
        title.setFont(title_font)

        subtitle = QLabel(
            "Snapshot of your clients and projects. Future cards will show estimates, invoices, time, and expenses."
        )
        subtitle.setWordWrap(True)

        header_row = QHBoxLayout()
        header_row.addWidget(title, alignment=Qt.AlignmentFlag.AlignLeft)
        header_row.addStretch()

        self.btn_refresh = QPushButton("Refresh")
        self.btn_refresh.clicked.connect(self.refresh_stats)
        header_row.addWidget(self.btn_refresh, alignment=Qt.AlignmentFlag.AlignRight)

        root.addLayout(header_row)
        root.addWidget(subtitle)

        primary_row = QHBoxLayout()
        primary_row.setSpacing(12)

        self.clients_value_label = self._create_stat_card(
            "Clients",
            "Total clients in your system",
        )
        self.projects_value_label = self._create_stat_card(
            "Projects",
            "Total projects (all types)",
        )

        primary_row.addWidget(self._wrap_card(self.clients_value_label))
        primary_row.addWidget(self._wrap_card(self.projects_value_label))
        primary_row.addSpacerItem(QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        root.addLayout(primary_row)

        secondary_row = QHBoxLayout()
        secondary_row.setSpacing(12)

        self.estimates_value_label = self._create_stat_card(
            "Estimates & Proposals",
            "Coming soon",
        )
        self.invoices_value_label = self._create_stat_card(
            "Invoices",
            "Coming soon",
        )
        self.time_value_label = self._create_stat_card(
            "Time Tracking",
            "Tracked hours (coming soon)",
        )
        self.expenses_value_label = self._create_stat_card(
            "Expenses",
            "Accounting/expenses (coming soon)",
        )

        secondary_row.addWidget(self._wrap_card(self.estimates_value_label))
        secondary_row.addWidget(self._wrap_card(self.invoices_value_label))
        secondary_row.addWidget(self._wrap_card(self.time_value_label))
        secondary_row.addWidget(self._wrap_card(self.expenses_value_label))

        root.addLayout(secondary_row)
        root.addStretch()

        self.estimates_value_label.setText("0")
        self.invoices_value_label.setText("0")
        self.time_value_label.setText("0h")
        self.expenses_value_label.setText("$0.00")

    def _create_stat_card(self, title: str, subtitle: str) -> QLabel:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(4)

        title_label = QLabel(title)
        title_font = title_label.font()
        title_font.setBold(True)
        title_label.setFont(title_font)

        value_label = QLabel("0")
        value_font = value_label.font()
        value_font.setPointSize(value_font.pointSize() + 4)
        value_font.setBold(True)
        value_label.setFont(value_font)

        subtitle_label = QLabel(subtitle)
        subtitle_label.setWordWrap(True)
        subtitle_label.setStyleSheet("color: gray;")

        layout.addWidget(title_label)
        layout.addWidget(value_label)
        layout.addWidget(subtitle_label)

        value_label._card_container = container  # type: ignore[attr-defined]
        return value_label

    def _wrap_card(self, value_label: QLabel) -> QFrame:
        container = getattr(value_label, "_card_container")
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setFrameShadow(QFrame.Shadow.Raised)
        frame.setStyleSheet(
            "QFrame {"
            "  border: 1px solid #d0d0d0;"
            "  border-radius: 6px;"
            "  background-color: #fdfdfd;"
            "}"
        )

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(container)
        return frame

    def refresh_stats(self):
        total_clients = 0
        total_projects = 0

        try:
            with get_session() as db:
                total_clients = db.query(Client).count()
                total_projects = db.query(Project).count()
        except Exception as exc:
            print(f"[Dashboard] Error refreshing stats: {exc!r}")

        self.clients_value_label.setText(str(total_clients))
        self.projects_value_label.setText(str(total_projects))
