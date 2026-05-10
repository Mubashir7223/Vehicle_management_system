"""
FILE: ui/forms.py
LOCATION: PythonProject2/ui/forms.py
PURPOSE: All Add / Edit forms for the app
"""

from PyQt5.QtWidgets  import *
from PyQt5.QtCore     import Qt
from database.connection import Database
from utils import is_empty, is_number, is_valid_year


# ─────────────────────────────────────────
# BASE FORM  (parent class all forms share)
# ─────────────────────────────────────────

class BaseForm(QDialog):
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.db = Database()
        self.db.connect()
        self.setWindowTitle(title)
        self.setMinimumWidth(420)
        self.setModal(True)

        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(14)
        self.layout.setContentsMargins(24, 24, 24, 24)

        title_label = QLabel(title)
        title_label.setObjectName("title")
        self.layout.addWidget(title_label)

    def add_field(self, label_text, widget):
        self.layout.addWidget(QLabel(label_text))
        self.layout.addWidget(widget)
        return widget

    def add_buttons(self, save_text="Save"):
        row = QHBoxLayout()
        self.btn_save   = QPushButton(save_text)
        self.btn_cancel = QPushButton("Cancel")
        self.btn_save.setObjectName("success")
        self.btn_cancel.setObjectName("danger")
        self.btn_save.clicked.connect(self.save)
        self.btn_cancel.clicked.connect(self.reject)
        row.addWidget(self.btn_save)
        row.addWidget(self.btn_cancel)
        self.layout.addLayout(row)

    def show_error(self, msg):
        QMessageBox.warning(self, "Error", msg)

    def show_success(self, msg):
        QMessageBox.information(self, "Success", msg)

    def save(self):
        pass

    def closeEvent(self, event):
        self.db.disconnect()
        super().closeEvent(event)


# ─────────────────────────────────────────
# OWNER FORM
# ─────────────────────────────────────────

class OwnerForm(BaseForm):
    def __init__(self, parent=None, owner_id=None):
        super().__init__("Add Owner" if not owner_id else "Edit Owner", parent)
        self.owner_id = owner_id

        self.inp_name    = self.add_field("Full Name *",   QLineEdit())
        self.inp_address = self.add_field("Address",       QLineEdit())
        self.inp_contact = self.add_field("Contact No. *", QLineEdit())

        self.inp_name.setPlaceholderText("e.g. Ahmed Khan")
        self.inp_contact.setPlaceholderText("e.g. 0300-1234567")

        self.add_buttons()
        if owner_id:
            self.load_data()

    def load_data(self):
        rows = self.db.fetch(
            "SELECT name, address, contact FROM owners WHERE owner_id = :id",
            {"id": self.owner_id}
        )
        if rows:
            self.inp_name.setText(rows[0][0])
            self.inp_address.setText(rows[0][1] or "")
            self.inp_contact.setText(rows[0][2])

    def save(self):
        name    = self.inp_name.text().strip()
        address = self.inp_address.text().strip()
        contact = self.inp_contact.text().strip()

        if is_empty(name):    return self.show_error("Name is required.")
        if is_empty(contact): return self.show_error("Contact is required.")

        if self.owner_id:
            ok = self.db.execute(
                "UPDATE owners SET name=:n, address=:a, contact=:c WHERE owner_id=:id",
                {"n": name, "a": address, "c": contact, "id": self.owner_id}
            )
        else:
            ok = self.db.execute(
                "INSERT INTO owners VALUES (owners_seq.NEXTVAL, :n, :a, :c)",
                {"n": name, "a": address, "c": contact}
            )

        if ok:
            self.show_success("Owner saved successfully!")
            self.accept()
        else:
            self.show_error("Failed to save.")


# ─────────────────────────────────────────
# DRIVER FORM
# ─────────────────────────────────────────

class DriverForm(BaseForm):
    def __init__(self, parent=None, driver_id=None):
        super().__init__("Add Driver" if not driver_id else "Edit Driver", parent)
        self.driver_id = driver_id

        self.inp_name    = self.add_field("Full Name *",    QLineEdit())
        self.inp_license = self.add_field("License No. *", QLineEdit())
        self.inp_phone   = self.add_field("Phone Number *",QLineEdit())

        self.inp_name.setPlaceholderText("e.g. Ali Hassan")
        self.inp_license.setPlaceholderText("e.g. LHR-2021-001")
        self.inp_phone.setPlaceholderText("e.g. 0333-1112233")

        self.add_buttons()
        if driver_id:
            self.load_data()

    def load_data(self):
        rows = self.db.fetch(
            "SELECT name, license_no, phone FROM drivers WHERE driver_id = :id",
            {"id": self.driver_id}
        )
        if rows:
            self.inp_name.setText(rows[0][0])
            self.inp_license.setText(rows[0][1])
            self.inp_phone.setText(rows[0][2])

    def save(self):
        name    = self.inp_name.text().strip()
        license = self.inp_license.text().strip()
        phone   = self.inp_phone.text().strip()

        if is_empty(name):    return self.show_error("Name is required.")
        if is_empty(license): return self.show_error("License No. is required.")
        if is_empty(phone):   return self.show_error("Phone is required.")

        if self.driver_id:
            ok = self.db.execute(
                "UPDATE drivers SET name=:n, license_no=:l, phone=:p WHERE driver_id=:id",
                {"n": name, "l": license, "p": phone, "id": self.driver_id}
            )
        else:
            ok = self.db.execute(
                "INSERT INTO drivers VALUES (drivers_seq.NEXTVAL, :n, :l, :p)",
                {"n": name, "l": license, "p": phone}
            )

        if ok:
            self.show_success("Driver saved successfully!")
            self.accept()
        else:
            self.show_error("Failed to save.")


# ─────────────────────────────────────────
# VEHICLE FORM
# ─────────────────────────────────────────

class VehicleForm(BaseForm):
    def __init__(self, parent=None, vehicle_id=None):
        super().__init__("Add Vehicle" if not vehicle_id else "Edit Vehicle", parent)
        self.vehicle_id = vehicle_id

        self.inp_owner  = self.add_field("Owner *",            QComboBox())
        self.inp_model  = self.add_field("Model *",            QLineEdit())
        self.inp_reg    = self.add_field("Registration No. *", QLineEdit())
        self.inp_year   = self.add_field("Year *",             QLineEdit())
        self.inp_type   = self.add_field("Type *",             QComboBox())
        self.inp_status = self.add_field("Status",             QComboBox())

        self.inp_model.setPlaceholderText("e.g. Toyota Corolla")
        self.inp_reg.setPlaceholderText("e.g. BWP-2021-001")
        self.inp_year.setPlaceholderText("e.g. 2021")
        self.inp_type.addItems(["Car", "Truck", "Bus", "Bike", "Van", "Other"])
        self.inp_status.addItems(["Active", "Inactive", "In Repair"])

        self.load_owners()
        self.add_buttons()
        if vehicle_id:
            self.load_data()

    def load_owners(self):
        self.inp_owner.clear()
        rows = self.db.fetch("SELECT owner_id, name FROM owners ORDER BY name")
        for row in rows:
            self.inp_owner.addItem(row[1], row[0])

    def load_data(self):
        rows = self.db.fetch(
            "SELECT owner_id, model, registration_no, year, type, status FROM vehicles WHERE vehicle_id = :id",
            {"id": self.vehicle_id}
        )
        if rows:
            r = rows[0]
            idx = self.inp_owner.findData(r[0])
            if idx >= 0: self.inp_owner.setCurrentIndex(idx)
            self.inp_model.setText(r[1])
            self.inp_reg.setText(r[2])
            self.inp_year.setText(str(r[3]) if r[3] else "")
            self.inp_type.setCurrentText(r[4] or "Car")
            self.inp_status.setCurrentText(r[5] or "Active")

    def save(self):
        owner_id = self.inp_owner.currentData()
        model    = self.inp_model.text().strip()
        reg      = self.inp_reg.text().strip()
        year     = self.inp_year.text().strip()
        vtype    = self.inp_type.currentText()
        status   = self.inp_status.currentText()

        if not owner_id:            return self.show_error("Please select an owner.")
        if is_empty(model):         return self.show_error("Model is required.")
        if is_empty(reg):           return self.show_error("Registration No. is required.")
        if not is_valid_year(year): return self.show_error("Enter a valid year (1980 - present).")

        if self.vehicle_id:
            ok = self.db.execute(
                """UPDATE vehicles SET owner_id=:o, model=:m, registration_no=:r,
                   year=:y, type=:t, status=:s WHERE vehicle_id=:id""",
                {"o": owner_id, "m": model, "r": reg, "y": int(year),
                 "t": vtype, "s": status, "id": self.vehicle_id}
            )
        else:
            ok = self.db.execute(
                "INSERT INTO vehicles VALUES (vehicles_seq.NEXTVAL, :o, :m, :r, :y, :t, :s)",
                {"o": owner_id, "m": model, "r": reg,
                 "y": int(year), "t": vtype, "s": status}
            )

        if ok:
            self.show_success("Vehicle saved successfully!")
            self.accept()
        else:
            self.show_error("Failed to save. Registration No. may already exist.")


# ─────────────────────────────────────────
# FUEL RECORD FORM
# ─────────────────────────────────────────

class FuelForm(BaseForm):
    def __init__(self, parent=None, fuel_id=None):
        super().__init__("Add Fuel Record" if not fuel_id else "Edit Fuel Record", parent)
        self.fuel_id = fuel_id

        self.inp_vehicle  = self.add_field("Vehicle *",     QComboBox())
        self.inp_date     = self.add_field("Date *",        QDateEdit())
        self.inp_type     = self.add_field("Fuel Type",     QComboBox())
        self.inp_quantity = self.add_field("Quantity (L)*", QLineEdit())
        self.inp_cost     = self.add_field("Cost (PKR) *",  QLineEdit())

        from PyQt5.QtCore import QDate
        self.inp_date.setDate(QDate.currentDate())
        self.inp_date.setCalendarPopup(True)
        self.inp_type.addItems(["Petrol", "Diesel", "CNG"])
        self.inp_quantity.setPlaceholderText("e.g. 30.5")
        self.inp_cost.setPlaceholderText("e.g. 6100")

        self.load_vehicles()
        self.add_buttons()
        if fuel_id:
            self.load_data()

    def load_vehicles(self):
        self.inp_vehicle.clear()
        rows = self.db.fetch(
            "SELECT vehicle_id, model, registration_no FROM vehicles ORDER BY model"
        )
        for row in rows:
            self.inp_vehicle.addItem(f"{row[1]} ({row[2]})", row[0])

    def load_data(self):
        rows = self.db.fetch(
            "SELECT vehicle_id, fuel_date, fuel_type, quantity, cost FROM fuel_records WHERE fuel_id=:id",
            {"id": self.fuel_id}
        )
        if rows:
            r = rows[0]
            idx = self.inp_vehicle.findData(r[0])
            if idx >= 0: self.inp_vehicle.setCurrentIndex(idx)
            from PyQt5.QtCore import QDate
            self.inp_date.setDate(QDate(r[1].year, r[1].month, r[1].day))
            self.inp_type.setCurrentText(r[2] or "Petrol")
            self.inp_quantity.setText(str(r[3]))
            self.inp_cost.setText(str(r[4]))

    def save(self):
        vehicle_id = self.inp_vehicle.currentData()
        date       = self.inp_date.date().toPyDate()
        ftype      = self.inp_type.currentText()
        quantity   = self.inp_quantity.text().strip()
        cost       = self.inp_cost.text().strip()

        if not vehicle_id:          return self.show_error("Please select a vehicle.")
        if not is_number(quantity): return self.show_error("Quantity must be a number.")
        if not is_number(cost):     return self.show_error("Cost must be a number.")

        if self.fuel_id:
            ok = self.db.execute(
                """UPDATE fuel_records SET vehicle_id=:v, fuel_date=:d,
                   fuel_type=:t, quantity=:q, cost=:c WHERE fuel_id=:id""",
                {"v": vehicle_id, "d": date, "t": ftype,
                 "q": float(quantity), "c": float(cost), "id": self.fuel_id}
            )
        else:
            ok = self.db.execute(
                "INSERT INTO fuel_records VALUES (fuel_seq.NEXTVAL,:v,:d,:t,:q,:c)",
                {"v": vehicle_id, "d": date, "t": ftype,
                 "q": float(quantity), "c": float(cost)}
            )

        if ok:
            self.show_success("Fuel record saved!")
            self.accept()
        else:
            self.show_error("Failed to save.")


# ─────────────────────────────────────────
# SERVICE RECORD FORM
# ─────────────────────────────────────────

class ServiceForm(BaseForm):
    def __init__(self, parent=None, service_id=None):
        super().__init__("Add Service Record" if not service_id else "Edit Service", parent)
        self.service_id = service_id

        self.inp_vehicle = self.add_field("Vehicle *",      QComboBox())
        self.inp_date    = self.add_field("Service Date *", QDateEdit())
        self.inp_type    = self.add_field("Service Type *", QComboBox())
        self.inp_cost    = self.add_field("Cost (PKR)",     QLineEdit())
        self.inp_details = self.add_field("Details",        QLineEdit())

        from PyQt5.QtCore import QDate
        self.inp_date.setDate(QDate.currentDate())
        self.inp_date.setCalendarPopup(True)
        self.inp_type.addItems([
            "Oil Change", "Tire Change", "Brake Service",
            "Battery Replacement", "Engine Check", "Other"
        ])
        self.inp_cost.setPlaceholderText("e.g. 2500")
        self.inp_details.setPlaceholderText("e.g. Regular oil change at 10,000 km")

        self.load_vehicles()
        self.add_buttons()
        if service_id:
            self.load_data()

    def load_vehicles(self):
        self.inp_vehicle.clear()
        rows = self.db.fetch(
            "SELECT vehicle_id, model, registration_no FROM vehicles ORDER BY model"
        )
        for row in rows:
            self.inp_vehicle.addItem(f"{row[1]} ({row[2]})", row[0])

    def load_data(self):
        rows = self.db.fetch(
            "SELECT vehicle_id, service_date, service_type, cost, details FROM service_records WHERE service_id=:id",
            {"id": self.service_id}
        )
        if rows:
            r = rows[0]
            idx = self.inp_vehicle.findData(r[0])
            if idx >= 0: self.inp_vehicle.setCurrentIndex(idx)
            from PyQt5.QtCore import QDate
            self.inp_date.setDate(QDate(r[1].year, r[1].month, r[1].day))
            self.inp_type.setCurrentText(r[2] or "Oil Change")
            self.inp_cost.setText(str(r[3]) if r[3] else "")
            self.inp_details.setText(r[4] or "")

    def save(self):
        vehicle_id   = self.inp_vehicle.currentData()
        date         = self.inp_date.date().toPyDate()
        service_type = self.inp_type.currentText()
        cost         = self.inp_cost.text().strip()
        details      = self.inp_details.text().strip()

        if not vehicle_id: return self.show_error("Please select a vehicle.")
        if cost and not is_number(cost): return self.show_error("Cost must be a number.")

        cost_val = float(cost) if cost else 0

        if self.service_id:
            ok = self.db.execute(
                """UPDATE service_records SET vehicle_id=:v, service_date=:d,
                   service_type=:t, cost=:c, details=:det WHERE service_id=:id""",
                {"v": vehicle_id, "d": date, "t": service_type,
                 "c": cost_val, "det": details, "id": self.service_id}
            )
        else:
            ok = self.db.execute(
                "INSERT INTO service_records VALUES (service_seq.NEXTVAL,:v,:d,:t,:c,:det)",
                {"v": vehicle_id, "d": date, "t": service_type,
                 "c": cost_val, "det": details}
            )

        if ok:
            self.show_success("Service record saved!")
            self.accept()
        else:
            self.show_error("Failed to save.")


# ─────────────────────────────────────────
# TRIP FORM  ← fixed indentation (was inside ServiceForm.save by mistake)
# ─────────────────────────────────────────

class TripForm(BaseForm):
    def __init__(self, parent=None, trip_id=None):
        super().__init__("Add Trip" if not trip_id else "Edit Trip", parent)
        self.trip_id = trip_id

        self.inp_vehicle  = self.add_field("Vehicle *",        QComboBox())
        self.inp_driver   = self.add_field("Driver *",         QComboBox())
        self.inp_date     = self.add_field("Trip Date *",      QDateEdit())
        self.inp_start    = self.add_field("Start Location *", QLineEdit())
        self.inp_end      = self.add_field("End Location *",   QLineEdit())
        self.inp_distance = self.add_field("Distance (km)",    QLineEdit())
        self.inp_purpose  = self.add_field("Purpose",          QLineEdit())

        from PyQt5.QtCore import QDate
        self.inp_date.setDate(QDate.currentDate())
        self.inp_date.setCalendarPopup(True)
        self.inp_start.setPlaceholderText("e.g. Bahawalpur")
        self.inp_end.setPlaceholderText("e.g. Lahore")
        self.inp_distance.setPlaceholderText("e.g. 450")
        self.inp_purpose.setPlaceholderText("e.g. Office Meeting")

        self.load_vehicles()
        self.load_drivers()
        self.add_buttons()

        if trip_id:
            self.load_data()

    def load_vehicles(self):
        self.inp_vehicle.clear()
        rows = self.db.fetch(
            "SELECT vehicle_id, model, registration_no FROM vehicles ORDER BY model"
        )
        for row in rows:
            self.inp_vehicle.addItem(f"{row[1]} ({row[2]})", row[0])

    def load_drivers(self):
        self.inp_driver.clear()
        rows = self.db.fetch("SELECT driver_id, name FROM drivers ORDER BY name")
        for row in rows:
            self.inp_driver.addItem(row[1], row[0])

    def load_data(self):
        rows = self.db.fetch(
            """SELECT vehicle_id, driver_id, trip_date, start_location,
                      end_location, distance, purpose
               FROM   trips WHERE trip_id = :id""",
            {"id": self.trip_id}
        )
        if rows:
            r = rows[0]
            idx = self.inp_vehicle.findData(r[0])
            if idx >= 0: self.inp_vehicle.setCurrentIndex(idx)
            idx = self.inp_driver.findData(r[1])
            if idx >= 0: self.inp_driver.setCurrentIndex(idx)
            from PyQt5.QtCore import QDate
            self.inp_date.setDate(QDate(r[2].year, r[2].month, r[2].day))
            self.inp_start.setText(r[3] or "")
            self.inp_end.setText(r[4] or "")
            self.inp_distance.setText(str(r[5]) if r[5] else "")
            self.inp_purpose.setText(r[6] or "")

    def save(self):
        vehicle_id   = self.inp_vehicle.currentData()
        driver_id    = self.inp_driver.currentData()
        date         = self.inp_date.date().toPyDate()
        start        = self.inp_start.text().strip()
        end          = self.inp_end.text().strip()
        distance     = self.inp_distance.text().strip()
        purpose      = self.inp_purpose.text().strip()

        if not vehicle_id:  return self.show_error("Please select a vehicle.")
        if not driver_id:   return self.show_error("Please select a driver.")
        if is_empty(start): return self.show_error("Start location is required.")
        if is_empty(end):   return self.show_error("End location is required.")
        if distance and not is_number(distance):
            return self.show_error("Distance must be a number.")

        distance_val = float(distance) if distance else 0

        if self.trip_id:
            ok = self.db.execute(
                """UPDATE trips SET vehicle_id=:v, driver_id=:d, trip_date=:dt,
                   start_location=:s, end_location=:e,
                   distance=:dist, purpose=:p WHERE trip_id=:id""",
                {"v": vehicle_id, "d": driver_id, "dt": date, "s": start,
                 "e": end, "dist": distance_val, "p": purpose, "id": self.trip_id}
            )
        else:
            ok = self.db.execute(
                "INSERT INTO trips VALUES (trips_seq.NEXTVAL,:v,:d,:dt,:s,:e,:dist,:p)",
                {"v": vehicle_id, "d": driver_id, "dt": date, "s": start,
                 "e": end, "dist": distance_val, "p": purpose}
            )

        if ok:
            self.show_success("Trip saved successfully!")
            self.accept()
        else:
            self.show_error("Failed to save trip.")