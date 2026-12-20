# views/settings.py - "Settings" page: change the payroll rules (saved in settings.json)
import streamlit as st

from file_manager import FileManager


def show(payroll):
    st.subheader("Settings")
    st.caption("The rules are saved in data/settings.json and kept after you close the app.")
    if st.session_state.pop("settings_saved", False):
        st.success("Settings saved.")

    current = FileManager.load_settings()
    with st.form("settings_form", border=True):
        c1, c2 = st.columns(2)
        hours = c1.number_input("Standard hours per month", 1, 400, int(current["standard_hours"]))
        overtime = c2.number_input("Overtime rate (x normal pay)", 1.0, 5.0,
                                   float(current["overtime_rate"]), step=0.1)
        tax = c1.number_input("Tax rate", 0.0, 0.6, float(current["tax_rate"]), step=0.01)
        insurance = c2.number_input("Insurance rate", 0.0, 0.3,
                                    float(current["insurance_rate"]), step=0.01)
        saved = st.form_submit_button("Save settings", type="primary")
    if saved:
        FileManager.save_settings({"standard_hours": hours, "overtime_rate": overtime,
                                   "tax_rate": tax, "insurance_rate": insurance})
        st.session_state["settings_saved"] = True
        st.rerun()

    st.info("Bonus rates are in employee.py: Normal 0%, Good 5%, Excellent 10%; "
            "managers get an extra 15%.")
    st.write(f"Data folder: `{FileManager.DATA_FOLDER}`")
