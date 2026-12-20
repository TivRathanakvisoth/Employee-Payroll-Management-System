# Employee Payroll Management System (Python OOP, Streamlit web dashboard)

Group 6 - Python Object-Oriented Programming I3-AMS

A web application where HR enters employee and working-hour data, and the program
calculates gross salary, bonus, deductions and net salary, and saves reports as CSV files.

## Installation

1. Install Python 3.9 or newer (https://www.python.org).
2. Open a terminal in this folder and type:

       pip install -r requirements.txt

## Run

    streamlit run app.py

The browser opens at http://localhost:8501.
To see the 10 OOP concepts in the console (no browser needed):

    python oop_demo.py

## Usage example

1. Open **Data Entry Form**.
2. Type First Name `Sok`, Last Name `Dara`, Department `IT`, Position `Developer`,
   Base Salary `800`, Hours `160`, Overtime `10`, Performance `Good`.
3. The **Payroll Calculation Preview** shows Net `805.20`.
4. Tick "I confirm the information is correct." and press **Enter Data**.
5. Use **Employee Directory** to search, **Monthly Reports** for tables, charts and CSV download,
   and **Settings** to change tax, insurance, overtime rate and standard hours.

To change an employee: type the ID (for example `E001`), press **Load**, edit, confirm, **Enter Data**.
To transfer an employee: load them and choose another department.

## Files

| File | Purpose |
|---|---|
| app.py | Web page: menu, top cards |
| views/entry_form.py, directory.py, reports.py, settings.py | The four pages |
| employee.py | StaffMember (abstract), Employee, Manager |
| department.py | Department |
| salary.py | Salary calculation |
| payroll.py | Payroll: joins objects, CSV files and calculation |
| file_manager.py | FileManager: reads and writes CSV and JSON |
| oop_demo.py | Console demo of the 10 OOP concepts |
| data/ | Sample data: employees.csv, departments.csv, hours.csv, payroll_report.csv, settings.json |

Delete the `data` folder to start with an empty system; it is created again automatically.

## OOP concepts

See the table "OOP concepts in this project" in the project guide (class, constructor,
encapsulation, inheritance, polymorphism, abstraction, composition, methods,
exception handling, file handling).

## Acknowledgment

The layout of the data entry form follows the YouTube tutorial "Tkinter Data Entry Form tutorial
for beginners" by Code First with Hala (https://youtu.be/vusUfPBsggw). The code was written by the group.
