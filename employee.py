# employee.py - StaffMember (abstract), Employee and Manager classes
from abc import ABC, abstractmethod


# CONCEPT 6: Abstraction
# An abstract class cannot be used to create objects.
# Every child class MUST write the two abstract methods.
class StaffMember(ABC):

    # CONCEPT 2: Constructor
    def __init__(self, employee_id, name, position, department_id, hire_date):
        self._employee_id = employee_id     # protected (one underscore)
        self.name = name
        self.position = position
        self.department_id = department_id
        self.hire_date = hire_date

    # CONCEPT 3: Encapsulation - a property with no setter is read only
    @property
    def employee_id(self):
        return self._employee_id

    @abstractmethod
    def calculate_bonus(self, rating):
        pass

    @abstractmethod
    def role_name(self):
        pass

    def __str__(self):
        return self.employee_id + " - " + self.name + " (" + self.role_name() + ")"


# CONCEPT 4: Inheritance - Employee is a child of StaffMember
class Employee(StaffMember):

    BONUS_RATES = {"Normal": 0.00, "Good": 0.05, "Excellent": 0.10}

    def __init__(self, employee_id, name, position, department_id,
                 base_salary, hire_date, title="", age=18, nationality=""):
        super().__init__(employee_id, name, position, department_id, hire_date)
        self.base_salary = base_salary      # this uses the setter below
        self.title = title
        self.age = int(age)
        self.nationality = nationality

    # CONCEPT 3: Encapsulation - the salary is private (two underscores).
    # It can only be read and changed through the property.
    @property
    def base_salary(self):
        return self.__base_salary

    @base_salary.setter
    def base_salary(self, value):
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError("Base salary must be a number.")
        if not Employee.is_valid_salary(value):
            raise ValueError("Base salary must be more than 0 and below 1,000,000.")
        self.__base_salary = value

    # CONCEPT 8: Static method - needs no object (no self) and no class (no cls)
    @staticmethod
    def is_valid_salary(value):
        return 0 < value < 1000000

    # CONCEPT 8: Class method - receives the class (cls) and builds an object
    @classmethod
    def from_dict(cls, row):
        return cls(row["employee_id"], row["name"], row["position"],
                   row["department_id"], row["base_salary"], row["hire_date"],
                   row["title"], row["age"], row["nationality"])

    # CONCEPT 8: Instance methods - they work with one object (self)
    def role_name(self):
        return "Employee"

    def calculate_bonus(self, rating):
        rate = self.BONUS_RATES.get(rating, 0)
        return self.base_salary * rate

    def to_dict(self):
        # one row of employees.csv
        return {
            "employee_id": self.employee_id,
            "name": self.name,
            "position": self.position,
            "department_id": self.department_id,
            "base_salary": self.base_salary,
            "hire_date": self.hire_date,
            "title": self.title,
            "age": self.age,
            "nationality": self.nationality,
        }


# CONCEPT 4: Inheritance - Manager is a child of Employee
class Manager(Employee):

    MANAGEMENT_RATE = 0.15      # a manager gets 15% of the salary extra

    def __init__(self, employee_id, name, position, department_id,
                 base_salary, hire_date, title="", age=18, nationality=""):
        super().__init__(employee_id, name, position, department_id,
                         base_salary, hire_date, title, age, nationality)
        self.team = []          # CONCEPT 7: Composition - a manager has a list of employees

    # CONCEPT 5: Polymorphism - method overriding.
    # Same method names as Employee, but a different result.
    def role_name(self):
        return "Manager"

    def calculate_bonus(self, rating):
        performance_bonus = super().calculate_bonus(rating)
        management_bonus = self.base_salary * self.MANAGEMENT_RATE
        return performance_bonus + management_bonus
