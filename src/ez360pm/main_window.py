from PySide6.QtWidgets import QMainWindow, QMenuBar, QMenu, QMessageBox
from PySide6.QtGui import QAction

from .ui.dialogs.client_dialog import ClientDialog
from .ui.dialogs.project_dialog import ProjectDialog
from .ui.widgets.clients_window import ClientsWindow
from .ui.widgets.projects_window import ProjectsWindow
from .services.storage import init_storage
from .ui.widgets.dashboard_widget import DashboardWidget


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("EZ360PM Desktop")
        self.resize(1200, 800)

        # Ensure DB exists
        init_storage()

        # Dashboard as home screen
        self.dashboard = DashboardWidget()
        self.setCentralWidget(self.dashboard)

        self._build_menu()

    def _build_menu(self):
        menubar = QMenuBar(self)
        self.setMenuBar(menubar)

        # Dashboard
        dashboard_menu = QMenu("&Dashboard", self)
        menubar.addMenu(dashboard_menu)
        refresh_dash_act = QAction("Refresh", self)
        refresh_dash_act.triggered.connect(self.refresh_dashboard)
        dashboard_menu.addAction(refresh_dash_act)

        # Clients
        clients_menu = QMenu("&Clients", self)
        menubar.addMenu(clients_menu)

        add_client_act = QAction("Add Client…", self)
        add_client_act.triggered.connect(self.open_add_client)
        clients_menu.addAction(add_client_act)

        manage_clients_act = QAction("Manage Clients…", self)
        manage_clients_act.triggered.connect(self.open_manage_clients)
        clients_menu.addAction(manage_clients_act)

        # Projects
        projects_menu = QMenu("&Projects", self)
        menubar.addMenu(projects_menu)

        add_project_act = QAction("Add Project…", self)
        add_project_act.triggered.connect(self.open_add_project)
        projects_menu.addAction(add_project_act)

        manage_projects_act = QAction("Manage Projects…", self)
        manage_projects_act.triggered.connect(self.open_manage_projects)
        projects_menu.addAction(manage_projects_act)

        # Help
        help_menu = QMenu("&Help", self)
        menubar.addMenu(help_menu)
        about_act = QAction("About", self)
        about_act.triggered.connect(self.show_about)
        help_menu.addAction(about_act)

    # ------------------------------------------------------------------ actions

    def refresh_dashboard(self):
        self.dashboard.refresh_stats()

    def open_add_client(self):
        dlg = ClientDialog(self)
        if dlg.exec():
            self.refresh_dashboard()

    def open_manage_clients(self):
        dlg = ClientsWindow(self)
        dlg.exec()
        self.refresh_dashboard()

    def open_add_project(self):
        dlg = ProjectDialog(self)
        if dlg.exec():
            self.refresh_dashboard()

    def open_manage_projects(self):
        dlg = ProjectsWindow(self)
        dlg.exec()
        self.refresh_dashboard()

    def show_about(self):
        QMessageBox.information(
            self,
            "About EZ360PM",
            "EZ360PM Desktop – local-first PM app with dashboard, clients, and projects.",
        )
