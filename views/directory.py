# views/directory.py - "Employee Directory" page
import pandas as pd
import streamlit as st

from employee import Manager


def show(payroll):
    st.subheader("Employee Directory")
    rows = []
    for employee in payroll.employees.values():
        rows.append({
            "ID": employee.employee_id,
            "Name": employee.name,
            "Role": "Manager" if isinstance(employee, Manager) else "Employee",
            "Position": employee.position,
            "Department": payroll.departments[employee.department_id].department_name,
            "Base salary": employee.base_salary,
            "Hire date": employee.hire_date,
        })
    if not rows:
        st.info("No employees yet. Add one on the Data Entry Form page.")
        return

    table = pd.DataFrame(rows)
    c1, c2 = st.columns(2)
    department = c1.selectbox("Department", ["All"] + payroll.department_names())
    search = c2.text_input("Search by name or ID")
    if department != "All":
        table = table[table["Department"] == department]
    if search:
        mask = (table["Name"].str.contains(search, case=False)
                | table["ID"].str.contains(search, case=False))
        table = table[mask]
    st.dataframe(table, hide_index=True, width="stretch",
                 column_config={"Base salary": st.column_config.NumberColumn(format="$%.2f")})
