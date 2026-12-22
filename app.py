# app.py - the web dashboard (Streamlit). Run:  streamlit run app.py
import streamlit as st

from file_manager import FileManager
from payroll import Payroll
from salary import Salary
from views import directory, entry_form, reports, settings

st.set_page_config(page_title="Employee Payroll Management System",
                   page_icon="💼", layout="wide")

# ---------- settings: read from data/settings.json, applied to the Salary class ----------
Salary.apply_settings(FileManager.load_settings())

# white rounded cards for the three numbers at the top
st.markdown("""<style>
div[data-testid="stMetric"]{background:#fff;border-radius:12px;padding:14px 18px;
box-shadow:0 1px 4px rgba(0,0,0,.08)}
</style>""", unsafe_allow_html=True)

# the Payroll object reads the CSV files again on every click
payroll = Payroll()
for problem in payroll.load_errors:
    st.warning(f"Skipped a bad row in employees.csv - {problem}")

# ---------- sidebar ----------
PAGES = {
    "📝  Data Entry Form": entry_form,
    "👥  Employee Directory": directory,
    "📊  Monthly Reports": reports,
    "⚙️  Settings": settings,
}
st.sidebar.markdown("## 💼 Employee Payroll\nManagement System")
choice = st.sidebar.radio("Menu", list(PAGES), label_visibility="collapsed")

# ---------- top cards ----------
months = sorted({m for (_, m) in payroll.hours})
total_pay = (sum(r["net_salary"] for r in
                 (payroll.calculate(i, m) for (i, m) in payroll.hours if m == months[-1]))
             if months else 0)
card1, card2, card3 = st.columns(3)
card1.metric("Total Employees", len(payroll.employees))
card2.metric("Total Monthly Payroll" + (f" ({months[-1]})" if months else ""),
             f"${total_pay:,.2f}")
card3.metric("Departments", len(payroll.departments))

# ---------- selected page ----------
PAGES[choice].show(payroll)
# Sidebar footer
st.sidebar.markdown("---")
st.sidebar.caption("OOP I3-AMS • Group 6")
st.sidebar.markdown(
    """
    <div style="font-size: 16px; font-weight: 600; color: #FFFFFF; line-height: 1.4;">
        Created by:<br>Tiv Rathanakvisoth (Group 6)
    </div>
    """,
    unsafe_allow_html=True,
)
