# views/reports.py - "Monthly Reports" page
import pandas as pd
import streamlit as st


def show(payroll):
    st.subheader("Monthly Reports")
    months = sorted({m for (_, m) in payroll.hours}, reverse=True)
    if not months:
        st.info("No payroll data yet. Add an employee on the Data Entry Form page.")
        return

    month = st.selectbox("Month", months)
    try:
        results = payroll.generate_report(month)     # also saves payroll_report.csv
    except PermissionError:
        st.error("Close payroll_report.csv in Excel first.")
        return

    table = pd.DataFrame(results)
    table.insert(1, "name", [payroll.employees[i].name for i in table["employee_id"]])
    table.insert(2, "department", [
        payroll.departments[payroll.employees[i].department_id].department_name
        for i in table["employee_id"]])
    st.dataframe(table, hide_index=True, width="stretch")

    totals = payroll.department_totals(results)
    c1, c2 = st.columns([1, 2])
    c1.metric("Organization total", f"${sum(totals.values()):,.2f}")
    c1.dataframe(pd.DataFrame({"Department": totals.keys(), "Net total": totals.values()}),
                 hide_index=True)
    c2.bar_chart(pd.Series(totals, name="Net total"))

    st.download_button("Download payroll_report.csv", table.to_csv(index=False),
                       file_name=f"payroll_{month}.csv", mime="text/csv")

    st.markdown("##### One employee, all months")
    employee_id = st.selectbox("Employee", list(payroll.employees),
                               format_func=lambda i: f"{i} - {payroll.employees[i].name}")
    history = pd.DataFrame(payroll.employee_report(employee_id))
    st.dataframe(history, hide_index=True, width="stretch")
