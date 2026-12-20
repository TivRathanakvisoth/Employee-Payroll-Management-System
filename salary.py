# salary.py - Salary class: turns hours and rating into a net salary


class Salary:

    # Class attributes: the payroll rules (they can be changed on the Settings page)
    STANDARD_HOURS = 160    # normal working hours in one month
    OVERTIME_RATE = 1.5     # overtime is paid 1.5 times
    TAX_RATE = 0.10         # 10% tax
    INSURANCE_RATE = 0.02   # 2% insurance

    def __init__(self, employee, hours_worked, overtime_hours, rating="Normal"):
        self.employee = employee            # CONCEPT 7: Composition - a Salary has an Employee
        self.hours_worked = float(hours_worked)
        self.overtime_hours = float(overtime_hours)
        self.rating = rating

    # CONCEPT 8: Class method - changes the rules for the whole class
    @classmethod
    def apply_settings(cls, settings):
        cls.STANDARD_HOURS = settings["standard_hours"]
        cls.OVERTIME_RATE = settings["overtime_rate"]
        cls.TAX_RATE = settings["tax_rate"]
        cls.INSURANCE_RATE = settings["insurance_rate"]

    # CONCEPT 8: Instance methods
    def hourly_rate(self):
        return self.employee.base_salary / self.STANDARD_HOURS

    def base_pay(self):
        paid_hours = min(self.hours_worked, self.STANDARD_HOURS)
        return self.hourly_rate() * paid_hours

    def overtime_pay(self):
        return self.hourly_rate() * self.OVERTIME_RATE * self.overtime_hours

    def gross_salary(self):
        return round(self.base_pay() + self.overtime_pay(), 2)

    def bonus(self):
        # CONCEPT 5: Polymorphism - an Employee and a Manager give different bonuses
        return round(self.employee.calculate_bonus(self.rating), 2)

    def deductions(self):
        total = self.gross_salary() + self.bonus()
        return round(total * (self.TAX_RATE + self.INSURANCE_RATE), 2)

    def net_salary(self):
        return round(self.gross_salary() + self.bonus() - self.deductions(), 2)
