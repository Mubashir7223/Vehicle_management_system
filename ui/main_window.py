"""
FILE: ui/main_window.py
LOCATION: PythonProject2/ui/main_window.py
PURPOSE: Main window — Modern Indigo Light Theme
"""

from PyQt5.QtWidgets  import *
from PyQt5.QtCore     import Qt, QTimer
from PyQt5.QtGui      import QFont
from database.connection import Database
from ui.forms         import VehicleForm, OwnerForm, DriverForm, FuelForm, ServiceForm, TripForm
from utils            import rows_to_list, format_currency
from config           import APP_TITLE, WINDOW_W, WINDOW_H


# ─────────────────────────────────────────
# REUSABLE TABLE WIDGET
# ─────────────────────────────────────────

class DataTable(QTableWidget):
    def __init__(self, headers):
        super().__init__()
        self.setColumnCount(len(headers))
        self.setHorizontalHeaderLabels(headers)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.setAlternatingRowColors(True)
        self.horizontalHeader().setStretchLastSection(True)
        self.verticalHeader().setVisible(False)
        self.setShowGrid(False)

    def load(self, rows):
        self.setRowCount(0)
        for row_data in rows_to_list(rows):
            row_idx = self.rowCount()
            self.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignCenter)
                self.setItem(row_idx, col_idx, item)
        self.resizeColumnsToContents()

    def selected_id(self):
        row = self.currentRow()
        if row < 0:
            return None
        return self.item(row, 0).text()


# ─────────────────────────────────────────
# STAT CARD
# ─────────────────────────────────────────

class StatCard(QFrame):
    def __init__(self, label, value, color="#4F46E5"):
        super().__init__()
        self.setObjectName("card")
        self.setFixedHeight(120)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        num = QLabel(str(value))
        num.setObjectName("stat_number")
        num.setAlignment(Qt.AlignCenter)
        num.setStyleSheet(
            f"color: {color}; font-size: 32px; font-weight: bold; background: transparent;"
        )

        lbl = QLabel(label)
        lbl.setObjectName("subtitle")
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("color: #64748B; font-size: 14px; background: transparent;")

        layout.addWidget(num)
        layout.addWidget(lbl)


# ─────────────────────────────────────────
# DASHBOARD TAB
# ─────────────────────────────────────────

class DashboardTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setStyleSheet("background-color: #EEF2FF;")
        self.build_ui()

    def build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(24, 24, 24, 24)

        title = QLabel("📊  Dashboard Overview")
        title.setObjectName("title")
        layout.addWidget(title)

        self.cards_row = QHBoxLayout()
        self.cards_row.setSpacing(16)
        layout.addLayout(self.cards_row)

        recent_label = QLabel("🚗  Recent Vehicles")
        recent_label.setStyleSheet(
            "color: #1e293b; font-weight: bold; font-size: 18px;"
        )
        layout.addWidget(recent_label)

        self.table = DataTable(["ID", "Model", "Reg No.", "Type", "Status"])
        layout.addWidget(self.table)

        self.refresh()

    def refresh(self):
        # Clear old cards
        while self.cards_row.count():
            item = self.cards_row.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Fetch counts
        v = self.db.fetch("SELECT COUNT(*) FROM vehicles")[0][0]
        o = self.db.fetch("SELECT COUNT(*) FROM owners")[0][0]
        d = self.db.fetch("SELECT COUNT(*) FROM drivers")[0][0]
        t = self.db.fetch("SELECT COUNT(*) FROM trips")[0][0]
        f = self.db.fetch("SELECT NVL(SUM(cost),0) FROM fuel_records")[0][0]
        s = self.db.fetch("SELECT COUNT(*) FROM service_records")[0][0]

        # ✅ EDIT 3 — Updated stat card colors to match indigo theme
        self.cards_row.addWidget(StatCard("Total Vehicles", v,                  "#4F46E5"))
        self.cards_row.addWidget(StatCard("Total Owners",   o,                  "#059669"))
        self.cards_row.addWidget(StatCard("Total Drivers",  d,                  "#D97706"))
        self.cards_row.addWidget(StatCard("Total Trips",    t,                  "#7C3AED"))
        self.cards_row.addWidget(StatCard("Services Done",  s,                  "#E11D48"))
        self.cards_row.addWidget(StatCard("Fuel Spent",     format_currency(f), "#0891B2"))

        rows = self.db.fetch(
            """SELECT vehicle_id, model, registration_no, type, status
               FROM   (SELECT vehicle_id, model, registration_no, type, status
                       FROM   vehicles ORDER BY vehicle_id DESC)
               WHERE  ROWNUM <= 10"""
        )
        self.table.load(rows)


# ─────────────────────────────────────────
# GENERIC CRUD TAB
# ─────────────────────────────────────────

class CrudTab(QWidget):
    def __init__(self, db, headers, fetch_query, FormClass, id_name, dashboard_ref=None):
        super().__init__()
        self.db            = db
        self.fetch_query   = fetch_query
        self.FormClass     = FormClass
        self.id_name       = id_name
        self.dashboard_ref = dashboard_ref
        self.setStyleSheet("background-color: #EEF2FF;")

        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(24, 24, 24, 24)

        # Search bar
        search_row = QHBoxLayout()
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("🔍  Search...")
        self.search_box.setFixedHeight(46)
        self.search_box.textChanged.connect(self.search)
        search_row.addWidget(self.search_box)
        layout.addLayout(search_row)

        # Table
        self.table = DataTable(headers)
        layout.addWidget(self.table)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_add     = QPushButton("＋  Add")
        self.btn_edit    = QPushButton("✎  Edit")
        self.btn_delete  = QPushButton("✕  Delete")
        self.btn_refresh = QPushButton("↻  Refresh")

        self.btn_add.setObjectName("success")
        self.btn_delete.setObjectName("danger")

        for btn in [self.btn_add, self.btn_edit, self.btn_delete, self.btn_refresh]:
            btn.setFixedHeight(48)

        self.btn_add.clicked.connect(self.add_record)
        self.btn_edit.clicked.connect(self.edit_record)
        self.btn_delete.clicked.connect(self.delete_record)
        self.btn_refresh.clicked.connect(self.refresh)

        btn_row.addWidget(self.btn_add)
        btn_row.addWidget(self.btn_edit)
        btn_row.addWidget(self.btn_delete)
        btn_row.addStretch()
        btn_row.addWidget(self.btn_refresh)
        layout.addLayout(btn_row)

        self.refresh()

    def refresh(self):
        rows = self.db.fetch(self.fetch_query)
        self.table.load(rows)
        self.all_rows = rows_to_list(rows)

    def search(self, text):
        text = text.lower()
        self.table.setRowCount(0)
        for row_data in self.all_rows:
            if any(text in cell.lower() for cell in row_data):
                row_idx = self.table.rowCount()
                self.table.insertRow(row_idx)
                for col_idx, value in enumerate(row_data):
                    item = QTableWidgetItem(value)
                    item.setTextAlignment(Qt.AlignCenter)
                    self.table.setItem(row_idx, col_idx, item)

    def add_record(self):
        form = self.FormClass(parent=self)
        if form.exec_() == QDialog.Accepted:
            self.refresh()
            if self.dashboard_ref:
                self.dashboard_ref.refresh()

    def edit_record(self):
        record_id = self.table.selected_id()
        if not record_id:
            QMessageBox.warning(self, "Select Row", "Please select a row to edit.")
            return
        form = self.FormClass(parent=self, **{self.id_name: int(record_id)})
        if form.exec_() == QDialog.Accepted:
            self.refresh()
            if self.dashboard_ref:
                self.dashboard_ref.refresh()

    def delete_record(self):
        record_id = self.table.selected_id()
        if not record_id:
            QMessageBox.warning(self, "Select Row", "Please select a row to delete.")
            return

        table_name = self.fetch_query.split("FROM")[1].split()[0].strip().lower()

        if table_name == "owners":
            msg = (
                "Deleting this owner will also delete:\n"
                "  • All their vehicles\n"
                "  • All trips, fuel & service records\n\n"
                "Are you sure?"
            )
        elif table_name == "drivers":
            msg = (
                "Deleting this driver will also delete:\n"
                "  • All trips assigned to this driver\n\n"
                "Are you sure?"
            )
        elif table_name == "vehicles":
            msg = (
                "Deleting this vehicle will also delete:\n"
                "  • All its trips, fuel & service records\n\n"
                "Are you sure?"
            )
        else:
            msg = "Are you sure you want to delete this record?"

        confirm = QMessageBox.question(
            self, "Confirm Delete", msg,
            QMessageBox.Yes | QMessageBox.No
        )

        if confirm != QMessageBox.Yes:
            return

        rid = int(record_id)

        if table_name == "owners":
            vehicles = self.db.fetch(
                "SELECT vehicle_id FROM vehicles WHERE owner_id = :id", {"id": rid}
            )
            for v in vehicles:
                vid = v[0]
                self.db.execute("DELETE FROM fuel_records    WHERE vehicle_id = :id", {"id": vid})
                self.db.execute("DELETE FROM service_records WHERE vehicle_id = :id", {"id": vid})
                self.db.execute("DELETE FROM trips           WHERE vehicle_id = :id", {"id": vid})
            self.db.execute("DELETE FROM vehicles WHERE owner_id = :id", {"id": rid})

        elif table_name == "drivers":
            self.db.execute("DELETE FROM trips WHERE driver_id = :id", {"id": rid})

        elif table_name == "vehicles":
            self.db.execute("DELETE FROM fuel_records    WHERE vehicle_id = :id", {"id": rid})
            self.db.execute("DELETE FROM service_records WHERE vehicle_id = :id", {"id": rid})
            self.db.execute("DELETE FROM trips           WHERE vehicle_id = :id", {"id": rid})

        ok = self.db.execute(
            f"DELETE FROM {table_name} WHERE {self.id_name} = :id",
            {"id": rid}
        )

        if ok:
            self.refresh()
            if self.dashboard_ref:
                self.dashboard_ref.refresh()
        else:
            QMessageBox.warning(self, "Error", "Could not delete this record.")


# ─────────────────────────────────────────
# MAIN WINDOW
# ─────────────────────────────────────────

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.resize(WINDOW_W, WINDOW_H)

        self.db = Database()
        if not self.db.connect():
            QMessageBox.critical(self, "Connection Failed",
                "Could not connect to Oracle database.\nPlease check config.py")
            return

        self.build_ui()

    def build_ui(self):
        central = QWidget()
        central.setStyleSheet("background-color: #EEF2FF;")
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setSpacing(0)
        root.setContentsMargins(0, 0, 0, 0)

        # ✅ EDIT 1 — Header: indigo background
        header = QFrame()
        header.setFixedHeight(62)
        header.setStyleSheet(
            "background-color: #4F46E5;"
            "border-bottom: none;"
        )
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 0, 24, 0)

        # ✅ EDIT 2 — App title: white text on indigo
        app_title = QLabel(f"🚗  {APP_TITLE}")
        app_title.setStyleSheet(
            "color: #FFFFFF; font-size: 18px; font-weight: bold; background: transparent;"
        )
        header_layout.addWidget(app_title)
        header_layout.addStretch()
        root.addWidget(header)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("background-color: #EEF2FF;")
        root.addWidget(self.tabs)

        # ── Dashboard ──
        self.dashboard = DashboardTab(self.db)
        self.tabs.addTab(self.dashboard, "📊  Dashboard")

        # ── Vehicles ──
        vehicles_tab = CrudTab(
            db            = self.db,
            headers       = ["ID", "Owner ID", "Model", "Reg No.", "Year", "Type", "Status"],
            fetch_query   = "SELECT vehicle_id, owner_id, model, registration_no, year, type, status FROM vehicles ORDER BY vehicle_id DESC",
            FormClass     = VehicleForm,
            id_name       = "vehicle_id",
            dashboard_ref = self.dashboard
        )
        self.tabs.addTab(vehicles_tab, "🚗  Vehicles")

        # ── Owners ──
        owners_tab = CrudTab(
            db            = self.db,
            headers       = ["ID", "Name", "Address", "Contact"],
            fetch_query   = "SELECT owner_id, name, address, contact FROM owners ORDER BY name",
            FormClass     = OwnerForm,
            id_name       = "owner_id",
            dashboard_ref = self.dashboard
        )
        self.tabs.addTab(owners_tab, "👤  Owners")

        # ── Drivers ──
        drivers_tab = CrudTab(
            db            = self.db,
            headers       = ["ID", "Name", "License No.", "Phone"],
            fetch_query   = "SELECT driver_id, name, license_no, phone FROM drivers ORDER BY name",
            FormClass     = DriverForm,
            id_name       = "driver_id",
            dashboard_ref = self.dashboard
        )
        self.tabs.addTab(drivers_tab, "🧑‍✈️  Drivers")

        # ── Trips ──
        trips_tab = CrudTab(
            db            = self.db,
            headers       = ["ID", "Vehicle ID", "Driver ID", "Date", "From", "To", "Distance (km)", "Purpose"],
            fetch_query   = "SELECT trip_id, vehicle_id, driver_id, trip_date, start_location, end_location, distance, purpose FROM trips ORDER BY trip_id DESC",
            FormClass     = TripForm,
            id_name       = "trip_id",
            dashboard_ref = self.dashboard
        )
        self.tabs.addTab(trips_tab, "🗺️  Trips")

        # ── Fuel Records ──
        fuel_tab = CrudTab(
            db            = self.db,
            headers       = ["ID", "Vehicle ID", "Date", "Type", "Qty (L)", "Cost"],
            fetch_query   = "SELECT fuel_id, vehicle_id, fuel_date, fuel_type, quantity, cost FROM fuel_records ORDER BY fuel_id DESC",
            FormClass     = FuelForm,
            id_name       = "fuel_id",
            dashboard_ref = self.dashboard
        )
        self.tabs.addTab(fuel_tab, "⛽  Fuel Records")

        # ── Service Records ──
        service_tab = CrudTab(
            db            = self.db,
            headers       = ["ID", "Vehicle ID", "Date", "Service Type", "Cost", "Details"],
            fetch_query   = "SELECT service_id, vehicle_id, service_date, service_type, cost, details FROM service_records ORDER BY service_id DESC",
            FormClass     = ServiceForm,
            id_name       = "service_id",
            dashboard_ref = self.dashboard
        )
        self.tabs.addTab(service_tab, "🔧  Service Records")

    def closeEvent(self, event):
        self.db.disconnect()
        super().closeEvent(event)