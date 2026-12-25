from pathlib import Path

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, load_csv
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user

st.set_page_config(page_title="CST1510 Data App", layout="wide")
init_session()

conn = connect_database()
create_user_table(conn)

csv_file = Path(__file__).parent / "DATA" / "raw.csv"
table = conn.execute("SELECT name FROM sqlite_master WHERE name = 'records'").fetchone()
if table is None or count_records(conn) == 0:
    load_csv(conn, csv_file)

st.title("CST1510 Data App")

if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard** and **Manage**.")
    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    tab1, tab2 = st.tabs(["Log in", "Register"])

    with tab1:
        with st.form("login_form"):
            uname = st.text_input("Username")
            pw = st.text_input("Password", type="password")
            login_btn = st.form_submit_button("Log in")
        if login_btn:
            ok, msg = login_user(conn, uname, pw)
            if ok:
                row = get_user(conn, uname.strip())
                log_in(row[1], row[3])
                st.rerun()
            else:
                st.error(msg)

    with tab2:
        with st.form("register_form"):
            reg_name = st.text_input("Choose a username")
            reg_pw = st.text_input("Choose a password (8+ characters)", type="password")
            reg_pw2 = st.text_input("Confirm password", type="password")
            reg_btn = st.form_submit_button("Register")
        if reg_btn:
            if reg_pw != reg_pw2:
                st.error("The two passwords do not match.")
            else:
                ok, msg = register_user(conn, reg_name, reg_pw)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)

conn.close()
