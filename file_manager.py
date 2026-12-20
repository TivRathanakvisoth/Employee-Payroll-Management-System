# file_manager.py - FileManager class: reads and writes CSV and JSON files
# CONCEPT 10: File Handling
import csv
import json
from pathlib import Path


class FileManager:

    # The files are kept in a "data" folder next to this program
    DATA_FOLDER = Path(__file__).parent / "data"

    # Column names of each CSV file
    COLUMNS = {
        "employees.csv": ["employee_id", "name", "position", "department_id",
                          "base_salary", "hire_date", "title", "age", "nationality"],
        "departments.csv": ["department_id", "department_name", "manager_id"],
        "hours.csv": ["employee_id", "month", "hours_worked",
                      "overtime_hours", "rating"],
        "payroll_report.csv": ["employee_id", "month", "gross_salary", "bonus",
                               "deductions", "net_salary"],
    }

    # Departments created the first time the program runs
    DEFAULT_DEPARTMENTS = [
        {"department_id": "D01", "department_name": "Human Resources", "manager_id": ""},
        {"department_id": "D02", "department_name": "Finance", "manager_id": ""},
        {"department_id": "D03", "department_name": "IT", "manager_id": ""},
    ]

    DEFAULT_SETTINGS = {"standard_hours": 160, "overtime_rate": 1.5,
                        "tax_rate": 0.10, "insurance_rate": 0.02}

    @staticmethod
    def read_csv(filename):
        # CONCEPT 9: Exception Handling - try, except, finally
        file = None
        try:
            file = open(FileManager.DATA_FOLDER / filename, newline="", encoding="utf-8-sig")
            rows = list(csv.DictReader(file))
        except FileNotFoundError:
            rows = []               # no file yet means no data yet
        finally:
            if file is not None:    # finally always runs: the file is closed
                file.close()
        return rows

    @staticmethod
    def write_csv(filename, rows):
        file = None
        try:
            FileManager.DATA_FOLDER.mkdir(exist_ok=True)
            # utf-8-sig lets Excel show Khmer text correctly
            file = open(FileManager.DATA_FOLDER / filename, "w", newline="", encoding="utf-8-sig")
            writer = csv.DictWriter(file, fieldnames=FileManager.COLUMNS[filename])
            writer.writeheader()
            writer.writerows(rows)
        except PermissionError:
            raise PermissionError("Close " + filename + " in Excel, then try again.")
        finally:
            if file is not None:
                file.close()

    @staticmethod
    def create_files():
        # create every missing CSV file when the program starts
        for filename in FileManager.COLUMNS:
            if not (FileManager.DATA_FOLDER / filename).exists():
                if filename == "departments.csv":
                    FileManager.write_csv(filename, FileManager.DEFAULT_DEPARTMENTS)
                else:
                    FileManager.write_csv(filename, [])

    @staticmethod
    def load_settings():
        settings = dict(FileManager.DEFAULT_SETTINGS)
        file = None
        try:
            file = open(FileManager.DATA_FOLDER / "settings.json", encoding="utf-8")
            settings.update(json.load(file))
        except (FileNotFoundError, json.JSONDecodeError):
            pass                    # use the default settings
        finally:
            if file is not None:
                file.close()
        return settings

    @staticmethod
    def save_settings(settings):
        FileManager.DATA_FOLDER.mkdir(exist_ok=True)
        with open(FileManager.DATA_FOLDER / "settings.json", "w", encoding="utf-8") as file:
            json.dump(settings, file, indent=2)
