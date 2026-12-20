# payroll.py - Payroll class: connects the objects, the files and the salary calculation
# CONCEPT 7: Composition - Payroll owns Department objects,
#            and every Department owns its Employee objects.
from datetime import date

from department import Department
from employee import Employee, Manager
from file_manager import FileManager
from salary import Salary


class Payroll:

    def __init__(self):
        FileManager.create_files()
        self.departments = {}       # department_id -> Department object
        self.employees = {}         # employee_id -> Employee or Manager object
        self.hours = {}             # (employee_id, month) -> one row of hours.csv
        self.load_errors = []       # bad rows that were skipped
        self.load()

    # ---------- load and save ----------
    def load(self):
        # 1. departments
        for row in FileManager.read_csv("departments.csv"):
            department = Department.from_dict(row)
            self.departments[department.department_id] = department

        # 2. employees: a department's manager_id tells us who is a Manager
        manager_ids = []
        for department in self.departments.values():
            manager_ids.append(department.manager_id)

        for row in FileManager.read_csv("employees.csv"):
            try:
                if row["employee_id"] in manager_ids:
                    employee = Manager.from_dict(row)
                else:
                    employee = Employee.from_dict(row)
                self.departments[employee.department_id].add_employee(employee)
            except (ValueError, KeyError) as error:
                # one bad row must not stop the whole program
                self.load_errors.append(row.get("employee_id", "?") + ": " + str(error))
                continue
            self.employees[employee.employee_id] = employee
        self.update_teams()

        # 3. monthly hours
        for row in FileManager.read_csv("hours.csv"):
            self.hours[(row["employee_id"], row["month"])] = row

    def save(self):
        departments = []
        for department in self.departments.values():
            departments.append(department.to_dict())
        FileManager.write_csv("departments.csv", departments)

        employees = []
        for employee in self.employees.values():
            employees.append(employee.to_dict())
        FileManager.write_csv("employees.csv", employees)

        FileManager.write_csv("hours.csv", list(self.hours.values()))

    def update_teams(self):
        # the team of a manager = all other employees of the same department
        for department in self.departments.values():
            manager = self.employees.get(department.manager_id)
            if manager is not None:
                manager.team = []
                for employee in department.employees:
                    if employee is not manager:
                        manager.team.append(employee)

    # ---------- departments ----------
    def department_names(self):
        names = []
        for department in self.departments.values():
            names.append(department.department_name)
        return names

    def get_or_create_department(self, name):
        for department in self.departments.values():
            if department.department_name.lower() == name.lower():
                return department
        # not found: make a new one with the next ID (D04, D05, ...)
        numbers = []
        for department_id in self.departments:
            numbers.append(int(department_id[1:]))
        number = max(numbers, default=0) + 1
        department = Department("D" + str(number).zfill(2), name)
        self.departments[department.department_id] = department
        return department

    # ---------- employees ----------
    def next_employee_id(self):
        numbers = []
        for employee_id in self.employees:
            numbers.append(int(employee_id[1:]))
        number = max(numbers, default=0) + 1
        return "E" + str(number).zfill(3)      # E001, E002, ...

    def save_employee(self, employee_id, details, department_name,
                      is_manager, month, hours_worked, overtime_hours, rating):
        """Register a new employee, or update / transfer an existing one."""

        # Step 1: an empty ID means a new employee, otherwise the ID must exist
        if employee_id == "":
            for other in self.employees.values():
                if other.name.lower() == details["name"].lower():
                    raise ValueError(other.name + " is already registered as "
                                     + other.employee_id + ".")
            employee_id = self.next_employee_id()
        elif employee_id not in self.employees:
            raise ValueError("Employee ID " + employee_id + " was not found.")

        # Step 2: create the object first. A wrong salary stops here,
        # before anything is changed.
        if is_manager:
            kind = Manager
        else:
            kind = Employee
        employee = kind(employee_id, details["name"], details["position"], "",
                        details["base_salary"], details["hire_date"],
                        details["title"], details["age"], details["nationality"])

        # Step 3: leave the old department (this is how a transfer works)
        old = self.employees.get(employee_id)
        if old is not None:
            old_department = self.departments[old.department_id]
            old_department.remove_employee(old)
            if old_department.manager_id == employee_id:
                old_department.manager_id = ""

        # Step 4: join the new department
        department = self.get_or_create_department(department_name)
        department.add_employee(employee)
        self.employees[employee_id] = employee

        # Step 5: a department has only one manager
        if is_manager:
            self.set_manager(department, employee)
        self.update_teams()

        # Step 6: save the hours of this month, the files and the report
        self.hours[(employee_id, month)] = {
            "employee_id": employee_id,
            "month": month,
            "hours_worked": hours_worked,
            "overtime_hours": overtime_hours,
            "rating": rating,
        }
        self.save()
        self.generate_report(month)
        return employee

    def set_manager(self, department, employee):
        previous = self.employees.get(department.manager_id)
        if previous is not None and previous is not employee:
            # the old manager becomes a normal employee
            department.remove_employee(previous)
            normal = Employee.from_dict(previous.to_dict())
            department.add_employee(normal)
            self.employees[normal.employee_id] = normal
        department.manager_id = employee.employee_id

    def latest_hours(self, employee_id):
        months = []
        for (saved_id, month) in self.hours:
            if saved_id == employee_id:
                months.append(month)
        if months:
            return self.hours[(employee_id, max(months))]
        return None

    # ---------- payroll ----------
    def calculate(self, employee_id, month):
        row = self.hours[(employee_id, month)]
        salary = Salary(self.employees[employee_id], row["hours_worked"],
                        row["overtime_hours"], row["rating"])
        return {
            "employee_id": employee_id,
            "month": month,
            "gross_salary": salary.gross_salary(),
            "bonus": salary.bonus(),
            "deductions": salary.deductions(),
            "net_salary": salary.net_salary(),
        }

    def generate_report(self, month):
        # calculate every employee who has hours in this month
        results = []
        for (employee_id, saved_month) in self.hours:
            if saved_month == month:
                results.append(self.calculate(employee_id, saved_month))

        # keep the rows of the other months, then add the new rows
        rows = []
        for row in FileManager.read_csv("payroll_report.csv"):
            if row["month"] != month:
                rows.append(row)
        FileManager.write_csv("payroll_report.csv", rows + results)
        return results

    def employee_report(self, employee_id):
        months = []
        for (saved_id, month) in self.hours:
            if saved_id == employee_id:
                months.append(month)
        results = []
        for month in sorted(months):
            results.append(self.calculate(employee_id, month))
        return results

    def department_totals(self, results):
        totals = {}
        for result in results:
            employee = self.employees[result["employee_id"]]
            name = self.departments[employee.department_id].department_name
            totals[name] = round(totals.get(name, 0) + result["net_salary"], 2)
        return totals

    # CONCEPT 8: Static method
    @staticmethod
    def today():
        return date.today().isoformat()
