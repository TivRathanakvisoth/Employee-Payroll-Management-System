# department.py - Department class
# CONCEPT 7: Composition - a Department contains Employee objects


class Department:

    def __init__(self, department_id, department_name, manager_id=""):
        self.department_id = department_id
        self.department_name = department_name
        self.manager_id = manager_id
        self.__employees = []           # private list of Employee objects

    # CONCEPT 3: Encapsulation - other files read the list through this property
    @property
    def employees(self):
        return list(self.__employees)   # a copy, so the real list is safe

    # CONCEPT 8: Class method - builds a Department from one CSV row
    @classmethod
    def from_dict(cls, row):
        return cls(row["department_id"], row["department_name"], row["manager_id"])

    def add_employee(self, employee):
        if employee not in self.__employees:
            employee.department_id = self.department_id
            self.__employees.append(employee)

    def remove_employee(self, employee):
        if employee in self.__employees:
            self.__employees.remove(employee)

    def list_employees(self):
        names = []
        for employee in self.__employees:
            names.append(employee.name)
        return names

    def to_dict(self):
        # one row of departments.csv
        return {
            "department_id": self.department_id,
            "department_name": self.department_name,
            "manager_id": self.manager_id,
        }
