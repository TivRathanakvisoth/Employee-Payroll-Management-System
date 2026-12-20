# oop_demo.py - shows the 10 required OOP concepts in the console.
# Run:  python oop_demo.py      (it uses a temporary folder, your real data is not changed)
import tempfile
from pathlib import Path

from department import Department
from employee import Employee, Manager, StaffMember
from file_manager import FileManager
from salary import Salary

FileManager.DATA_FOLDER = Path(tempfile.mkdtemp())     # temporary folder for the demo


def title(number, name):
    print("\n=== " + str(number) + ". " + name + " ===")


title(1, "Class and Object")
dara = Employee("E001", "Sok Dara", "Developer", "D03", 800, "2026-01-05")
lina = Manager("E002", "Chan Lina", "Team leader", "D03", 1600, "2025-03-01")
print("Two objects of two classes:", dara, "|", lina)

title(2, "Constructor (__init__)")
print("Created by __init__:", dara.name, dara.position, dara.base_salary)

title(3, "Encapsulation")
try:
    dara.base_salary = -50          # the setter checks the value
except ValueError as error:
    print("Setter refused -50:", error)
print("Salary is private, read with a property:", dara.base_salary)

title(4, "Inheritance")
print("Manager is an Employee?", isinstance(lina, Employee))
print("Manager is a StaffMember?", isinstance(lina, StaffMember))

title(5, "Polymorphism (method overriding)")
for person in (dara, lina):         # same method name, different result
    print(person.role_name(), "bonus (Good) =", person.calculate_bonus("Good"))

title(6, "Abstraction")
try:
    StaffMember("E000", "Nobody", "None", "D01", "2026-01-01")
except TypeError as error:
    print("An abstract class cannot be created:", error)

title(7, "Composition")
it = Department("D03", "IT", "E002")
it.add_employee(dara)
it.add_employee(lina)
print("Department IT contains:", it.list_employees())

title(8, "Methods: instance, class, static")
print("Instance method: dara.calculate_bonus('Good') =", dara.calculate_bonus("Good"))
copy = Employee.from_dict(dara.to_dict())
print("Class method:    Employee.from_dict(...) =", copy)
print("Static method:   Employee.is_valid_salary(900) =", Employee.is_valid_salary(900))

title(9, "Exception handling: try / except / finally")
print("Reading a missing file gives:", FileManager.read_csv("employees.csv"))
print("(FileNotFoundError was caught, and finally closed the file.)")
try:
    Salary(dara, "abc", 0)
except ValueError:
    print("Caught a ValueError: the hours 'abc' are not a number")

title(10, "File handling (CSV and JSON)")
FileManager.write_csv("employees.csv", [dara.to_dict(), lina.to_dict()])
rows = FileManager.read_csv("employees.csv")
print("CSV rows read back:", rows[0]["name"], "and", rows[1]["name"])
settings = dict(FileManager.DEFAULT_SETTINGS)
settings["tax_rate"] = 0.15
FileManager.save_settings(settings)
print("JSON settings read back, tax_rate =", FileManager.load_settings()["tax_rate"])

print("\nSalary check (Sok Dara, 10 overtime hours, Good): net =",
      Salary(dara, 160, 10, "Good").net_salary())
