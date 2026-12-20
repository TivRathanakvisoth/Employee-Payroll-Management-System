# views/entry_form.py - "Data Entry Form" page (like the video's form, as a web page)
from datetime import date, datetime

import streamlit as st

from employee import Employee, Manager
from salary import Salary

TITLES = ["", "Mr.", "Ms.", "Dr."]
NATIONALITIES = ["", "Cambodian", "Chinese", "Thai", "Vietnamese", "Other"]
RATINGS = ["Normal", "Good", "Excellent"]

# default value of every input box (the key is the box's name)
DEFAULTS = {
    "f_id": "", "f_first": "", "f_last": "", "f_title": "", "f_age": 18,
    "f_nat": "", "f_dept": "", "f_pos": "", "f_salary": 800.0,
    "f_hire": date.today(), "f_month": date.today().strftime("%Y-%m"),
    "f_hours": 160, "f_ot": 0, "f_rating": "Normal", "f_manager": False,
    "f_confirm": False, "f_newdept": "",
}


def reset_form():
    for key, value in DEFAULTS.items():
        st.session_state[key] = value


def load_employee(payroll):
    """Button 'Load': copy a saved employee into the form."""
    employee_id = st.session_state["f_id"].strip().upper()
    employee = payroll.employees.get(employee_id)
    if employee is None:
        st.session_state["msg"] = ("error", "Type an existing Employee ID, for example E001.")
        return
    first, _, last = employee.name.partition(" ")
    department = payroll.departments[employee.department_id]
    st.session_state.update({
        "f_id": employee_id, "f_first": first, "f_last": last,
        "f_title": employee.title if employee.title in TITLES else "",
        "f_age": int(employee.age),
        "f_nat": employee.nationality if employee.nationality in NATIONALITIES else "",
        "f_dept": department.department_name, "f_pos": employee.position,
        "f_salary": float(employee.base_salary),
        "f_hire": datetime.strptime(employee.hire_date, "%Y-%m-%d").date(),
        "f_manager": department.manager_id == employee_id,
        "f_confirm": False,
    })
    row = payroll.latest_hours(employee_id)
    if row:
        st.session_state.update({
            "f_month": row["month"], "f_hours": int(float(row["hours_worked"])),
            "f_ot": int(float(row["overtime_hours"])), "f_rating": row["rating"]})
    st.session_state["msg"] = ("info", f"{employee_id} loaded. Change what you need, tick the confirmation and press Enter Data.")


def preview(salary_value, hours, overtime, rating, is_manager):
    """Live salary preview (nothing is saved)."""
    try:
        kind = Manager if is_manager else Employee
        temp = kind("TEMP", "temp", "temp", "", salary_value, "2000-01-01")
        s = Salary(temp, hours, overtime, rating)
        return s.gross_salary(), s.bonus(), s.deductions(), s.net_salary()
    except ValueError:
        return 0, 0, 0, 0


def show(payroll):
    st.session_state.setdefault("msg", None)
    for key, value in DEFAULTS.items():
        st.session_state.setdefault(key, value)
    # after a save, the form is cleared here (before the boxes are drawn)
    if "after_save_id" in st.session_state:
        reset_form()
        st.session_state["f_id"] = st.session_state.pop("after_save_id")

    form_col, preview_col = st.columns([2.2, 1])

    with form_col, st.container(border=True):
        st.subheader("Data Entry Form")

        c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
        c1.text_input("Employee ID (empty = new employee)", key="f_id")
        c2.button("Load", on_click=load_employee, args=(payroll,), width="stretch")

        c1, c2, c3 = st.columns(3)
        c1.text_input("First Name", key="f_first")
        c2.text_input("Last Name", key="f_last")
        c3.selectbox("Title", TITLES, key="f_title")

        c1, c2 = st.columns(2)
        c1.number_input("Age", 18, 110, key="f_age")
        c2.selectbox("Nationality", NATIONALITIES, key="f_nat")

        c1, c2 = st.columns(2)
        c1.selectbox("Department (pick one, or type a new one below)",
                     [""] + payroll.department_names(), key="f_dept")
        c2.text_input("Position (Job)", key="f_pos")
        new_dept = st.text_input("New department name (optional)", key="f_newdept")

        c1, c2, c3 = st.columns(3)
        c1.number_input("Base Salary ($ / month)", 1.0, 999999.0, step=50.0, key="f_salary")
        c2.date_input("Hire Date", key="f_hire")
        c3.text_input("Payroll Month (YYYY-MM)", key="f_month")

        c1, c2, c3 = st.columns(3)
        c1.number_input("Hours Worked (max 160)", 0, 160, key="f_hours")
        c2.number_input("Overtime Hours", 0, 200, key="f_ot")
        c3.selectbox("Performance", RATINGS, key="f_rating")

        st.toggle("Is Department Manager", key="f_manager")
        st.checkbox("I confirm the information is correct.", key="f_confirm")

        b1, b2, b3, _ = st.columns([1, 1, 1, 2])
        enter = b1.button("Enter Data", type="primary", width="stretch")
        report = b2.button("Month Report", width="stretch")
        b3.button("Clear Form", on_click=reset_form, width="stretch")

    # ---------- right side: preview ----------
    s = st.session_state
    gross, bonus, deductions, net = preview(
        s["f_salary"], s["f_hours"], s["f_ot"], s["f_rating"], s["f_manager"])
    with preview_col, st.container(border=True):
        st.markdown("#### Payroll Calculation Preview")
        for label, value in [("Gross salary", gross), ("Bonus", bonus),
                             ("Deductions", deductions)]:
            a, b = st.columns(2)
            a.write(label)
            b.write(f"${value:,.2f}")
        st.divider()
        a, b = st.columns(2)
        a.markdown("**Net**")
        b.markdown(f"**${net:,.2f}**")

    # ---------- button actions ----------
    if s["msg"]:
        kind, text = s["msg"]
        {"error": st.error, "info": st.info, "success": st.success}[kind](text)
        s["msg"] = None

    if enter:
        save(payroll, new_dept.strip())
    if report:
        st.info("Open the **Monthly Reports** page in the menu to see the month report "
                f"for {s['f_month']}.")


def save(payroll, new_dept):
    s = st.session_state
    if not s["f_confirm"]:
        st.error("Please confirm that the information is correct.")
        return
    first, last = s["f_first"].strip(), s["f_last"].strip()
    if not first or not last:
        st.error("First name and last name are required.")
        return
    department = new_dept or s["f_dept"]
    if not department or not s["f_pos"].strip():
        st.error("Department and position are required.")
        return
    try:
        month = datetime.strptime(s["f_month"].strip(), "%Y-%m").strftime("%Y-%m")
    except ValueError:
        st.error("Month must look like 2026-12.")
        return

    details = {
        "name": f"{first} {last}", "position": s["f_pos"].strip(),
        "title": s["f_title"], "age": int(s["f_age"]),
        "nationality": s["f_nat"], "base_salary": s["f_salary"],
        "hire_date": s["f_hire"].strftime("%Y-%m-%d"),
    }
    try:
        employee = payroll.save_employee(
            s["f_id"].strip().upper(), details, department, s["f_manager"],
            month, s["f_hours"], s["f_ot"], s["f_rating"])
    except ValueError as error:
        st.error(str(error))
        return
    except PermissionError:
        st.error("A CSV file is open in Excel. Close it, then try again.")
        return

    result = payroll.calculate(employee.employee_id, month)
    st.session_state["after_save_id"] = employee.employee_id
    st.session_state["msg"] = ("success",
        f"Saved {employee.employee_id} - {employee.name} ({month}). "
        f"Net salary: ${result['net_salary']:,.2f}")
    st.rerun()
